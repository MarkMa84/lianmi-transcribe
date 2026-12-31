# 炼蜜转写总结
# Lianmi Transcribe & Summarize

把抖音/短视频链接、音视频文件、图片、PDF 或文章链接，变成「内容骨架 / 核心观点 / 事实（逐条核实）」三段论报告。全流程替你干：URL/文件进来 → 抽音 → ASR 转文字 → 三段论总结 → 事实联网核实 → 出报告。

## 前置：你需要先有 AI / agent 基础设施

本项目面向**有 AI / agent 框架**的用户（能执行 shell、能读写文件的那种，如 OpenClaw、Claude Code 等）。没有 agent 框架的，请先学会挂一个 agent 再来——这不是缺陷，是门槛：**教你用 AI、挂 agent，本身就是本项目要做的事。**

挂好 agent 后，对你的 agent 说一句「帮我配好炼蜜」，它会按仓里的 `docs/AGENT_SETUP.md` 带着你走完：申请 key → 选转写路线 → 填配置 → 验证生效。

## 四步跑通

```bash
# 1. clone
git clone https://github.com/MarkMa84/lianmi-transcribe.git && cd lianmi-transcribe

# 2. 装依赖（只需 Python 3.10+；抽音需要本机 ffmpeg）
pip install pyyaml 2>/dev/null || true

# 3. 填 key（全部用户自备，程序绝不内置；跟着 agent 走 docs/AGENT_SETUP.md）
cp config.example.yaml config.yaml
# 编辑 config.yaml，填入 DeepSeek key 等

# 4. 跑
python3 lianmi.py "https://example.com/article" -o report.md
python3 lianmi.py "某个视频.mp4" -o report.md
python3 lianmi.py "这里直接贴一段文字" -o report.md
```

报告里逐段标明：缺哪把 key 就标「缺 X，未生成/未核实」，绝不静默假装有。

## 转写三路线（ASR）

- **A 免费路线**：Cloudflare Workers AI（每天 1 万 Neurons ≈ 约 3.5 小时），超额自动兜底 DeepSeek。
- **B 怕麻烦路线**：DeepSeek ASR 直转，按量付费（日常一天几毛到 1 块）。
- **C 本地部署路线**：whisper.cpp / Vosk / sherpa-onnx，音频不出本机。硬件参考表见 `docs/AGENT_SETUP.md`。

## 目录

- `lianmi.py` —— 入口脚本
- `lianmi/` —— 管线模块（输入层/提取层/转写层/总结层/核实层/报告输出/配置自检）
- `docs/AGENT_SETUP.md` —— 给用户的 agent 读的安装引导
- `config.example.yaml` —— 配置模板

## License

Apache-2.0