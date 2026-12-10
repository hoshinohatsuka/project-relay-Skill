# 迭代报告 v5.0.0：全量缺陷修复、项目内直出拓扑与全模式四维思考升级（2026-12-10）

基线 commit：`0842762ce7adea118adfdb81efe18053fe220932`（v4.1.1）· 安全锚点 tag：`pre-v5-deep-refactor`。

## 1. 触发源与用户拍板摘要

1. 按优先级修复本仓模式 A 自拆解报告（`拆解分析/TEARDOWN_REPORT.md`）定位的全部代码、门禁、性能与文档漂移问题（G-01～G-08、P4c-1～P4c-6 与历史 A-03/04/05/09/10）。
2. 全模式报告与目录直出用户项目根目录（废除 `.ai/` 隐藏目录与外部 `oss-teardown/`），统一采用 `<模式报告名>-YYYY-MM-DD/<模式报告名>-YYYY-MM-DD.md` 动态多语言命名（专业术语由 AI 自主保留原文；底层黑板账本保持固定英文名以兼容离线校验）。
3. 任何模式遇到纯远程 GitHub URL 时，AI 必须先提问：“是否克隆项目？克隆的话您要克隆在哪里？”拒绝克隆则诚实告知并放当前工作区（无工作区时放桌面）；同意克隆则放指定路径或当前工作区克隆仓内。模式 D 参考项目保持绝对只读，其拆解收纳于 `<用户项目>/<借鉴报告-YYYY-MM-DD>/<参考项目名-拆解报告-YYYY-MM-DD>/`。
4. 模式 D（用户项目 + 参考项目双线独立）与模式 E 前置自动核对最新状态（`HEAD SHA` + 工作区 diff），缺失或变更时先跑完整模式 A 独立拆解。
5. 模式 B 废除 `.ai/` 零散七件套，整合为单一《接手报告》，有前任模式 C 时嵌套在模式 C 交接文件夹内，盲接时直出项目根。
6. 去口号化融合三份参考资料（三层认知穿透、首尾注意力闭环与微样例、八不工程铁律含不造重复接口）与外部依赖双层规则（执行层归因且禁改第三方包；认知/审计层不盲信黑箱）。
7. 全模式嵌入“第一性原理 + 对抗式 + 墨菲定律 + 联网调研”四维深度思考（模式 C 先落盘保命骨架再补四维深度交接，额度濒危未及联网项移交模式 B 必查清单；模式 E 含后续会话持续学习生效规则）。
8. 全仓文档与双语 README 执行 `/humanizer` 表达优化，新增「重大改动！」「模式 B + C 跨 Agent 迁移使用方法」并优化致谢（保留全部原有鸣谢）；允许上下文预算上调至 `45,000` 字节，配套会话上下文软预算放宽至 `≤12KB`。
9. 门禁全绿后在开发仓做本地 `git commit`（暂不 push），并同步更新 Antigravity 实体副本。

## 2. 缺陷修复对照表（拆解报告 → 落点）

| 缺陷编号 | 根因 | 修复落点 |
|---|---|---|
| G-01 | `validate_run.py` 未检 `checkpoints/` | 新增 `check_checkpoints()` 校验 `CP-*.json` 结构与 64 位 SHA-256，并在正反夹具补充 `CP-1.json` |
| G-02 | `TRANSITION_DENIED_CODES` 未使用且未检转移链首尾衔接 | 在 `check_task_transitions()` 校验 `frm == prev_to`，错误输出带拒绝码；`invalid-transition-run` 新增 `T-005` 断链负例 |
| G-03 | 离线脚本与墙钟租约过期语义边界未明 | 在 `validate_run.py` 文档字符串与 `multi-agent-handoff.md` 明确职责边界 |
| G-04 / P4c-1 | `validate_skill.py` 漏检多项 `manifest.json` 门禁 | 补齐 21 路径、`SKILL.md` 链接、`context_budget_bytes` (`45000`)、无嵌套 `SKILL.md`、密钥/本机隐私路径扫描与 `skill-ir.json` 版本一致检查 |
| G-05 / A-03 / A-04 | `readme-EN` 漏模式 D/E 与表格断裂，中文链接误指 `/edit/`，缺 Python 下限 | 重写双语 README 并 `/humanizer` 润色，修复链接、表格、反引号、故障表与 `Python >= 3.9` 前置条件 |
| G-06 / A-09 | `reports/skill-ir.json` 滞留在 4.0.0 | 同步 `package.version` 与顶层 `skill_version` 为 `5.0.0` 并补全资源列表 |
| G-07 | `evals/EVALUATION_PLAN.md` 滞留 v3.1.0 | 升级为 `2.0.0` 覆盖全部 v5.0.0 规则与 9 条确定性验证命令 |
| P4c-2 / P4c-3 | `check_license.py` 未预编译正则、先读全文再截断、漏 `manifest.json` 与缺 LICENSE 矛盾 | 预编译正则、流式定长读、新增 `manifest.json` 并补全 README 声明缺失矛盾检测 |
| P4c-4 | `evaluate_triggers.py` 内层循环重复 `casefold()` | 启动预折叠词表，每条用例仅折叠一次 |
| P4c-5 / P4c-6 | `validate_run.py` 循环内 `import datetime` 与全量 `splitlines()` | `datetime` 移至顶层导入，`evidence-ledger.jsonl` 改为流式迭代并新增 `level` 校验 |
| A-05 / A-10 | `evidence-ledger.jsonl` 并发写未明示；缺 `schema_version` 负例夹具 | `multi-agent-handoff.md` 明确双文件单写者；新增 `evals/fixtures/invalid-schema-version` |

## 3. 诚实边界与未验证项

- **validated**：离线确定性门禁全部实测通过（见交付验证日志：`validate_skill.py`、`evaluate_triggers.py` 60/60、`validate_run.py` 5 套夹具 + `拆解分析` 真实运行目录、`check_license.py` 正反例、CommonMark fence 平衡检查、Antigravity 实体副本冒烟）。
- **missing evidence（hypothesis）**：真实多宿主（Antigravity/Claude Code/Codex/ZCode）语义路由命中率；纯远程 URL 提问交互在弱模型上的长期遵从率；模式 E 后续对话持续学习规则在超长会话中的保持率。
