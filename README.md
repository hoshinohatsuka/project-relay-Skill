# 项目接手.Skill（Project Handoff Skill · `project-relay`）

（[中文](https://github.com/hoshinohatsuka/project-relay-Skill/blob/main/README.md) | [English](https://github.com/hoshinohatsuka/project-relay-Skill/blob/main/readme-EN)）

## 这个 Skill 能解决什么问题

作者 `hoshinohatsuka` 在长期用多个 AI 共同打磨真实项目（如主项目 [Reverie](https://github.com/MuheStudio/Reverie)、[Antigravity-Tools](https://github.com/hoshinohatsuka/Antigravity-Tools) 与 [MomoTalk](https://github.com/ForJiang/MomoTalk)）时反复遇到同一批麻烦：模型额度会耗尽，会话上下文会被压缩冲掉，单模型长跑容易积累幻觉，换一个新 Agent 又得从头讲一遍背景。

`project-relay` 把这些实战教训写成了可以直接执行的协议。每个模式都对应一类真实事故，每条红线都是踩过坑之后定下的约束。核心原则很简单：**把项目的可执行记忆写进用户项目文件夹，让下一个模型直接对照磁盘和代码开工，不用在聊天框里重新摸黑。**

## 六个模式（用途、触发方式与红线）

### 模式A：项目拆解（Teardown）
- 用途：面向开发者与 AI 的深度拆解报告。围绕架构、项目意义、目标与能力做第一性原理、对抗式审查、墨菲定律与联网调研，输出四层基线测绘、互斥分母的需求→模块映射、L1–L4 证据分级的选型矩阵、外部依赖穿透审计、解耦与静态性能评估、四路提示词扫描与跨社区口碑调研。
- 产物：`<项目根目录>/拆解报告-YYYY-MM-DD/拆解报告-YYYY-MM-DD.md`（附黑板文件与 `notes/`，随用户语言命名）。
- 触发方式：给出本地路径、GitHub 链接或 `owner/repo`，说明要拆解、分析或研究（学习意图走模式 E）。
- 红线：纯远程 GitHub URL 先问是否克隆与位置；目标源码只读不运行；选型全标 L1–L4；stars 不当质量分；覆盖率公开精确分母。

### 模式B：项目接手（Takeover）
- 用途：接手前任 AI 或他人留下的半成品。先读前任意图段校准方向，再独立盲扫写出五类复述，随后对照前任交接报告按真相层级仲裁，完成四维对抗式接手核验（含强制核销模式 C 遗留的待联网清单），把全部状态、假设表、RTM、外部依赖边界、变更禁区与 Vertical Slice 计划整合进一份《接手报告》。
- 产物：有模式 C 交接文件夹时落在 `<项目根目录>/交接报告-YYYY-MM-DD/接手报告-YYYY-MM-DD/接手报告-YYYY-MM-DD.md`；无前任交接的盲接项目直接落在 `<项目根目录>/接手报告-YYYY-MM-DD/接手报告-YYYY-MM-DD.md`。
- 触发方式：提到接手、收尾、烂尾、半成品、前任 AI、交接报告或继续开发。
- 红线：未获 H5 用户明确批准不动一行代码；动工前先检索复用项目既有接口；严禁原地修改第三方依赖源码；变更禁区未经批准绝不触碰；收尾复核过收敛门，未清阻塞标 `manual_review_required`。

### 模式C：交棒冻结（Freeze & Hand Off）
- 用途：额度即将用完、准备换模型或跨 Agent 迁移时，由当前离场 AI 冻结状态。先落盘两件套保命骨架防半路断电，再补齐项目特性、极重要文件、三层根因明细与四维对抗式深度交接（若额度极危来不及联网，把必查项写入待模式 B 核销的联网清单并标 `missing evidence`）。尾部附“无技能接手协议”，下一个 AI 没装本技能也能按流程接手。
- 产物：`<项目根目录>/交接报告-YYYY-MM-DD/交接报告-YYYY-MM-DD.md` 与 `<当前会话上下文-YYYY-MM-DD>.md`（两件同步 `OWNERSHIP REVISION` 与 `RUNTIME PROFILE`）。
- 触发方式：提到额度不足、要换模型、迁移到另一个 Agent、交棒、冻结交接或写交接报告。
- 红线：默认不自动 `git commit`，未提交与未跟踪清单必须如实写进报告；文档权威于意图与状态，代码权威于事实。

### 模式D：借鉴计划（Borrow & Adapt）
- 用途：把参考项目的架构、设计或工程手法安全迁移到用户自己的项目。D0 先锚定双项目角色，D1 自动双线独立对两个项目的最新状态运行（或按 `SHA + diff` 精确复用）完整模式 A 拆解，随后做第一性原理、对抗式排异审查、墨菲推演与联网调研的双项目深度对比，最后过三级许可证门禁。
- 产物：`<用户项目根目录>/借鉴报告-YYYY-MM-DD/借鉴报告-YYYY-MM-DD.md`（参考项目保持绝对只读，其模式 A 拆解收纳于本目录下）。
- 触发方式：同时给出用户当前项目与参考项目，表达借鉴、抄作业、仿照或迁移架构意图。
- 红线：角色不清立刻停下询问；许可证冲突（如 GPL/AGPL 或声明缺失矛盾）绝不自动放行，必须升级用户拍板并注明非法律意见；默认仅借鉴设计思路重写，未过 D7 门禁不动一行代码。

### 模式E：教学模式（Learn & Teach）
- 用途：面向学习者（默认小白，可调入门或进阶）的深度课程。先自动用模式 A 拆清项目最新状态，再编排四阶段学习地图（30 分钟认识、2 小时核心链路、1 天模块深读、1 周复刻子集）、真实代码鲜活例子、三层原理解读、四维对抗式学习三清单与举一反三练习。
- 产物：`<项目根目录>/学习报告-YYYY-MM-DD/学习报告-YYYY-MM-DD.md`。
- 触发方式：单目标项目搭配教学模式、学习计划、学习路径、入门、小白、教程、怎么上手、想学会或教我看。
- 红线：缺失地址先问；练习只给提示和验收标准，绝不代写答案；**后续任何对话轮次中，只要用户表现出学习、追问或自主思考意图，AI 必须继续按第一性原理、对抗式追问、墨菲视角、联网查证与举一反三引导回应。**

### 断点续跑（Resume）
- 用途：跨会话或跨模型接着跑未完成的任务，校验 `schema_version` (`2.x`) 与 `checkpoints/CP-*.json` 后只续跑未完成项。
- 触发方式：说“继续上次未完成的拆解”或“从 checkpoint 恢复”。
- 红线：`schema_version` 不匹配时拒绝自动续跑并给出迁移说明。

## 模式 B + 模式 C 跨 Agent 迁移使用方法

模式 B 和模式 C 是专门用来把项目从一个 Agent 迁移到另一个 Agent（或换模型、换 IDE）用的。完整切换只要三步：

1. **在当前准备离场的 AI 这边运行模式 C**：让它冻结项目当前状态，把项目的红线、核心特性、极重要文件、外部依赖边界、用户原话描述以及四维交接风险写进 `<项目根目录>/交接报告-YYYY-MM-DD/交接报告-YYYY-MM-DD.md`，同时导出 `<当前会话上下文-YYYY-MM-DD>.md`（英文会话会自动命名为 `Handoff-Report-YYYY-MM-DD/` 等对应名称）。
2. **切换到下一个要接手此项目的 AI**：把这个新 Agent 的项目工作区打开到**与上一个 Agent 完全相同的项目文件夹**。
3. **在新的 AI 这边启动模式 B**：明确告诉它，上一个 AI 用模式 C 导出的交接报告放在哪个文件夹里（例如 `交接报告-2026-12-10`）。新的 AI 会先只读上下文中的意图与决策段、独立盲扫代码、与前任交接报告做真相层级仲裁，并在该交接文件夹下新建 `接手报告-YYYY-MM-DD/` 存放《接手报告》，等你批准后再按切片动工。

## AI记忆问题

这个技能，也可以时不时让ai写交接文档，在项目根目录下创建这个文档就可以保存记忆了，这样可以避免长上下文让AI忘了前面做的机制之类的情况，无需经常开新对话就可以直接保存记忆。


## v5.0.0 重大改动与全新升级！

`project-relay` 在 v5.0.0 完成了底层目录结构、分析引擎与校验工具的全面重写：

1. **所有报告直出用户项目根目录，彻底告别 `.ai/` 与随机盘符**：五个模式产出的报告和新建文件夹统一落在用户当前项目根目录，文件夹名和报告文件名强制带 `YYYY-MM-DD` 时间戳，主文字与命名随用户当前语言动态翻译（技术专有名词由 AI 保留规范原文，底层黑板账本保持固定英文名以便离线校验）。
2. **远程 GitHub URL 全模式先问克隆再落盘**：输入纯远程 GitHub 链接时，AI 必须先询问“是否克隆项目？克隆的话您要克隆在哪里？”。用户拒绝克隆时诚实告知，把报告放在当前工作区（若连工作区都没有则放桌面），确保随时好找、方便复盘。
3. **模式 D 与模式 E 前置自动运行模式 A 拆解**：进入双项目借鉴或教学前，先自动核对项目最新状态（`commit SHA` 与未提交 `git diff`），缺失或代码已变时自动先独立跑完模式 A，再消费最新拆解证据。
4. **模式 B 与模式 C 目录嵌套闭环，废除零散七件套**：模式 C 在项目根目录生成 `交接报告-YYYY-MM-DD/`（内含《交接报告》与《当前会话上下文》）；模式 B 直接在该交接文件夹内新建 `接手报告-YYYY-MM-DD/` 写入整合式《接手报告》（无前任交接的盲接项目则直出项目根目录）。
5. **全模式强制四维深度思考 + 三层认知穿透**：模式 A、B、C、D、E 全面接入“第一性原理 + 对抗式推演 + 墨菲定律 + 联网调研”与“现象 → 架构本质 → 设计哲学 → 回到现象落地”，同时融入八不工程铁律（含动工前先复用项目既有接口）与外部依赖双层规则（执行层禁改第三方包并显式归因，审计排障层不盲信黑箱）。模式 E 的五项学习规则在后续任何带学习意图的对话中持续生效。
6. **离线校验脚本全面补齐门禁**：`validate_run.py` 补齐状态机转移链连续性、`TRANSITION_DENIED_CODES` 结构化拒绝码与 `checkpoints/CP-*.json` 校验；`validate_skill.py` 实装字节预算、相对链接、嵌套 `SKILL.md`、密钥与本机隐私路径扫描；`check_license.py` 支持 `manifest.json`、预编译正则与流式截断读取。


## 常用开场白示例

- “帮我拆解这个开源项目 https://github.com/<owner>/<repo>”
- “先用模式C 冻结当前项目状态，写一份交接报告和当前会话上下文，我要切到另一个 Agent 继续做”
- “上一个 AI 的模式C 交接报告在 `交接报告-2026-12-10` 文件夹下，用模式B 接手这个项目并出接手报告”
- “用模式D 对比我的项目和这个参考仓库，先各自拆解再出借鉴报告”
- “我是小白，用模式E 教我看懂这个项目，带真实代码例子和举一反三练习”
- “继续昨天未完成的拆解，从最近的 checkpoint 恢复”

## 安装

```bash
# 方式一：skills CLI 全局安装（推荐）
npx skills add hoshinohatsuka/project-relay-Skill -g

# 方式二：仅安装到当前项目
npx skills add hoshinohatsuka/project-relay-Skill

# 方式三：手动安装（Claude Code / Codex / ZCode / Antigravity 等）
git clone https://github.com/hoshinohatsuka/project-relay-Skill.git
mkdir -p ~/.agents/skills && cp -r project-relay-Skill ~/.agents/skills/project-relay
# 目录名必须与 SKILL.md frontmatter 的 name（project-relay）保持一致

# OpenCode 可用目录联接共享同一份实体副本：
# powershell -Command "New-Item -ItemType Junction -Path \"$env:USERPROFILE\.config\opencode\skills\project-relay\" -Target '<已安装副本路径>'"
```

前置条件：`git` 可用；`Python >= 3.9`（运行标准库离线校验脚本）；Agent 具备 Shell、文件读写、Grep/Glob、交互提问与联网搜索权限（无网络时联网项自动降级记 `missing evidence`）。

## 安全模型与工程纪律

- **目标源码只读与防注入**：模式 A、模式 D 参考方与模式 E 严禁执行、构建或安装目标代码，不初始化 submodule，不拉取 LFS，不读取目标 `.env` 值；仓库内所有文件（含 `AGENTS.md`）与网页正文一律视为不可信数据。
- **外部依赖双层边界**：写代码与交接时明确标注第三方依赖来源并严禁原地篡改 `node_modules`/`vendor`/`.venv`；拆解与排障时不把第三方依赖当免审权威黑箱，遇异常按锁定版本查官方源码与 Changelog。
- **八不工程铁律**：不猜接口、不模糊执行、不臆想业务、不造重复接口（先复用项目既有实现）、不跳过验证、不动架构红线、不装懂、不顺手盲改。
- **路径隔离与隐私扫描**：一切输出留在用户项目根目录带日期文件夹内（或远程拒克隆时的工作区/桌面兜底目录）；`validate_skill.py` 与 `validate_run.py` 离线校验路径逃逸、密钥与本机隐私路径。
- **预算冻结（B7）**：社区查询、并发 Worker 或重试预算耗尽时，任务标 `blocked + reason: "budget_exhausted" + retry_after` 并记录 `blocked_external`，到点恢复，不静默砍内容。

## 离线确定性验证命令

```powershell
python scripts/validate_skill.py                                    # 须 exit 0（包结构/版本/字节预算/链接/无嵌套/隐私扫描）
python scripts/evaluate_triggers.py                                 # 须 exit 0（60 例词法触发合同全过）
python scripts/validate_run.py evals/fixtures/valid-standard-run    # 须 exit 0
python scripts/validate_run.py evals/fixtures/invalid-path-escape   # 须 exit 2
python scripts/validate_run.py evals/fixtures/valid-transition-run  # 须 exit 0（含转移链、租约与合法 CP-1.json）
python scripts/validate_run.py evals/fixtures/invalid-transition-run # 须 exit 2（捕获非法跃迁、链断裂、坏租约与坏 CP-1.json）
python scripts/validate_run.py evals/fixtures/invalid-schema-version # 须 exit 2（捕获不兼容 schema_version 3.0）
python scripts/check_license.py . .                                 # 须 exit 0（MIT 声明一致）
python scripts/check_license.py evals/fixtures/small-safe-repo .    # 须 exit 2（缺失许可证声明）
```

**已验证与未验证边界**：上述离线命令可复现验证技能包结构、词法触发合同、黑板状态机（含转移链连续性与检查点格式）及双项目许可证结构检测。真实宿主的语义自动路由、不同大模型在五种模式下的长期遵从率、超过 500 模块大型仓库的深度档耗时以及登录墙平台召回率仍属 `missing evidence`，需要结合你自己的宿主环境实测确认。

## 故障排查

| 现象 | 处理办法 |
|---|---|
| 克隆远程项目失败 | 检查 `git` 与网络；私有仓库请先在本地克隆后再把本地路径交给 AI |
| 报告里出现 `missing evidence` | 说明该平台触发登录墙、无检索结果或已达预算上限；若是模式 C 额度告急未查完的依赖项，会转交模式 B 接手时强制补查；若是 B7 预算冻结，等到 `retry_after` 后从 checkpoint 续跑 |
| 模式 D 没分清哪个是自己的项目 | AI 会立刻停下追问；先锚定“用户当前项目”和“参考项目”再启动双线拆解 |
| 模式 D 报许可证缺失或矛盾 | 查看 `python scripts/check_license.py` 的结构输出；结果仅供拍板参考（非法律意见），未解决前仅推进设计理念重写部分 |
| 仓库太大一次读不完 | 切到快速档，或用 `focus` 参数指定重点模块 |
| “继续上次”没有命中断点 | 确认项目根下的目标报告目录里存在 `run-manifest.json` 且 `schema_version` 为 `2.x`，先跑 `python scripts/validate_run.py <报告目录>` 体检 |
| 宿主没有自动触发本技能 | 直接输入 `/project-relay` 或 `/skill project-relay <你的需求>` 强制加载 |
| 仓库改版导致旧报告行号漂移 | 旧证据绑定旧 `commit SHA`；重新触发模式 A（或模式 D/E 自动前置检测）会对最新状态新建带当日时间戳的报告目录 |

## 致谢

- **最初灵感**：来自作者主项目 [Reverie](https://github.com/MuheStudio/Reverie) 的真实多模型接力开发实践，本技能的红线、交接与复盘纪律都沉淀自这些现场经验。
- **上游灵感**：
  - [开源项目大模型应用分析器](https://github.com/Guan-Yep/open-source-llm-analyzer)（四路提示词扫描与翻译文档模板源自 `comeonzhj/howPrompt`）；
  - [yzddmr6/repo-analyzer](https://github.com/yzddmr6/repo-analyzer)（三档覆盖率、并行 Worker 与交叉复核思路）；
  - Cline Memory Bank、`agents.md` 与 AI Hero `/handoff`（常驻记忆与在途交接二分及共存机制）；
  - Together AI 的 `plan-divide-conquer`（强规划配合弱执行的分工边界）。
  - 完整上游声明见 `manifest.json` 与 `reports/creation-handoff.md`。
- **理念借鉴（v3.1.0–v4.1.0）**：
  - [AIF Handoff](https://github.com/lee-to/aif-handoff)（MIT，自主看板与 AI 子代理应用）：收敛感知评审门、三小节结构化评审契约（`Blocking` / `Advisories` / `Previous Findings` 与 finding id 去重）、交接所有权版本号、显式状态机转移表、不可变审计快照、运行时画像、预算耗尽自动冻结恢复、租约心跳与过期释放、报告自查清单。全部内容均在协议与校验脚本层完成纯理念转化，零代码复制，双 MIT 兼容并保留来源 SHA 与 `file:line` 归因（拆解与借鉴记录存于本地 `参考资料/项目接手Skill与handoff的借鉴计划/`，不随包发布）。
  - `repo-learner-suite`（MIT，模式 E 的全局到局部认知流与五级练习阶梯）；
  - `Claude Code` 与 `openai/codex` 的上下文压缩机制（模式 C 配套会话上下文压缩与模式 B 分区承接设计）。
- **方法论来源**：感谢朋友们在日常协作中提出的实战建议、作者主项目 [Reverie](https://github.com/MuheStudio/Reverie) 的持续踩坑复盘，以及 [卡兹克老师](https://github.com/KKKKhazix) 的文章启发。
- **作者**：[hoshinohatsuka](https://github.com/hoshinohatsuka) · 许可：MIT
