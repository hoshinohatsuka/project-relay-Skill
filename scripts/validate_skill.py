#!/usr/bin/env python3
"""Offline structural validation for the project-relay package.

Validates packaged, machine-checkable contracts: required files, reference
links, version parity (SKILL.md, manifest.json, reports/skill-ir.json),
SKILL.md byte budget, nested SKILL.md absence, secret/private-path hygiene,
declared interface tokens, and eval specs.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_PATHS = (
    "SKILL.md",
    "manifest.json",
    "README.md",
    "readme-EN",
    "agents/interface.yaml",
    "evals/trigger_cases.json",
    "evals/EVALUATION_PLAN.md",
    "evals/scenario_matrix.json",
    "scripts/validate_run.py",
    "scripts/validate_skill.py",
    "scripts/evaluate_triggers.py",
    "scripts/check_license.py",
    "references/relay-principles.md",
    "references/workflow-detail.md",
    "references/teardown-guide.md",
    "references/community-research.md",
    "references/handoff-guide.md",
    "references/borrow-plan.md",
    "references/learning-plan.md",
    "references/multi-agent-handoff.md",
    "references/templates.md",
)
REQUIRED_MODE_MARKERS = ("模式A", "模式B", "模式C", "模式D", "模式E", "续跑")
NESTED_SCAN_DIRS = ("agents", "references", "scripts", "evals")
LINK_RE = re.compile(r"\(((?:references|scripts)/[^)\s]+)\)")
SECRET_PATTERNS = (
    ("private_key", re.compile(r"-----BEGIN " + r"(?:RSA |OPENSSH |EC |DSA )?PRIVATE KEY-----")),
    ("github_pat", re.compile(r"\bgh" + r"p_[A-Za-z0-9]{20,}\b")),
    ("api_sk_token", re.compile(r"\bsk" + r"-[A-Za-z0-9]{20,}\b")),
    ("aws_key", re.compile(r"\bAK" + r"IA[0-9A-Z]{16}\b")),
    ("windows_user_path", re.compile(r"(?i)C:" + r"\\Users\\")),
    ("macos_user_path", re.compile(r"/Us" + r"ers/[A-Za-z0-9._-]+/")),
)


def load_json(path: Path, errors: list[str]) -> dict:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"invalid JSON {path.relative_to(ROOT)}: {exc}")
        return {}
    if not isinstance(payload, dict):
        errors.append(f"JSON root must be an object: {path.relative_to(ROOT)}")
        return {}
    return payload


def check_packaged_hygiene(errors: list[str]) -> None:
    targets: list[Path] = [
        ROOT / "SKILL.md",
        ROOT / "manifest.json",
        ROOT / "README.md",
        ROOT / "readme-EN",
        ROOT / "agents/interface.yaml",
    ]
    for folder in ("references", "scripts"):
        folder_path = ROOT / folder
        if folder_path.is_dir():
            targets.extend(sorted(p for p in folder_path.rglob("*") if p.is_file() and "__pycache__" not in p.parts))
    skill_ir = ROOT / "reports/skill-ir.json"
    if skill_ir.is_file():
        targets.append(skill_ir)

    for path in targets:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = path.relative_to(ROOT).as_posix()
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                errors.append(f"secret/private-path hygiene failure ({label}) in {rel}")


def check_nested_skills(errors: list[str]) -> None:
    for dirname in NESTED_SCAN_DIRS:
        base = ROOT / dirname
        if not base.is_dir():
            continue
        for candidate in base.rglob("*"):
            if candidate.is_file() and candidate.name.lower() == "skill.md":
                errors.append(f"nested SKILL.md entrypoint forbidden: {candidate.relative_to(ROOT).as_posix()}")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    errors: list[str] = []
    for relative in REQUIRED_PATHS:
        if not (ROOT / relative).is_file():
            errors.append(f"missing required file: {relative}")

    manifest = load_json(ROOT / "manifest.json", errors)
    skill_path = ROOT / "SKILL.md"
    skill = skill_path.read_text(encoding="utf-8") if skill_path.is_file() else ""
    skill_bytes = skill_path.stat().st_size if skill_path.is_file() else 0
    interface = (ROOT / "agents/interface.yaml").read_text(encoding="utf-8") if (ROOT / "agents/interface.yaml").is_file() else ""
    trigger_cases = load_json(ROOT / "evals/trigger_cases.json", errors)
    scenarios = load_json(ROOT / "evals/scenario_matrix.json", errors)

    frontmatter = re.search(r"^---\s*$([\s\S]*?)^---\s*$", skill, re.MULTILINE)
    version = re.search(r'^\s*version:\s*["\']?([^"\'\s]+)', frontmatter.group(1) if frontmatter else "", re.MULTILINE)
    if not frontmatter:
        errors.append("SKILL.md has no YAML front matter")
    if not version:
        errors.append("SKILL.md front matter has no version")
    elif version.group(1) != manifest.get("version"):
        errors.append("SKILL.md and manifest.json versions differ")

    budget = manifest.get("context_budget_bytes")
    if not isinstance(budget, int) or budget <= 0:
        errors.append("manifest.json context_budget_bytes must be a positive integer")
    elif skill_bytes > budget:
        errors.append(f"SKILL.md size {skill_bytes} exceeds context_budget_bytes {budget}")

    for rel_link in sorted(set(LINK_RE.findall(skill))):
        if not (ROOT / rel_link).is_file():
            errors.append(f"SKILL.md links to missing file: {rel_link}")

    for marker in REQUIRED_MODE_MARKERS:
        if marker not in skill:
            errors.append(f"SKILL.md missing workflow marker: {marker}")
    for token in ("display_name:", "modes:", "- id: teardown", "- id: handoff", "- id: freeze", "- id: borrow", "- id: learn", "- id: resume"):
        if token not in interface:
            errors.append(f"interface.yaml missing declared interface token: {token}")
    gates = manifest.get("release_gates")
    if not isinstance(gates, dict):
        errors.append("manifest.json release_gates must be an object")
    elif "validate_skill.py" not in str(gates.get("validate_skill", "")):
        errors.append("manifest validate_skill gate does not name validate_skill.py")
    for section in ("should_trigger", "should_not_trigger", "near_neighbor"):
        if not isinstance(trigger_cases.get(section), list) or not trigger_cases[section]:
            errors.append(f"trigger_cases.json missing nonempty {section}")
    cases = scenarios.get("cases")
    modes = {case.get("mode") for case in cases} if isinstance(cases, list) else set()
    if not {"A", "B", "C", "D", "E", "resume"}.issubset(modes):
        errors.append("scenario matrix does not cover modes A, B, C, D, E, and resume")

    skill_ir_path = ROOT / "reports/skill-ir.json"
    if skill_ir_path.is_file():
        skill_ir = load_json(skill_ir_path, errors)
        pkg_ver = skill_ir.get("package", {}).get("version") if isinstance(skill_ir.get("package"), dict) else None
        if pkg_ver != manifest.get("version"):
            errors.append(f"reports/skill-ir.json package.version ({pkg_ver!r}) != manifest.json ({manifest.get('version')!r})")
        if "skill_version" in skill_ir and skill_ir.get("skill_version") != manifest.get("version"):
            errors.append(f"reports/skill-ir.json skill_version ({skill_ir.get('skill_version')!r}) != manifest.json ({manifest.get('version')!r})")

    check_nested_skills(errors)
    check_packaged_hygiene(errors)

    result = {
        "ok": not errors,
        "errors": errors,
        "version": manifest.get("version"),
        "skill_md_bytes": skill_bytes,
        "context_budget_bytes": budget,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 2


if __name__ == "__main__":
    raise SystemExit(main())
