#!/usr/bin/env python3
"""Validate a project-relay run directory's blackboard state files.

Standard library only. Never clones, executes target code, or accesses the
network. Checks local JSON/JSONL integrity, enum states, transition-chain
continuity, checkpoint metadata, required fields, and output-path isolation.
Note on lease/budget fields: this offline validator checks ISO 8601 syntax and
status bindings deterministically; wall-clock lease expiration and heartbeat
liveness are adjudicated by the resuming coordinator at runtime.
"""

from __future__ import annotations

import argparse
from datetime import datetime
import json
import re
import sys
from pathlib import Path

TASK_STATES = {"pending", "claimed", "done", "blocked", "failed"}
EVIDENCE_KINDS = {"code", "community", "doc", "inference"}
VALID_EVIDENCE_LEVELS = {"L1", "L2", "L3", "L4"}
REQUIRED_MANIFEST_KEYS = ("schema_version", "skill_version", "run_id", "mode", "target", "tier", "status")
SHA256_HEX_RE = re.compile(r"^[0-9a-fA-F]{64}$")

# 显式状态机转移表（借鉴 aif-handoff stateMachine 理念，零代码复制）。
# 规则：pending 未领取；claimed 单租约持有；blocked/failed 必须带 reason；done 为终态。
TASK_TRANSITIONS: dict[str, set[str]] = {
    "pending": {"claimed", "blocked", "failed"},
    "claimed": {"done", "blocked", "failed"},
    "blocked": {"pending", "claimed"},
    "failed": {"pending", "claimed"},
    "done": set(),
}
# 结构化拒绝码（在错误消息中输出，便于机器解析与审计归因）。
TRANSITION_DENIED_CODES = (
    "action_not_allowed",
    "status_conflict",
    "revision_conflict",
    "assignment_required",
    "blocked_status_missing",
)
# evidence-ledger 可选审计字段（B5）与租约/预算可选字段（B7/B8）。
EVIDENCE_AUDIT_FIELDS = ("actor", "status_snapshot", "from_status", "to_status")
LEASE_FIELDS = ("claimed_until", "heartbeat_at", "retry_after")


def fail(errors: list[str], msg: str) -> None:
    errors.append(msg)


def load_json(path: Path, errors: list[str]) -> dict:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(errors, f"missing file: {path.name}")
        return {}
    except json.JSONDecodeError as exc:
        fail(errors, f"{path.name}: invalid JSON: {exc}")
        return {}
    if not isinstance(payload, dict):
        fail(errors, f"{path.name}: expected JSON object")
        return {}
    return payload


def inside_root(root: Path, candidate: Path) -> bool:
    try:
        resolved = candidate.resolve()
        root_resolved = root.resolve()
        return resolved == root_resolved or root_resolved in resolved.parents
    except OSError:
        return False


def check_manifest(root: Path, errors: list[str]) -> dict:
    manifest = load_json(root / "run-manifest.json", errors)
    for key in REQUIRED_MANIFEST_KEYS:
        if key not in manifest or manifest.get(key) in (None, ""):
            fail(errors, f"run-manifest.json missing field: {key}")
    target = manifest.get("target")
    if isinstance(target, dict):
        if not target.get("commit_sha"):
            fail(errors, "run-manifest.json target.commit_sha missing — evidence must bind to a SHA")
    else:
        fail(errors, "run-manifest.json target must be an object")
    schema = str(manifest.get("schema_version", ""))
    if schema and not schema.startswith("2."):
        fail(errors, f"[{TRANSITION_DENIED_CODES[2]}] unsupported schema_version {schema!r}: refuse auto-resume, migrate first")
    return manifest


