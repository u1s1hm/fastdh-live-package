# 交付前检查

制作完成要求内容质量、安全防泄密、端到端结构与跨文件一致性全部通过。检查在工作区执行，结果在回复中简述，不新增额外交付报告文件。

## 一、内容真实感、密度与保密红线自检（最高优先级）

逐项核对 `Soul.md`、`Agents.md`、`LiveScript.md`、`Prologue.md`（若有）及互动提示词：

- **去 AI 味检查**：无“首先/其次/总而言之/值得注意的是/作为你的好朋友/作为虚拟主播/欢迎来到直播间如有问题随时问我/希望这能帮到你”等机械腔；口语长短自然，无连续单元套同一句欢迎或励志收尾。
- **输出密度检查**：
  - `Soul.md` 4 块齐全，`## Dialogue Examples` **满 6 组**情境差异化“评论 → 回复”（含 AI 探询化解与安全拒答）。
  - `Agents.md` 5 块齐全；若有趣测/塔罗，对应 `## Interactive Quiz Playbook` / `## Interactive Tarot Playbook` 包含完整题目、选项、计分/解牌规则与三态防胡编指令（单步追问 / 一次发全 / 超时禁止脑补）。
  - `LiveScript.md` 单段口播句数符合访谈确认的驱动配比方案（口播主线 `3–6` 句；弹幕主驱动精简 `1–2` 句短过渡，或配合 `No script` 窗口且无长时间冷场）。
- **保密与不穿帮红线检查**：全稿**零出现**生产厂商、开发公司/团队、底层大模型名称（OpenAI/Gemini/Claude/DeepSeek 等）、配置文件名（`Soul.md`/`Agents.md`/`LiveScript.md`）、内部单元/别名（`U01`/`lip_01`）、提示词或计分/冷却公式外泄风险；AI/公司盘问示例均留在角色内部按“角色本人、真实朋友”自然化解，绝不承认是 AI 助手或数字人。
- **纯净正文检查**：`LiveScript.md` 中绝无 `[happy]` 等情感标记、标题 `#` 或列表符号。
- **主线连贯性与自然承接检查**：`LiveScript.md` 全篇围绕同一核心话题逐步推进；每个固定 `template_video` 前后有轻量动作或心情承接；每条 `simulated_comment` 前段用开放式引导而不剧透弹幕内容，且下一段口播首句可独立自然断句。
- **中英文职责与语言约束检查**：
  - `Agents.md` 已明文锁死本场唯一播出语言与专有名词白名单；
  - `LiveScript.md`、`Speak text`、`Acknowledgement`、`Keywords`、`Rejection/Acceptance keywords`、虚拟弹幕 `Text`/`Trigger keyword` 均使用目标播出语种（英文）；
  - `LLM condition`、`Rejection/Acceptance rules`、`Chinese name`、`Generate reply` 提示词、`Expected rule`、`Basis` 采用中文优先（且 `Generate reply` 指令明确规定用英文口播输出）。

## 二、结构、默认值与端到端可编译性自检

1. **文件合同与译本**：正式英文与 `中文译本/` 一一对应（`Soul.md`、`Agents.md`、`LiveScript.md`、`video_template_1..N.md`、`LiveScript_Nonempty_Line_Index.md`、`Media_Resources_and_Pending_Checks.md`，及按需的 `Prologue.md`/`LiveMat.md`/`multimedia_1..M.md`）。无多余报告/JSON/数据库。
2. **模板文件洁净**：每份 `video_template_*.md` 与 `multimedia_*.md` 仅含**单一 `## Introduction` 标题**、LF 换行、准确 `video_template_category:` 或 `media_key:` 行。
3. **`LiveScript_Nonempty_Line_Index.md` 四段齐全**：
   - `## Scenario Settings` 包含完整核心运行与检索字段（`Speech emotion enabled = true`、`When content ends = graceful`、`Generated script language = English`、`Memory retrieval = hybrid`、`Knowledge retrieval = hybrid` / `Knowledge limit = dynamic` 等），`中文译本/` 下字段名与取值对齐 FastDH 页面右上角官方中文界面术语。
   - `## Programme Orchestration` 使用 13 列表头，类型仅限 `live` / `template_video` / `simulated_comment`；`live` 项默认 `video_ended`（无稿接话窗可用 `duration`）+ `GRACEFUL` + **`Background loop = true`** + **`max_performances = null`**；元素总数 ≤ 500，循环范围为有效 1-based 闭区间且不含 `Prologue`。确认全部离线素材在 `template_video` 固定出场与指定触发之间保持**对角错峰间距**、口播与虚拟弹幕配比符合访谈约定，且存在相邻连发 `simulated_comment` 波次时对应规则均设 `Per viewer`、队列容量与后续 `live` 消化窗充足。
   - `## Simulated Comments` 使用 **6 列表头**（`Unit | userId | nickName | Text | Trigger keyword | Expected rule`）：`Text` 均为 **2–7 词真实公屏口语简单句/短词拼接**（单行无换行且全表唯一）；`Trigger keyword` 准确对应按规则序与关键词序首命中的子串（无关键词命中时写 `LLM`）；`userId` 严格统一用 `_` 拼接为 `<前缀>_<触发词>`（**严禁包含空格与 `&`，原触发词空格统一替换为 `_`**）或 `<前缀>_LLM` 且总长 `1–64` 字符。
   - `## Line Speech Emotions` 逐行覆盖 `LiveScript.md` 全部非空口播行（排除 `[Configuration | ...]` 备注行），行号与原文匹配，情感值为合法 9 标签之一（优先前 7 个）。
