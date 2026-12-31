# 炼蜜转写总结

**Lianmi Transcribe & Summarize** · 把链接、音视频、图片/PDF/Office 文档或一段文字，整理成带来源核实的三段论报告。

输入一条抖音链接、文章 URL、本地音视频、图片/文档，或直接粘贴一段文字：先抽取正文或转写成文字，再生成「内容骨架 / 核心观点 / 事实清单」，并对事实逐条做搜索核实。有搜索结果的标【已核实】并附来源链接；核不动的标【未核实】。

> English: [README.en.md](README.en.md) ｜ agent 配置步骤：[AGENT.md](AGENT.md)

## 适合谁

- **要把长内容快速看完的人**：视频、播客、文章、PDF 进去，拿一份能扫读的三段论报告。
- **在意事实来源的人**：每条事实单独列核实状态；报告不把“没查到”伪装成“已确认”。
- **愿意自己配 key 的人**：能申请 DeepSeek（路线 A 另需 Cloudflare）key、编辑 `config.yaml`、在命令行运行；也可以让 agent 照 `AGENT.md` 带你配。
- 不适合想零配置开箱即用、或要求人工级事实审校的场景。

## 特性

- **多源输入**：抖音链接、文章 URL、本地音频/视频、图片、PDF/Word/PPT、纯文字。
- **三段论报告**：内容骨架 / 核心观点 / 事实清单；报告同时保留转写文字稿和缺 key、回退提示。
- **三条转写路线**：免费云（Cloudflare）/ 付费云（DeepSeek）/ 本地部署（whisper.cpp、Vosk、sherpa-onnx）。
- **逐条事实核实**：调用 DeepSeek 搜索接口，把命中来源列在事实后面；无结果或无搜索 key 时明确标【未核实】。
- **缺 key 会说明**：不内置任何 key；能降级的环节降级并在报告里写明，不生成假内容。
- **Agent 安装引导**：`AGENT.md` 给出申请 key、选路线、配环境、验证的步骤。

## 运行环境

- Python 3.10+；核心代码只用标准库，不需要 `pip install`。
- `ffmpeg`：处理视频、抽取音频、切分超长音频时需要。
- DeepSeek API key：用于总结（LLM）、OCR、路线 B 转写和搜索核实。
- 可选：Cloudflare 账号（路线 A）；RapidOCR（本机 OCR）；本地 ASR 工具和模型（路线 C）。

## 转写路线怎么选

| 路线 | 适合谁 | 成本 | 音频去向 |
|------|--------|------|----------|
| A 免费云（Cloudflare） | 不想按量付费，愿意注册 Cloudflare | 免费额度以 Cloudflare 当期规则为准；超额或调用失败时自动切 DeepSeek 兜底 | 送 Cloudflare；兜底时送 DeepSeek |
| B DeepSeek 云 | 不想多注册其他平台 | 按量计费，以 DeepSeek 当期价格为准 | 送 DeepSeek |
| C 本地部署 | 希望音频尽量留在本机 | 本地算力；本地成功时无 API 费，回落到 A/B 时按对应路线计费 | 本地转写成功时不出本机；本地失败会按当前实现回落到 A/B（若配置了对应 key） |

## 30 秒上手

```bash
# 1. 取代码（Gitee 国内；GitHub 地址：https://github.com/MarkMa84/lianmi-transcribe）
git clone https://gitee.com/markma84/lianmi-transcribe.git && cd lianmi-transcribe

# 2. 复制配置
cp config.example.yaml config.yaml

# 3. 编辑 config.yaml：
#    - deepseek.api_key：填你的 DeepSeek key
#    - search.api_key：填同一把 DeepSeek key（当前版本搜索 key 单独读取；也可 export DEEPSEEK_API_KEY）
#    - llm.api_key：可留空，自动沿用上面的 DeepSeek key
#    - 选路线 A 时再填 cloudflare.account_id / api_token

# 4. 运行
python3 lianmi.py "https://example.com/article" -o report.md
python3 lianmi.py "local_video.mp4" -o report.md
python3 lianmi.py "这里直接贴一段文字" -o report.md
```