def check_tasks(root: Path, errors: list[str]) -> None:
    path = root / "task-ledger.json"
    if not path.exists():
        fail(errors, "missing file: task-ledger.json")
        return
    payload = load_json(path, errors)
    tasks = payload.get("tasks")
    if not isinstance(tasks, list):
        fail(errors, "task-ledger.json: 'tasks' must be a list")
        return
    seen: set[str] = set()
    for task in tasks:
        if not isinstance(task, dict):
            fail(errors, "task-ledger.json: each task entry must be an object")
            continue
        tid = str(task.get("id", ""))
        if not tid:
            fail(errors, f"[{TRANSITION_DENIED_CODES[3]}] task missing id")
            continue
        if tid in seen:
            fail(errors, f"[{TRANSITION_DENIED_CODES[1]}] duplicate task id: {tid}")
        seen.add(tid)
        status = task.get("status")
        if status not in TASK_STATES:
            fail(errors, f"task {tid} [{TRANSITION_DENIED_CODES[0]}]: illegal status {status!r}")
        if status == "done":
            out = task.get("output_path")
            if not out:
                fail(errors, f"task {tid} [{TRANSITION_DENIED_CODES[1]}]: done without output_path")
            else:
                out_path = root / out
                if not inside_root(root, out_path):
                    fail(errors, f"task {tid}: output_path escapes run root: {out}")
                elif not out_path.exists():
                    fail(errors, f"task {tid}: output_path does not exist: {out}")
        if status in ("blocked", "failed") and not task.get("reason"):
            fail(errors, f"task {tid} [{TRANSITION_DENIED_CODES[4]}]: {status} without reason")
        check_task_transitions(task, tid, errors)
        check_lease_fields(task, tid, status, errors)


def check_lease_fields(task: dict, tid: str, status: object, errors: list[str]) -> None:
    """Validate optional lease and budget-freeze timestamp syntax (ISO 8601)."""
    for fkey in LEASE_FIELDS:
        value = task.get(fkey)
        if value is None:
            continue
        if not isinstance(value, str):
            fail(errors, f"task {tid}: {fkey} must be an ISO 8601 string")
            continue
        try:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            fail(errors, f"task {tid}: {fkey} is not valid ISO 8601: {value!r}")
    if task.get("retry_after") is not None and status not in ("blocked", "failed"):
        fail(errors, f"task {tid} [{TRANSITION_DENIED_CODES[1]}]: retry_after only valid on blocked/failed tasks")
    if task.get("retry_after") is not None and not task.get("reason"):
        fail(errors, f"task {tid} [{TRANSITION_DENIED_CODES[4]}]: retry_after requires a reason (e.g. budget_exhausted)")


def check_task_transitions(task: dict, tid: str, errors: list[str]) -> None:
    """Validate optional state-machine transition chains including step continuity."""
    if "transitions" not in task or task.get("transitions") is None:
        return
    transitions = task.get("transitions")
    if not isinstance(transitions, list):
        fail(errors, f"task {tid} [{TRANSITION_DENIED_CODES[1]}]: transitions must be a list")
        return
    if not transitions:
        fail(errors, f"task {tid} [{TRANSITION_DENIED_CODES[1]}]: transitions present but empty")
        return
    prev_to: str | None = None
    for i, move in enumerate(transitions, 1):
        if not isinstance(move, dict):
            fail(errors, f"task {tid} [{TRANSITION_DENIED_CODES[1]}]: transitions[{i}] must be an object")
            continue
        frm = move.get("from")
        to = move.get("to")
        if frm not in TASK_STATES or to not in TASK_STATES:
            fail(errors, f"task {tid} [{TRANSITION_DENIED_CODES[0]}]: transitions[{i}] illegal state pair {frm!r} -> {to!r}")
            prev_to = None
            continue
        if to not in TASK_TRANSITIONS[frm]:
            fail(errors, f"task {tid} [{TRANSITION_DENIED_CODES[0]}]: transitions[{i}] illegal transition {frm} -> {to}")
        if prev_to is not None and frm != prev_to:
            fail(errors, f"task {tid} [{TRANSITION_DENIED_CODES[1]}]: transitions[{i}] broken chain ({prev_to} != {frm})")
        prev_to = to
    last = transitions[-1]
    if isinstance(last, dict) and last.get("to") != task.get("status"):
        fail(errors, f"task {tid} [{TRANSITION_DENIED_CODES[1]}]: last transition to={last.get('to')!r} != current status {task.get('status')!r}")


