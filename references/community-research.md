# 联网社区调研与外部查证规范

联网调研用于查证社区口碑、真实踩坑、外部依赖锁定版本的变更风险，以及学习/迁移参考。铁律：**没有可核验引用就不下结论**。

## 1. 平台优先级与预算

| 优先级 | 平台 | 检索方式 | 适用场景 |
|---|---|---|---|
| P0（必做） | GitHub 本仓与官方文档 | Issues / Discussions / Releases / 官方 Changelog | 事实核验、已知 Bug、破坏性变更 |
| P1 | Stack Overflow | `"<project>" site:stackoverflow.com` | 真实报错与用法坑 |
| P1 | HuggingFace | 站内 Models / Papers / Spaces 检索 | ML/LLM 相关项目 |
| P2 | X / Twitter | `"<project>" site:x.com OR site:twitter.com` | 作者动态与一手反馈 |
| P2 | YouTube | `"<project>" tutorial review site:youtube.com` | 实操演示与评测 |
| P3（尽力） | 知乎 | `"<项目名>" site:zhihu.com` | 中文深度拆解 |
| P3 | 小红书 | `"<项目名>" 小红书` | 中文上手反馈（注意剔除营销软文） |
| P3 | Facebook / LinkedIn | 站内限定检索 | 团队发布动态，快速扫过即可 |

预算（单次运行检索/抓取调用合计）：快速 ≤4、标准 ≤12、深度 ≤24。优先覆盖 P0/P1，预算用完即收尾，在报告中透明声明已覆盖平台与未覆盖平台。若触发外部配额耗尽，按 B7 规则冻结任务并写明 `retry_after`。

## 2. 按模式定制的查询模板

### 模式 A（项目拆解）
- 口碑与踩坑：`<project> review` / `<project> 值得学吗` / `<project> 踩坑`
- 竞品对比：`<project> vs <竞品>`（竞品由 P2/P4 得出）
- 重大事故与演进：`<project> breaking change` / `<project> roadmap`

### 模式 B / C（对抗式稳定交接与排障查证）
- 外部依赖锁定版本核查：`<package> <version> breaking change OR regression` / `<package> changelog`
- 报错与环境怪癖：`<tool/runtime> "<报错关键词>" site:github.com OR site:stackoverflow.com`
- 安全与弃用 API：`<library> deprecated <api_name>`
- **模式 C 紧急兜底**：额度极度告急或离线无法联网时，先保命落盘，把必须联网查证的依赖版本或报错项写入《交接报告》的“待模式 B 接手必查联网清单（标 `missing evidence`）”，由模式 B 接手时强制补查核销。

### 模式 D（双项目借鉴对比）
- 迁移踩坑：`<参考项目> 借鉴 踩坑` / `<框架> migration pitfalls` / `<参考项目> best practices`
- 许可证与合规争议：`<参考项目> license 争议`（仅作线索，事实以 `LICENSE` 与 `check_license.py` 为准）

### 模式 E（教学与持续学习）
- 入门教程与避坑：`<项目> tutorial` / `<项目> 入门 教程` / `<项目> beginner mistakes`
- 前置技术补课：`<语言/框架> official docs`（优先官方文档与高质量开源教材）

## 3. 记录格式与防编造纪律

写入 `notes/06-community.md` 与 `evidence-ledger.jsonl`（每条社区证据必须含 `http...` URL 与 `accessed` 日期）：

```markdown
- [口碑|坑|教程|对比|依赖核查] 结论一句话（区分事实与观点） — 平台，URL，访问日期 YYYY-MM-DD，作者/频道，发布时间，来源类型（官方|一手用户|媒体|SEO），可访问状态
```

- **搜索摘要只作线索**：未能打开核对原文时，必须显式标为“摘要级证据”并降权。
- **区分热度与质量**：星标数和点赞数只说明曝光度，不代表代码质量。
- **诚实记录缺失**：遇 0 结果、网络受限或登录墙，写 `missing evidence: <平台>`，绝不用缓存片段冒充全文。
- **剔除同名干扰**：发现同名无关项目时核对 owner/repo 与技术栈，排除并记录排除说明。
- **与代码冲突时的裁决**：代码事实优先于任何社区帖子或 README 宣传，分歧显式写入报告的复核与分歧节。
