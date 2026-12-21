# FastDH 已确认平台能力与边界

本参考归纳线上 `https://www.vivalive.ai/fastdh-front/ops/fastdh` 控制台与 JSON Schema 的实测能力及约束边界，用于指导内容设计、编排校验与交接验收。

## 平台能力清单与制作约束

| 能力／约定 | 对制作与上传包的影响 |
|---|---|
| `Soul.md`、`Agents.md` 进入主播／Agent 上下文；`Scenario-specific instructions` 追加在其后 | 三者勿写冲突语言或行为规则；**播出语种锁定与专有名词白名单、趣测/塔罗完整玩法题库全部写进 `Agents.md`**，人设风格与 6 组对话示例写进 `Soul.md` |
| `LiveScript.md` 按非空行范围读取；配置说明行也占非空行 | 口播行范围必须排除 `[Configuration \| ...]`；`LiveScript.md` 正文不得写任何语音情感标记或列表/标题语法 |
| **语音情感 `speech_emotion_enabled` + `live_script_entries`** | 9 个有效标签：`natural`、`non`、`neutral`、`happy`、`sad`、`angry`、`fearful`、`disgust`、`surprised`；因 `non`/`neutral` 听感区分度低，生成首选其余 7 个明确标签，并分离存放在 `LiveScript_Nonempty_Line_Index.md` 情感表 |
| **十语支持 `live_script_language`** | 支持 `English, Chinese, French, Spanish, Russian, German, Korean, Japanese, Indonesian, Vietnamese`；实际播报语言由 `Agents.md` 强制约束，不在编排包输出后端尚未稳定的 `speech_language` 字段 |
| **观众记忆与连续对话身份隔离** | 观众记忆与多轮等待均以可信 `viewer_id` + `viewer_platform` 归属（昵称不代替 ID）；多步交互规则与稳定 `userId` 绑定 |
| **节目编排 Schema v2（3 类元素）** | 仅支持 `live`、`template_video`、`simulated_comment`，上限 **500 项**（`live_programme` JSON ≤ 1,000,000 UTF-8 字节）；UI 与索引循环范围为 1-based 闭区间，JSON 为 0-based 半开区间 `[loop_start, loop_end)`；离线视频期间评论按接收时间排队最长 180 秒 |
| **实时口播与三态协同** | 真实弹幕与 `simulated_comment` 均在 `live`（`script` 或 `none` + `duration` 接收窗）期间进入，于断句后（`timing: after_current_speech`）执行回复或切换离线视频，结束后按 `return_policy: resume` 与 `live_interrupt_resume_seconds` 自动续播；`live` 默认 **`Background loop = true`（勾选循环播放背景模板）**、`max_performances = null`、`End condition = video_ended`、`Switch mode = GRACEFUL` |
| **虚拟弹幕 `simulated_comment`** | `text`（1–500 单行无换行，推荐 **2–7 词公屏口语短句/短词拼接**）、`userId`（1–64，统一用 `_` 连接为 `<前缀>_<触发词>` 或 `<前缀>_LLM`，**全文严禁空格与 `&`，触发词中的空格统一替换为 `_`**）、`nickName` → JSON 字符串 `userInfo`；SENT 即完成并立即推进下一项（连发 `1:N` 波次须配 `Per viewer` 冷却与足额 `live` 消化窗） |
| **互动规则引擎与等待窗 `audience_wait_seconds`** | 当前统一配置 **`Comments`** 规则（暂不配礼物/按钮/卡片）；匹配流程为：先全表按序检查 `any_keywords`（规范化不区分大小写**子串**，多规则/多词均按列表顺序取先匹配项），均不中再按序检查 `conditions.semantic`。每步等待 `0–300` 秒、单规则最多 8 步、总等待 ≤ `1200` 秒；规则预览使用 Chat Playground |
| **`video_template_*.md` 与 `multimedia_*.md`** | 模板文件使用单行 `video_template_category: <cat>` + 单一 `## Introduction` 标题（避免重复标题污染 OpenFM 摘要）；表演描述用 `multimedia_*.md` + `media_key: media_...` |
| **已知后端缺陷拦截** | 严禁为非旧队列 `live` 元素同时配置 `max_performances = 1` 与 `end_condition = "performance_limit"`（后端清理逻辑会置空数值导致校验失败） |
| **外部快速建号接口** | `POST /viva-live-fastdh/api/fastdh/agents`（Basic Auth，`name` + `soul_text`）仅建极简空闲伴聊默认场景且非幂等；完整直播间不走此接口 |

## 仍需按项目实播或环境核验的事项

- **FaceMarket 资源与别名落地**：本技能只维护符合 FastDH 规范的别名、映射和描述；实际媒体由人工上传配置至 FaceMarket 并核实别名一致。
- **`performance` / `media.play` 播放资产**：需在 Capabilities 注册 `media.play` 绑定且 Brain 端能解析精确 `media_` 别名。
- **选评队列策略与触发后缀 `userId` 回归验证**：包内生成的 `live_audience` 默认配置以及含 `_<触发词>`/`_LLM` 的虚拟弹幕 `userId` 在多轮/冷却下的 Brain 运行透传，须在可控测试会话或实盘回归后确认。
- **精确整条关键词匹配需求**：`any_keywords` 为子串匹配（如 `quiz` 会命中 `myquiz`）；若业务强制要求仅整条匹配，必须通过 `live_audience` 拒收规则或语义条件配合并在实测中核验。

## 别名规范（与 FaceMarket 对齐）

本地视频保留原文件名，通过媒体映射表关联别名。别名必须满足 `^[a-z][a-z0-9_]{1,30}[a-z0-9]$`（3–32 位小写字母/数字/下划线，字母开头、字母或数字结尾）且项目内唯一：

- 离线视频：`clip_01`、`clip_02`
- LIPSYNC 底板：`lip_01`、`lip_02`

无需为同一段基础口型底板复制多个重复别名。


`live_audience_only` is always compiled and saved as `true` for this workflow.