## 接口

```text
python3 lianmi.py [-h] [-o OUTPUT] [-c CONFIG] input
```

- `input`：URL、本地文件路径（音频 / 视频 / 图片 / PDF / Office 文档）或纯文字，自动识别类型。
- `-o, --output`：报告输出路径，默认 `report.md`。
- `-c, --config`：配置文件路径，默认 `./config.yaml`。

## 配置

模板见 `config.example.yaml`。所有 key 都由使用者自备，仓库不含 key。

- `llm`：三段论总结用的 OpenAI 兼容接口；默认 DeepSeek `deepseek-chat`。`llm.api_key` 留空时沿用 `deepseek.api_key`（或环境变量）。
- `deepseek.api_key`：DeepSeek key；用于路线 B ASR、OCR，并可作为 LLM 的回退 key。
- `search.api_key`：事实核实用的 DeepSeek 搜索 key；当前版本单独读取，缺它报告里的事实全部标【未核实】。可用环境变量 `DEEPSEEK_API_KEY` 同时提供 DeepSeek 与搜索 key。
- `asr.route`：`A`（Cloudflare → DeepSeek 兜底）/ `B`（DeepSeek）/ `C`（本地）。
- `cloudflare`：`account_id` + `api_token`，仅路线 A 使用。
- `ocr.engine`：`deepseek`（默认）或 `rapidocr`（需本机安装可选依赖）。

## 目录

- `lianmi.py` —— 命令行入口。
- `lianmi/input_layer.py` —— 输入类型识别（URL / 文件 / 纯文字）。
- `lianmi/extract_layer.py` —— 网页正文抓取、音视频抽音、OCR。
- `lianmi/transcribe_layer.py` —— 三条 ASR 路线与本地/云端兜底。
- `lianmi/summary_layer.py` —— 内容骨架、核心观点、事实清单。
- `lianmi/verify_layer.py` —— 逐条事实搜索核实。
- `lianmi/report_layer.py` —— Markdown 报告输出。
- `lianmi/douyin.py` —— 抖音分享页解析与视频下载。
- `lianmi/config.py` —— 配置读取与启动自检。
- `AGENT.md` —— 给用户 agent 的配置引导。
- `scripts/scan_release.py` —— 发布前扫描脚本。
- `config.example.yaml` —— 配置模板。

## 边界

- **“已核实”不等于人工背书**：只表示搜索接口返回了结果并附上来源；报告末尾也标注“内容未经人工复核”。没有搜索 key、搜索失败或无结果一律标【未核实】。
- **缺 key 的降级范围不同**：缺 LLM key 时不生成三段论；缺搜索 key 时事实段逐条标未核实；若输入所需的转写或 OCR 路线完全不可用，程序会直接报错退出，不会生成假报告。
- **短视频解析只覆盖抖音分享页**：依赖 `_ROUTER_DATA` 页面结构，平台改版或视频被过滤时会失败；可先自行下载视频再用本地文件输入。其他短视频平台不保证支持。
- **网页正文靠 HTML 剥标签**：需登录、依赖 JavaScript 渲染或反爬的页面可能拿不到正文，也可能混入少量导航/页脚文字。
- **本地路线 C 的隐私边界**：只有本地 ASR 成功时才保证音频不出本机；本地失败时当前代码会尝试切回 A/B（若配有 key）。要严格离线，请关闭云端 key 或自行调整回退行为。
- **转写与 OCR 有模型上限**：方言、噪声、多人同时说话、低清晰度图片都会影响结果；选路线 C 前先准备可用的本地模型和运行环境。
- 路线 A/B 会把音频送往对应云服务；供应商的额度、价格和接口行为以各自当期规则为准。

---

作者：MarkMa84（中国） · https://github.com/MarkMa84 · https://gitee.com/markma84

许可：Apache-2.0（见 [LICENSE](LICENSE)）
