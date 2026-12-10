# 多 Agent 跨时段协作协议（黑板模式）

多 Agent 并行的目的在于扩大独立探索宽度，不在制造重复文本。快速档始终单 Agent；只有任务可以互斥分区、互不踩踏时才启用并行 Worker。

## 1. 角色与档位

| 角色 | 职责 | 禁止事项 | 启用档位 |
|---|---|---|---|
| 主协调者（Coordinator） | 制定计划、分配预算、串行合并报告与证据账本、决定补查 | 不替 Worker 重复扫描 | 全部 |
| 模块 Worker | 负责一组互不重叠的模块，回传带 `file:line` 的隔离 artifact | 不直接改主报告和主账本 | 标准（≤3）/ 深度（3–5） |
| 提示词 Worker | 执行四路扫描与结构解读 | 不运行目标代码、不读 `.env` 值 | 深度（LLM/协议项目） |
| 社区 Worker | 按平台优先级联网检索并记录结构化来源 | 不把搜索摘要当实证 | 标准 / 深度 |
| 对抗复核者（Reviewer） | 查漏映射、重复计数、无证据结论与文档代码反证 | 不静默放行未收敛项 | P7/H7/E3（单 Agent 时由主协调者自任） |

## 2. 黑板文件与命名分工（项目根目录内）

所有模式的报告文件夹均建在用户目标项目根目录内，随用户语言命名并带 `YYYY-MM-DD` 时间戳；**底层机器黑板文件保持固定英文文件名**，确保 `scripts/validate_run.py` 在任何人类语言下都能离线校验：

```text
<项目根目录>/<模式报告名-YYYY-MM-DD>/
├── <模式报告名-YYYY-MM-DD>.md  # 主报告（随用户语言命名）
├── run-manifest.json           # schema_version(2.0), skill_version, run_id, target(含 commit_sha + worktree 指纹), tier, status, budget
├── task-ledger.json            # tasks: [{id, title, role, status, input_scope, output_path, transitions?, claimed_until?, heartbeat_at?, reason?, retry_after?}]
├── evidence-ledger.jsonl       # 每行一条 JSON：{id, kind, ref, level?, accessed?, confidence?, disproof?, actor?, status_snapshot?, from_status?, to_status?}
├── checkpoints/                # CP-<n>.json：{n, stage, checksum(64位SHA-256), timestamp, next, ok}
├── artifacts/<task-id>/        # Worker 隔离产物（含完成标志 STATUS: COMPLETE）
└── notes/                      # 分阶段过程笔记
```

主协调者只向 Worker 传递任务范围与红线，只接收产物路径、简短摘要与状态，避免上下文传话失真。

## 3. 并发、单写者与冲突规则

- **互斥分区与租约（B8）**：每个任务同一时间只能有一个租约持有者。`claimed` 任务可带 `claimed_until` 与 `heartbeat_at`（ISO 8601）。`scripts/validate_run.py` 离线校验时间格式与状态约束；实际墙钟过期与死心跳释放由续跑协调者在运行时对照当前时钟判定。会话结束前显式释放租约（置 `done` 或改回 `pending`）。
- **状态机连续链（B4）**：合法转移为 `pending → claimed → done|blocked|failed`，以及 `blocked|failed → pending|claimed`，`done` 为终态。`validate_run.py` 强制校验每步合法性、相邻条目首尾衔接（`transitions[i].from == transitions[i-1].to`）及末态一致，并在报错中附结构化拒绝码（`action_not_allowed` / `status_conflict` / `revision_conflict` / `assignment_required` / `blocked_status_missing`）。
- **双文件单写者串行合并**：主报告（如 `<拆解报告-YYYY-MM-DD>.md`）与 `evidence-ledger.jsonl` 均只允许由主协调者串行写入，杜绝多 Worker 并发追加造成 JSONL 交错写坏。
- **证据去重与冲突并存**：相同规范化路径或 URL 合并去重；两个 Worker 得出冲突结论时，双方均登记进 `evidence-ledger.jsonl` 并互填 `disproof`，交 P7 对抗复核裁决，禁止“后写覆盖先写”。
- **半写防护**：缺少完成标志的 artifact 视为残缺产物，忽略并重做该任务。

## 4. 断点续跑规则

用户触发“继续上次未完成的拆解”时：定位对应项目根目录下的目标报告文件夹 → 读取 `run-manifest.json` → 校验 `schema_version`（非 `2.x` 拒绝自动续跑并给出迁移说明）→ 运行 `python scripts/validate_run.py <报告目录>` 核验账本与 `checkpoints/CP-*.json` → 仅继续 `task-ledger.json` 中尚未 `done` 的任务，绝不重跑已完成阶段。

## 5. 资源预算与冻结（B7，全模式共用）

| 预算项 | 快速 | 标准 | 深度 |
|---|---|---|---|
| 并行 Worker | 1（单 Agent） | ≤3 | 3–5 |
| 联网查询总数 | ≤4 | ≤12 | ≤24 |
| 单文件读取 | >2,000 行先采样 | 同左 | 深读放宽 |
| 每任务重试 | ≤2 | ≤2 | ≤2 |
| 默认跳过项 | 二进制、vendor、node_modules、模型权重、数据库转储、压缩包 | 同左 | 同左 |

**耗尽即冻结**：任一预算项耗尽时，立刻将受影响任务标 `blocked` + `reason: "budget_exhausted"` + `retry_after: <ISO 8601>`，在 checkpoint 记 `blocked_external` 与恢复时刻并更新 `run-manifest.json`，到点自动恢复续跑，绝不静默降档或悄悄砍内容。

## 6. 高风险关键项的并行副本交叉验证（可选）

仅用于“错了代价极高”的核心修复（如认证、计费、数据迁移）：让多个独立副本在隔离分支上按同一需求与红线分别实现，再由非作者 Agent 交叉互审，主协调者只按测试结果与 `file:line` 择优合并。常规任务走单副本 + 对抗复核即可。