def check_evidence(root: Path, errors: list[str]) -> int:
    path = root / "evidence-ledger.jsonl"
    if not path.exists():
        fail(errors, "missing file: evidence-ledger.jsonl")
        return 0
    count = 0
    ids: set[str] = set()
    with path.open("r", encoding="utf-8") as handle:
        for lineno, raw in enumerate(handle, 1):
            raw = raw.strip()
            if not raw:
                continue
            count += 1
            try:
                entry = json.loads(raw)
            except json.JSONDecodeError as exc:
                fail(errors, f"evidence-ledger.jsonl line {lineno}: invalid JSON: {exc}")
                continue
            if not isinstance(entry, dict):
                fail(errors, f"evidence-ledger.jsonl line {lineno}: expected JSON object")
                continue
            eid = str(entry.get("id", ""))
            if not eid:
                fail(errors, f"evidence-ledger.jsonl line {lineno}: missing id")
            elif eid in ids:
                fail(errors, f"evidence-ledger.jsonl line {lineno}: duplicate id {eid}")
            else:
                ids.add(eid)
            kind = entry.get("kind")
            if kind not in EVIDENCE_KINDS:
                fail(errors, f"evidence {eid or lineno}: illegal kind {kind!r}")
            if not entry.get("ref"):
                fail(errors, f"evidence {eid or lineno}: missing ref")
            if kind == "community" and not str(entry.get("ref", "")).startswith("http"):
                fail(errors, f"evidence {eid}: community evidence ref must be a URL")
            if kind == "community" and not entry.get("accessed"):
                fail(errors, f"evidence {eid}: community evidence missing accessed date")
            level = entry.get("level")
            if level is not None and level not in VALID_EVIDENCE_LEVELS:
                fail(errors, f"evidence {eid or lineno}: illegal level {level!r} (expected L1-L4)")
            check_evidence_audit_fields(entry, eid or lineno, errors)
    return count


def check_evidence_audit_fields(entry: dict, label: object, errors: list[str]) -> None:
    """Validate optional evidence audit fields (B5)."""
    actor = entry.get("actor")
    if actor is not None and not isinstance(actor, str):
        fail(errors, f"evidence {label}: actor must be a string")
    snapshot = entry.get("status_snapshot")
    if snapshot is not None and not isinstance(snapshot, dict):
        fail(errors, f"evidence {label}: status_snapshot must be an object")
    for fkey in ("from_status", "to_status"):
        value = entry.get(fkey)
        if value is not None and value not in TASK_STATES:
            fail(errors, f"evidence {label}: {fkey} must be one of {sorted(TASK_STATES)}")


def check_checkpoints(root: Path, errors: list[str]) -> int:
    """Validate checkpoint files under checkpoints/ when present."""
    cp_dir = root / "checkpoints"
    if not cp_dir.exists():
        return 0
    if not cp_dir.is_dir():
        fail(errors, "checkpoints exists but is not a directory")
        return 0
    count = 0
    for cp_path in sorted(cp_dir.glob("CP-*.json")):
        count += 1
        if not inside_root(root, cp_path):
            fail(errors, f"checkpoint escapes run root: {cp_path.name}")
            continue
        payload = load_json(cp_path, errors)
        if not payload:
            continue
        step_n = payload.get("n")
        if not isinstance(step_n, int) or isinstance(step_n, bool) or step_n < 1:
            fail(errors, f"{cp_path.name}: 'n' must be a positive integer")
        stage = payload.get("stage")
        if not isinstance(stage, str) or not stage.strip():
            fail(errors, f"{cp_path.name}: missing non-empty 'stage'")
        if not isinstance(payload.get("ok"), bool):
            fail(errors, f"{cp_path.name}: 'ok' must be a boolean")
        checksum = payload.get("checksum")
        if checksum is not None and (not isinstance(checksum, str) or not SHA256_HEX_RE.match(checksum)):
            fail(errors, f"{cp_path.name}: checksum must be a 64-char hex SHA-256 string")
    return count


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Validate a project-relay run directory (stdlib only, offline).")
    parser.add_argument("run_dir", help="Run directory containing run-manifest.json etc.")
    args = parser.parse_args()

    root = Path(args.run_dir)
    errors: list[str] = []
    if not root.is_dir():
        print(json.dumps({"ok": False, "errors": [f"run dir not found: {root}"]}, ensure_ascii=False))
        raise SystemExit(2)

    manifest = check_manifest(root, errors)
    check_tasks(root, errors)
    evidence_count = check_evidence(root, errors)
    checkpoint_count = check_checkpoints(root, errors)

    result = {
        "ok": not errors,
        "run_id": manifest.get("run_id"),
        "schema_version": manifest.get("schema_version"),
        "evidence_count": evidence_count,
        "checkpoint_count": checkpoint_count,
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if errors:
        raise SystemExit(2)


if __name__ == "__main__":
    sys.exit(main())
