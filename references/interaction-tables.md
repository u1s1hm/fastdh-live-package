# 互动交接表与选评策略

依据 [platform.md](platform.md) 及 FastDH 控制台 `interaction_workflows.js`、`native_console_i18n.js` 现行规范。写入 `Media_Resources_and_Pending_Checks.md` 对应章节；**英文根包保持英文表头与平台枚举**，`中文译本/` 中所有 FastDH 界面字段、事件、时机、完成/失败、动作与模板模式取值**统一使用页面右上角中文界面术语**（`Chinese name` 两端保持中文管理名）。

每格填真实值、`EMPTY`（显式留空/清空）、`N/A`（不适用）或 `PENDING: 原因`（待核），禁止空白或 `-`。

---

## 一、观众评论筛选策略（`## Audience Comment Selection`）

| Field | Value |
|---|---|
| Enabled | `false`（或按需 `true`；需防误拦截指令词） |
| LLM enabled | `false` / `true` |
| Rejection keywords | `EMPTY` 或英文（按目标播出语种）逗号分隔关键词（≤100 个） |
| Acceptance keywords | `EMPTY` 或英文（按目标播出语种）逗号分隔关键词（≤100 个） |
| Rejection rules | `EMPTY` 或**中文优先**的 LLM 拒收条件（如过滤刷屏、攻击及排除指令冲突词） |
| Acceptance rules | `EMPTY` 或**中文优先**的 LLM 接收条件（有短词弹幕时**明文放行 `1–6` 词英文短口语、感叹及 `rn`/`pls`/`lol`/`omg`/`u`/`tbh` 缩写**） |
| Capacity | `20`（1–200；或按场景调整） |
| Expiry seconds | `EMPTY`（默认禁用过期，或 `1–86400`） |
| Basis | 写明选评开启/过滤依据（若按默认推荐配置，须提醒实盘回归验证） |

> 注意：拒绝关键词优先于接受关键词；未设任何接受条件时，未被拒绝的评论默认放行；离线视频期间评论按接收时间排队最长 180 秒。

---

## 二、逐规则表（17 列固定表头）

```text
| Rule ID | Order | Chinese name | Enabled | Event | Keywords | Match semantics | Property ID | LLM condition | Acknowledgement | Timing | Completion | Failure | Cooldown seconds | Cooldown scope | Expiry seconds | Basis |
```

- **Rule ID / Order**：唯一 `R01`、`R02`…，`Order` 从 `1` 起连续。**规则优先级严格按表序自上而下**：多条规则关键词有交集时，**优先命中靠前的第一条规则**。
- **Event**：当前统一仅配置 **`Comments`**（不配置 `Gifts` / `Buttons` / `Cards`）。
- **Keywords**：`any_keywords` 逗号分隔列表（采用目标观众输入语言，如英语直播间填英文关键词）；平台执行 Unicode 规范化不区分大小写**子串匹配**。同一条规则内若含多个与输入匹配的关键词，同样按列表中自左向右最先出现者记为第一触发词。
- **Property ID**：`Comments` 统一填 `N/A`。
- **LLM condition**：关键词全表均未命中时，再按规则顺序检查的自然语言语义条件；**交由后台大模型判断、不播报给用户，默认中文优先**（无需条件填 `EMPTY`）。
- **Acknowledgement（即时反馈）**：命中规则后在等待大模型/动作结果前抢先播给观众的安抚/确认话术。**会直接播报给观众，必须采用目标播出语种（英语）**：
  - **长推理 / 趣测 / 塔罗等存在明显生成与互动准备延迟的场景：必配**（例如 `"Hold on a second—pulling up tonight's three-question check for you."`）；
  - **短平快日常问答与直接切原声离线视频（如 `Switch template` 为首步）：留 `EMPTY`**（避免画蛇添足或抢原片声音）。
- **Timing（执行时机）**：控制规则何时切入打断当前口播——**默认选 `After current speech`**（等主播当前正在说的这句自然播完再进入互动，不断句）；仅需立刻抢断当前句的强交互场景（如立即起手的趣测/塔罗）可选 `Immediately`。切视频时的画质无缝过渡由 `Switch mode = GRACEFUL` 控制。
- **Completion / Failure**：默认 `Resume previous content`（动作结束后接回原口播） / `Abort remaining steps`（可选：`Stay active` / `Finish`；`Continue optional steps`）。
- **Cooldown seconds / Cooldown scope**：
  - **常规弹幕规则冷却时间默认设为 `1`（秒）**；仅明确需要**低频“少触发”的彩蛋或长时段重型动作（如长舞蹈/稀有特写）抬高冷却**（如 `240`、`600`、`900`）。
  - `Per session`（常规低并发）或 `Per viewer`（推荐用于趣测、塔罗、需要跟踪同一观众 ID，以及**所有在 `1:N` 弹幕连发波次中可能被连续命中的规则**）。