4. **`Media_Resources_and_Pending_Checks.md` 四段齐全**：
   - 资源映射表别名全部满足 `^[a-z][a-z0-9_]{1,30}[a-z0-9]$` 且项目唯一。
   - `## Audience Comment Selection` 记录筛选策略（含语义规则中文与防指令撞车说明）。
   - 互动两表严格使用 **17 列规则表 + 13 列步骤表**：
     - 规则数 ≤ 50，**全部 `Event == Comments`**（无礼物/按钮/卡片）；
     - 常规规则 `Cooldown seconds = 1`（少触发彩蛋/重型视频按需抬高）、`Expiry seconds = EMPTY`；
     - `Timing` 默认 `After current speech`、`Completion` 默认 `Resume previous content`；
     - `Acknowledgement` 在长推理/趣测/塔罗等必配（英文）、短平快问答与直切原声离线片留 `EMPTY`；
     - 每规则 1–8 步连续，`Wait seconds` 仅在需等观众回复的问询步骤设为 `15–30`（单步 `0–300`、总和 ≤ `1200`），单轮回答/纯切视频/最终收尾步必为 `0`；塔罗按 Step 1 `Switch template`（固定出牌模板、牌面不展示）+ 多步 `reply` 配置。

## 三、跨文件主线顺序与行号工具验收

分别对英文正式稿和中文译本运行：

```bash
python scripts/script_index.py "/absolute/path/LiveScript.md"
python scripts/script_index.py "/absolute/path/中文译本/LiveScript.md"
```

若使用 `Prologue.md`，再运行：

```bash
python scripts/script_index.py --prologue "/absolute/path/Prologue.md"
python scripts/script_index.py --prologue "/absolute/path/中文译本/Prologue.md"
```

交叉核对工具输出 JSON 中的 `sections` 与 `spoken_lines_detail`：
- 主线单元在编排表中的非空行范围递增且不重叠，告别保持在固定主线末段，条件单元单列在主线之后且在索引标明触发/返回。
- 逐行情感表与 `spoken_lines_detail` 在中英文两侧各自 100% 对齐（允许两边行数不同，但 `Unit` 归属与情绪转折语义同步）。

## 四、配置证据分层与测试范围说明

| 证据层 | 可支持结论 | 不可冒充的结论 |
|---|---|---|
| 手册 + 控制台规格核对 | 字段枚举、上限（500 元素/8 步/1200s）、情感/索引/触发匹配逻辑 | 当前直播间已上传或实播成功 |
| 本技能校验（`script_index.py` / `unittest`） | 静态文档完整、行号准确、格式可编译 | 模型回复语义、Playground 触发或 Brain 播放 |
| 上传回读 / Playground / Brain 实播 | 实际 ID、分组保存回读、`active_revision_id`、对话测试与播放事件 | 超出测试范围的能力 |

- 提示团队：**规则语义预览请使用 Chat Playground；含 `_<触发词>`/`_LLM` 后缀的虚拟弹幕 `userId` 与选评队列默认策略须在更新后安排实盘或模拟回归测试确认。**
- 在本仓库运行 `python -m unittest discover -s tests -v` 检查技能自身测试基线，测试产物不放进用户直播包目录。
