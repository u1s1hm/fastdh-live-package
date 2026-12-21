# FastDH 字段指南

本表供 Agent 生成内容包、填写 `LiveScript_Nonempty_Line_Index.md` 与 `Media_Resources_and_Pending_Checks.md`、以及 `fastdh-console-upload` 自动编译使用。每项注明：**可选枚举/范围**、**字段作用**、**平台默认**、**本技能推荐默认**，以及**状态标识**（`confirmed` / `needs regression`）。

| group | field / UI label | JSON path | options / range | role & behavior | platform default | skill recommended default | status |
|---|---|---|---|---|---|---|---|
| identity | Agent Name | `bot_profile.name` | 1–120 chars | 运营可识别角色名；不代替 `agt_` ID | — | 中文或项目名 (`set`) | confirmed |
| identity | Agents.md | `bot_profile.agents_md` | Markdown text | 行为约束、语言与专有名词白名单、趣测/塔罗玩法与安全条款 | `""` | 完整 5 节 + 玩法题库 (`set`) | confirmed |
| identity | Soul.md | `bot_profile.soul_md` | Markdown text | 人格、语气、6 组对话示例、事实边界 | `""` | 完整 4 节 + 6 示例 (`set`) | confirmed |
| identity | Scenario category | `scenario.category` | `conversation`, `live` | 对话或直播场景 | `conversation` | `live` | confirmed |
| identity | Scenario status | `scenario.status` | `draft`, `active`, `paused`, `archived` | 配置生命周期；修改不向运行中会话发停播 | `draft` | 准备期 `draft`，验收后 `active` | confirmed |
| identity | Scenario name | `scenario.name` | non-empty string | 场景管理名，建议标明主题/语言 | `New Scenario` | 中文管理名 (`set`) | confirmed |
| identity | Scenario instructions | `config.system_prompt` | string | 追加在 Agent 两份 MD 之后，仅放本场增量约束 | `""` | 仅放本场增量约束 (`EMPTY` or `set`) | confirmed |
| speech | Enable speech emotion delivery (W01) | `config.speech_emotion_enabled` | `false`, `true` | 控制下发 `say` 时是否附带每行情感 | `false` | **`true`** | confirmed |
| speech | Live script entries (W01) | `config.live_script_entries` | `[{id, text, emotion}]`; 9 tags (`natural, non, neutral, happy, sad, angry, fearful, disgust, surprised`) | 逻辑行情感记录；`non`/`neutral` 协议未区分听感 | `natural` per line | 逐行分配语义明确的 7 标签之一 | confirmed |
| speech | Generated script language (W03) | `config.live_script_language` | `English, Chinese, French, Spanish, Russian, German, Korean, Japanese, Indonesian, Vietnamese` | 内容生成语种；真实播出语言与专有名词由 `Agents.md` 锁死 | `English` | **`English`** | confirmed |
| context | Memory retrieval | `config.context_routing.memory` | `disabled`, `llm`, `always`, `hybrid` | 回复前按可信 `viewer_id` 召回记忆 | `disabled` | **`hybrid`** | confirmed |
| context | Memory results | `config.context_routing.memory_limit` | integer `1–50` | 最多召回记忆条数 | `6` | **`6`**（多轮记忆需求高时 `set` 为 `10`） | confirmed |
| context | Knowledge retrieval | `config.context_routing.knowledge` | `disabled`, `llm`, `always`, `hybrid` | 回复前检索 OpenFM 知识 | `disabled` | **`hybrid`**（0 知识文档时回退 `disabled`） | confirmed |
| context | Knowledge results | `config.context_routing.knowledge_limit` | integer `1–50` | 返回知识条数上限 | `6` | **动态：`clamp(上传OpenFM的MD总数, 1, 50)`** | confirmed |
| context | Knowledge library & domain | `config.context_routing.collection_id`, `.domain` | string pair | 启用知识检索必选且需同 Agent 归属 | `""` | 新建/指定 Agent 专属库 + `general` | confirmed |
| context | Capability authorization | `capability_grants`, `external_capability_grants` | auto-derived | 由记忆/知识/编排/规则自动推导，禁止手工篡改 | auto | 交平台自动推导 | confirmed |
| runtime | Live mode | `config.live_mode` | `manual`, `auto_online`, `auto_online_prologue`, `auto_knowledge`, `auto_knowledge_prologue` | 手工脚本或自动采集编稿模式 | `manual` | **`manual`** | confirmed |
| runtime | When content ends | `config.live_end_mode` | `graceful`, `loop` | 正文结束或循环（编排启用时另有节目循环） | `graceful` | **`graceful`** | confirmed |
| runtime | Live line interval (ms) | `config.live_line_interval_ms` | `100–120000` | 口播节奏提示间隔 | `1200` | **`1200`**（紧凑型可 `500`） | confirmed |
| runtime | Resume after interruption (s) | `config.live_interrupt_resume_seconds` | `0–300` | 互动打断后恢复提示秒数 | `30` | **`3`–`30`** | confirmed |
| runtime | Digital-human live chunking | `config.live_dh_chunk_mode` | `medium`, `sentence`, `line`, `hybrid` | 分句送数字人侧粒度 | `medium` | **`medium`** | confirmed |
| runtime | Scripts & materials | `live_script_md`, `live_prologue_md`, `live_mat_md` | Markdown strings | 权威正文 / 一次性开场（不入循环）/ 准备源材料 | `""` | 完整 `LiveScript.md`；按需用 `Prologue.md` / `LiveMat.md` | confirmed |
| runtime | Auto online source settings | `auto_source`, `auto_categories`, `auto_entries_per_category`, `auto_min_chars`, `auto_target_seconds_per_entry`, `auto_min_script_words`, `auto_min_script_lines`, `auto_prebuffer_scripts`, `auto_script_style` | 见平台面板 | 仅 `auto_online*` 自动准备流程使用 | 平台默认 | 仅选 `auto_online*` 时逐项指定 | confirmed |
| runtime | Auto knowledge settings | `knowledge_live_collection_id`, `knowledge_live_domain`, `knowledge_live_document_order`, `knowledge_live_loop_start_index`, `knowledge_live_loop_end_index` | 见平台面板 | 仅 `auto_knowledge*` 模式从知识库编稿使用 | 平台默认 | 仅选 `auto_knowledge*` 时使用 | confirmed |
| audience | Selected-comment queue | `config.live_audience` | `enabled` (`false/true`), `llm_enabled` (`false/true`), `reject_keywords` (`<=100`), `accept_keywords` (`<=100`), `reject_rules` (`<=8000`), `accept_rules` (`<=8000`), `capacity` (`1-200`), `expiry_seconds` (`null` or `1-86400`) | 拒收优先 → 接受词 → 可选 LLM（无接受条件时未拒绝默认放行）；离线期评论排队 180s；`reject_rules`/`accept_rules` 中文优先 | `enabled: false`, `capacity: 20`, `expiry_seconds: null` | 临时开启或默认；关键词用观众输入语种，语义规则用中文并排除指令碰撞词；**上线前须回归验证** | needs regression |
| orchestration | Programme sequence (W06/W07) | `config.live_programme` | `schema_version: "2"`, `enabled` (`false/true`), `loop_start`/`loop_end` (JSON 0-based `[start, end)`), `elements` (`<=500`) | 有序节目表；UI 支持 Position 移动 | `enabled: false`, `loop: null` | 有序节目时开启；严格不将 Prologue 放进循环 | confirmed |
| orchestration | Element type | `elements[].type` | `live`, `template_video`, `simulated_comment` | 实时口播（含自然断句互动）/ 预录离线视频 / 虚拟弹幕 | `live` | 三态协同：离线素材在 `template_video` 固定出场，并与 `live` 和 `simulated_comment` 对角错峰配合 | confirmed |
| orchestration | Template category & switch | `elements[].template_category`, `template_switch_mode` | category string; `GRACEFUL` / `HARD` | 控制进入此项模板时不跳帧；`script_exhausted` 时前端强制 `HARD` | `GRACEFUL` | **`GRACEFUL`**（`template_video` 必填精确类别） | confirmed |
| orchestration | Live element settings | `source` (`script`/`prologue`/`none`), `line_start` (`1-10000`), `line_end` (`0-10000`), `source_hash`, `background_loop`, `max_performances` (`null` or `1-10`) | 见左 | 口播绑定非空行段与 `source_hash`；底板循环；每轮表演上限（**禁用 `max_performances=1` 配 `performance_limit`**） | `source: script`, `background_loop: true`, `max_performances: null` | **`background_loop: true`（默认勾选循环播放背景模板）**、**`max_performances: null`（留空）** | confirmed |
| orchestration | Element end & timing (W09) | `end_condition`, `duration_seconds` (`1-86400`), `count_interaction_time` (`true`/`false`) | `video_ended`, `script_exhausted`, `duration`, `performance_limit`, `legacy` (仅虚拟弹幕) | 推进边界；`count_interaction_time=false` 仅在互动执行与等待时停表 | live: `script_exhausted`; video: `video_ended` | 实时口播默认 **`video_ended`**（无稿接话窗可用 `duration`）；离线视频 **`video_ended`** | confirmed |
| orchestration | Simulated comment (W10-W12) | `text` (`1-500`, single-line), `userId` (`1-64`), `userInfo` (`'{"nickname":"...","imgurl":""}'`) | 见左 | 下发 `brain.simulated_comment@1`；SENT 完成并立即推进下一项；`userId` 统一用 `_` 拼 `_<触发词>`（空格统一替换为 `_`，严禁空格与 `&`）或 `_LLM` | `userId: sim_viewer_001` | **比例与节奏按访谈选定（推荐弹幕主驱动 `1:2`–`1:3`，`Text` 用 2–7 词公屏短句/短词拼接）**；全表唯一；并发连发必配 `Per viewer` + 足额 `live` 消化窗 | confirmed |
| interaction | Rules of interaction | `config.interaction_workflows` | `<=50` rules; `trigger: comment`, `any_keywords` (`<=100`), `semantic`, `feedback`, `timing` (`after_current_speech`, `immediate`), `return_policy` (`resume`, `stay`, `finish`), `failure_policy` (`abort`, `continue`), `cooldown_seconds` (`0-86400`), `cooldown_scope` (`session`, `viewer`), `expiry_seconds` (`null` or `1-86400`) | 先全表按序查 `any_keywords` 子串匹配（同规则内亦先序匹配），不中再按序查 `semantic` | `enabled: true`, `timing: after_current_speech`, `return_policy: resume`, `failure_policy: abort`, `cooldown_scope: session`, `expiry_seconds: null` | **仅配 `Comments`（不配礼物/按钮/卡片）**；**常规规则 `cooldown=1`**（少触发彩蛋/重型动作抬高冷却），**`expiry=EMPTY`（留空）**；`semantic` 中文优先；`feedback` 用播出语种，长推理/趣测/塔罗必配、短快答与纯切视频留空 | confirmed |
| interaction | Workflow steps (W08) | `steps[]` (`1-8` steps) | `type`: `say`, `reply`, `performance`, `internal`, `external`, `template`; `audience_wait_seconds` (`0-300`, total `<=1200`); `template_mode` (`none`, `fixed`, `assisted`), `category`, `required`, `template_trigger` (`before_action`, `after_action`) | 有序动作；非零 `audience_wait_seconds` 在该步完成并播报后等待同一发起观众回复（提前回复或窗口内回复均推进下一步；`0` 直接继续/结束本轮）；**`reply` 提示词可写中文**（须写明口播语种） | `audience_wait_seconds: 0`, `template_mode: none`, `template_trigger: before_action`, `required: false` | 单轮直答 / 纯切视频 / 最终收尾步 **`Wait=0`**；趣测/塔罗等每个需等观众选答的发问步设 **`Wait=15–30`** | confirmed |
| validation | Grouped save & readback | `POST /config-save` | groups: `identity`, `runtime`, `audience` | `partial` 时成功组生效、失败组仅留前端页面；通过 `GET /bot-profiles/{aid}/scenario-profiles` 回读 | — | 全组成功并核对 `active_revision_id` | confirmed |

## 状态、冲突与缺陷拦截原则

1. **三态协同与防吞护栏**：按访谈确认的口播体量（精简 1–2 句短过渡、`No script` 接话窗或 3–6 句）与虚拟弹幕配比（`1:1`、`1:2`–`1:3` 等）编排；同一 `clip_` 固定位与指定点播触发位落在循环对角两侧；连放相邻 `simulated_comment` 波次时，相关规则须设 `Per viewer` 冷却并预留足额 `live` 消化窗口。
2. **已知后端缺陷拦截**：严禁输出或提交 `max_performances: 1` 搭配 `end_condition: "performance_limit"`（后端清理逻辑会清空 `1` 为 `null` 导致校验失败），统一使用 `video_ended`、`duration` 或 `script_exhausted`。
3. **动态 `knowledge_limit` 约定**：上传时由 `fastdh-console-upload` 按实际进入 OpenFM 的 MD 文档数 `N`（包含 `video_template_*.md`、`multimedia_*.md` 及声明的知识文档）自动计算 `clamp(N, 1, 50)`；生成侧在 `LiveScript_Nonempty_Line_Index.md` 中填写 `dynamic`。


`live_audience_only` is always compiled and saved as `true` for this workflow.
