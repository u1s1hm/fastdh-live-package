# FastDH 直播内容与上传包

[技能入口](SKILL.md) · [版本号](VERSION)

面向 AI Agent 的 FastDH 直播内容规划与可编译包生成技能：从现有视频、口头方向或已有 Markdown 出发，引导明确内容主线、情绪节奏、三态融合互动、仅弹幕多步规则与趣测/塔罗玩法、安全不穿帮边界，产出以 **英语（`English`）** 为第一正式播出语言的上传包及**全面对齐 FastDH 官方中文界面**的双向同步中文审核译本，并与配套上传技能 `fastdh-console-upload` 端到端打通。

平台能力规格与字段定义见 [平台参考](references/platform.md) 与 [字段指南](references/field-guide.md)。

## 核心规范

- **三态协同与主动询问驱动配比（`live` + `template_video` + `simulated_comment`）**：访谈主动确认“口播与虚拟弹幕配比”与“预设口播长度（推荐弹幕主驱动 + 短句过渡或 `No script` 窗口以减少独白）”；全量可用离线视频固定出场并与弹幕对角错峰或走盲盒选模；`live` 编排项默认**勾选循环播放背景模板（`Background loop = true`）**、`max_performances = null`、`End condition = video_ended`、`Switch mode = GRACEFUL`。
- **虚拟弹幕真实短口语与全链路溯源**：`Simulated Comments` 默认采用 **2–7 词真实公屏口语短句/短词拼接**，含 `Trigger keyword` 与 `Expected rule` 两列；`userId` 统一用 `_` 拼接为 `<短ID>_<触发词>`（`userId` 严禁空格与 `&`，触发词中的空格统一替换为 `_`）或 `<短ID>_LLM`，总长 ≤ 64；并发连放时强制匹配 `Per viewer` 冷却与足额队列/消化窗。
- **弹幕专属规则与选评兼容**：仅配置 `Comments` 规则；常规冷却 `1` 秒（连发波次必选 `Per viewer`，稀有彩蛋可抬高），过期留空；`live_audience` 默认放行英文短口语及常见缩写防误杀。
- **端到端机器可编译表**：`LiveScript_Nonempty_Line_Index.md` 输出 `Scenario Settings`、13 列编排表、6 列 `Simulated Comments` 与 `Line Speech Emotions`；`Media_Resources_and_Pending_Checks.md` 输出资源别名映射（供后续人工配置到 FaceMarket）、选评策略与 17/13 列互动两表。

## 单独使用行号与哈希工具

```bash
python scripts/script_index.py "/absolute/path/LiveScript.md"
python scripts/script_index.py "/absolute/path/中文译本/LiveScript.md"
python scripts/script_index.py --prologue "/absolute/path/Prologue.md"
```

输出包含 `spoken_lines_detail` 与精确对齐控制台的 `source_hash`。

## 本地测试

```bash
python -m unittest discover -s tests -v
```


`live_audience_only` is always compiled and saved as `true` for this workflow.