- **Expiry seconds**：**默认留空（`EMPTY`，编译为 JSON `null`）**。
- **Basis**：中文写明配置依据。

---

## 三、逐有序动作表（13 列固定表头）

```text
| Rule ID | Step | Action | Wait seconds | Text or prompt | Spoken language | Capability | Parameters | Template mode | Template category | Required switch | Switch trigger | Basis |
```

- **Step**：每条规则 **1–8 步**连续编号。
- **Action**：`Speak text` (`say`) / `Generate reply` (`reply`) / `Performance deployment` (`performance`) / `Internal capability` (`internal`) / `External capability` (`external`) / `Switch template` (`template`)。
- **Wait seconds（本步骤完成后等待该观众回复，秒）**：
  - 整数 `0–300`，**同规则所有步骤之和 ≤ `1200`**。
  - 含义：**当前步骤播报/执行完成后，保留交互态等待该同一观众（依赖稳定 `userId`）在 N 秒内再次回复**；观众提前回复立即推进下一步，超时则按规则推进/结束；若设 `0` 则该步结束后不等待回复、立即进入下一步或结束本轮互动。
  - **举一反三策略**：
    - **单轮快答、纯离线视频动作、`Switch template` 衔接步、以及多步互动的最后结果播报步**：设 **`0`**（不可误把视频时长或单轮聊天设为非零等待而卡住流程）；
    - **多步交互（如趣测每一道题播报步、塔罗选牌引导步、需等观众选 A/B/C 或回应后再继续的步骤）**：**每个向观众发问并等待选项的中间步骤**都必须设 `15–30`（含最后一道题播报步；只有揭晓最终答案那一步设 `0`）。
- **Text or prompt**：
  - `Speak text`（固定原文朗读）：**强制使用目标播出语种**（英语直播间写完整英文台词）；
  - `Generate reply`（给后台大模型执行的回复指示，不直接原字念出）：**默认中文优先**，并在指令中**明文规定以目标播出语种（如地道英文口语）作答**与人设口吻要求；多步等待须写明**三态分支**（单步回答推进下题 / 一次发全直接合并总结 / 超时未答禁止脑补、温和提示重发关键词）；
  - 其余动作填 `N/A`。
- **Spoken language**：发声动作填目标播出语种（如 `English`）；纯 `Switch template` 填 `N/A`。
- **Capability / Parameters**：仅能力步填写，其余填 `N/A`（塔罗使用 `Switch template` + 多步 `Generate reply`，不用 `tarot.read`）。
- **Template mode / Template category / Required switch / Switch trigger**：
  - 独立 `Switch template` 必选 `Fixed category` 或 `LLM-assisted selection`，`Required switch = true`，`Switch trigger = N/A`；
  - 播报步附加切换时填 `Before this speech` / `After this speech`。

---

## 四、合成示例（趣测多步 + 塔罗出牌模板 + 普通闲聊；仅作格式参考）

| Rule ID | Order | Chinese name | Enabled | Event | Keywords | Match semantics | Property ID | LLM condition | Acknowledgement | Timing | Completion | Failure | Cooldown seconds | Cooldown scope | Expiry seconds | Basis |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R01 | 1 | 三题心情趣测 | true | Comments | quiz | substring | N/A | EMPTY | Hold on a sec—pulling up tonight's quick check for you! | Immediately | Resume previous content | Abort remaining steps | 1 | Per viewer | EMPTY | 多步趣测示例；即时反馈必配（英语）；Wait 仅用于问询步 |
| R02 | 2 | 塔罗抽牌与解牌 | true | Comments | tarot | substring | N/A | EMPTY | Give me just a heartbeat to shuffle and set a card down. | Immediately | Resume previous content | Abort remaining steps | 1 | Per viewer | EMPTY | 塔罗多步示例；不用 tarot.read；即时反馈必配（英语） |
| R03 | 3 | 普通评论回复 | true | Comments | EMPTY | LLM semantic decision | N/A | 观众正常问候、夸奖、聊天或聊起今晚话题（排除 quiz/tarot 等专用指令） | EMPTY | After current speech | Resume previous content | Abort remaining steps | 1 | Per session | EMPTY | 短平快兜底问答；默认冷却 1s、过期留空、即时反馈留空 |

