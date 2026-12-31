# 炼蜜转写总结

**Lianmi Transcribe & Summarize** · 把链接 / 音视频 / 图片 / 文字，变成「内容骨架 / 核心观点 / 事实（逐条核实）」三段论报告。

抖音/短视频链接、音视频文件、图片、PDF 或文章链接进来 → 抽音 → ASR 转文字 → 三段论总结 → 事实联网核实 → 出报告，全流程替你干完。
报告里的每条事实都带核实标记：核实过的标【已核实】并附可点来源，核不动的老实标【未核实】——绝不静默假装有。

> English: [README.en.md](README.en.md) ｜ 给 AI agent 的复刻步骤：[AGENT.md](AGENT.md)

## 适合谁

本项目面向**有 AI / agent 框架**的用户（能执行 shell、能读写文件的那种，如 OpenClaw、Claude Code 等）。
没有 agent 框架的，请先学会挂一个 agent 再来——这不是缺陷，是门槛：**教你用 AI、挂 agent，本身就是本项目要做的事。**
挂好 agent 后，对你的 agent 说一句「帮我配好炼蜜」，它会按仓里的 `AGENT.md` 带着你走完：申请 key → 选转写路线 → 填配置 → 验证生效。

## 特性

- **三段论报告**：内容骨架 / 核心观点 / 事实（逐条核实），每条事实带核实标记与可点来源。
- **转写三路线自选**：免费云（Cloudflare）/ 付费云（DeepSeek）/ 本地部署（音频不出本机）。
- **key 全用户自备**：程序绝不内置任何 key；缺哪把就跳过对应段，并在报告里明说「缺 X，未生成/未核实」。
- **agent 引导配置**：用户的 agent 照 `AGENT.md` 带用户申请 key、选路线、填配置、验证生效。
- **OCR 与联网搜索内置**：图片/PDF 走 OCR 转文字；事实核实走搜索 API。

## 运行环境

- Python 3.10+
- ffmpeg（音视频抽音用）
- 任意 AI / agent 框架（用于引导配置；自己会配 key 的可不用）

## 转写三路线怎么选

| 路线 | 适合谁 | 成本 | 隐私 |
|------|--------|------|------|
| A 免费路线 | 不想花钱、愿意多注册一步（Cloudflare） | 0 元；免费额度每天约 3.5 小时音频，超额自动兜底 DeepSeek | 音频送云端转写 |
| B 怕麻烦路线 | 什么都不想多注册（只用 DeepSeek） | 按量付费：日常一天几毛到 1 块 | 音频送云端转写 |
| C 本地部署路线 | 不想声音出网（隐私/离线） | 0 元；硬件参考表见 `AGENT.md` | **音频不出本机** |

## 30 秒上手

```bash
# 1. clone（国内镜像 Gitee；海外用 GitHub：github.com/MarkMa84/lianmi-transcribe）
git clone https://gitee.com/markma84/lianmi-transcribe.git && cd lianmi-transcribe

# 2. 装依赖（只需 Python 3.10+；抽音需要本机 ffmpeg）
pip install pyyaml

# 3. 填 key（全部用户自备，程序绝不内置；跟着 agent 走 AGENT.md）
cp config.example.yaml config.yaml
# 编辑 config.yaml，填入 DeepSeek key 等

# 4. 跑
python3 lianmi.py "https://example.com/article" -o report.md
python3 lianmi.py "某个视频.mp4" -o report.md
python3 lianmi.py "这里直接贴一段文字" -o report.md
```

## 接口

```
python3 lianmi.py [-h] [-o OUTPUT] [-c CONFIG] input
```

- `input`：URL / 本地文件路径（音频、视频、图片、PDF）/ 纯文字——自动识别类型。
- `-o, --output`：报告输出路径。
- `-c, --config`：配置文件路径（默认 `./config.yaml`）。

## 配置

`config.yaml`（模板 `config.example.yaml`），key 全用户自备：

- `llm`：三段论总结用的 OpenAI 兼容接口（默认 DeepSeek `deepseek-chat`）。
- `deepseek.api_key`：一把 key 通搜索 / ASR / OCR。
- `asr.route`：A（免费 Cloudflare→DeepSeek 兜底）/ B（付费 DeepSeek）/ C（本地部署）。
- `cloudflare`：account_id + api_token（仅路线 A 用）。
- `search.api_key`：事实核实的搜索 API；缺这把，报告事实段标「未核实」。
- `ocr.engine`：deepseek（默认）/ rapidocr（可选，本机装了才用）。

## 目录

- `lianmi.py` —— 入口脚本
- `lianmi/` —— 管线模块（输入层/提取层/转写层/总结层/核实层/报告输出/配置自检）
- `AGENT.md` —— 给用户的 agent 读的安装引导（申请 key / 选路线 / 硬件参考表）
- `config.example.yaml` —— 配置模板

## 边界

- **key 绝不内置**：全部用户自备；缺哪把，对应段跳过并在报告里标明，绝不静默假装有。
- **事实核实只认真来源**：核不动的标【未核实】，不编造来源。
- **短视频链接解析依赖平台页面结构**：平台改版可能解析失败（音视频文件不受影响）。
- **转写准确率受模型限制**：方言、嘈杂、多人同说会影响结果；C 路线硬件门槛见 `AGENT.md` 表。
- 路线 A/B 的音频会送对应云端转写；声音不出本机请选路线 C。

---

作者：MarkMa84（中国） · https://github.com/MarkMa84 · https://gitee.com/markma84

许可：Apache-2.0（见 [LICENSE](LICENSE)）