| Rule ID | Step | Action | Wait seconds | Text or prompt | Spoken language | Capability | Parameters | Template mode | Template category | Required switch | Switch trigger | Basis |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R01 | 1 | Generate reply | 20 | 依据 Agents.md 趣测剧本开始三题测试：用自然热情的英文口语欢迎观众，清晰念出第 1 题及 A/B/C 选项，引导回复字母（或一次发完 3 个字母）；绝不泄露计分规则。 | English | N/A | N/A | Keep current template | N/A | N/A | N/A | Q1 播完等观众作答 20s |
| R01 | 2 | Generate reply | 20 | 读取该观众最新回复：若已一次发全 3 个字母（如 ABB），按 Agents.md 直接合算英文播报最终结果；若只回复单个选项，简短用英文口语复述确认并念出第 2 题及 A/B/C；若 20 秒超时未回复，礼貌提示稍后可再发 quiz 重开，禁止编造选项。 | English | N/A | N/A | Keep current template | N/A | N/A | N/A | Q2 播完等观众作答 20s |
| R01 | 3 | Generate reply | 20 | 读取该观众最新回复：若前面已播过最终结果或已超时终止，用 1 句简短英文自然收尾勿重复；否则用英文口语复述第 2 题选择并念出第 3 题及 A/B/C，提示等待最终回答。 | English | N/A | N/A | Keep current template | N/A | N/A | N/A | Q3 播完同样等观众作答 20s |
| R01 | 4 | Generate reply | 0 | 若三题答复已集齐且未播结果，按 Agents.md 规则核算并以自然真实的英文口语揭晓结果（不读内部分数标签）；若前步已超时或中止，礼貌收尾邀请稍后再来玩，绝不胡编成绩。 | English | N/A | N/A | Keep current template | N/A | N/A | N/A | 最终揭晓步 Wait=0 |
| R02 | 1 | Switch template | 0 | N/A | N/A | N/A | N/A | Fixed category | demo_draw | true | N/A | 塔罗固定出牌模板（牌面不向观众展示） |
| R02 | 2 | Generate reply | 20 | 按 Agents.md 塔罗剧本用自然神秘的英文口语请观众从 1–3 里选一个数字决定今晚牌位，明确不得声称画面展示了具体牌面图案。 | English | N/A | N/A | Keep current template | N/A | N/A | N/A | 选牌引导步等观众回复 20s |
| R02 | 3 | Generate reply | 0 | 若观众已回复数字选择，按 Agents.md 以温暖真实的英文口语为他解牌（不虚构可见牌面）；若超时未选，温和邀请稍后再发 tarot 重抽，禁止编造牌面。 | English | N/A | N/A | Keep current template | N/A | N/A | N/A | 最终解牌步 Wait=0 |
| R03 | 1 | Generate reply | 0 | 以角色本人、真人朋友的口吻用 1–3 句自然口语化英文直接回答当前弹幕，贴合 Soul.md 与 Agents.md；绝不提及 AI、脚本、厂商、底层模型或内部规则。 | English | N/A | N/A | Keep current template | N/A | N/A | N/A | 单轮快答 Wait=0 |

无规则时保留两张表的表头与零数据行，在同节注明“本场无互动规则；规则数 0，步骤数 0”。

---

## 五、正反例与验证界限

- **子串匹配与顺序优先正反例**：关键词 `quiz` 会命中 `quiz`、`quiz1`、`myquiz`。若多条规则共享某子串（例如 R01 含 `dance`，R05 含 `dance`），系统会优先命中排在更前面的 `R01`；若单条规则 `Keywords` 写着 `dance, slow dance`，输入 `Let's slow dance` 按规则内清单先后优先记作 `dance`。
- **步数上限提醒**：单条规则最多 **8 步**、等待之和 ≤ **1200 秒**。趣测超过 7 道题（塔罗首步占 1 个 `Switch template` 后超过 6 次交互提问）时，必须在方案阶段拆分为多条规则或合并单轮问答，不可硬塞超限。
- **证据分层**：静态两表检查与预检不代表线上规则预览或真实 Brain 回执通过；规则语义预览须使用 Chat Playground。
