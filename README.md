# 炼蜜转写总结

**Lianmi Transcribe & Summarize** · 把链接、音视频、图片/PDF/Office 文档或一段文字，整理成带来源核实的三段论报告。

输入一条抖音链接、文章 URL、本地文件或一段文字：先抽取正文或转写成文字，再生成「内容骨架 / 核心观点 / 事实清单」，并对事实逐条做搜索核实；有结果的附来源链接。

> English: [README.en.md](README.en.md) ｜ agent 配置步骤：[AGENT.md](AGENT.md)

## 适合谁

- **要把长内容快速看完的人**：视频、播客、文章、PDF 进去，拿一份能扫读的报告。
- **在意事实来源的人**：每条事实单独列核实状态和来源链接。
- **愿意自己配 key 的人**：能申请 DeepSeek（路线 A 另需 Cloudflare）key、编辑 `config.yaml`、在命令行运行。

## 特性

- **多源输入**：抖音链接、文章 URL、本地音频/视频、图片、PDF/Word/PPT、纯文字。
- **三段论报告**：内容骨架 / 核心观点 / 事实清单；保留转写文字稿。
- **三条转写路线**：免费云（Cloudflare）/ 付费云（DeepSeek）/ 本地部署（whisper.cpp、Vosk、sherpa-onnx）。
- **逐条事实核实**：调用 DeepSeek 搜索接口，在事实后附来源链接。
- **key 全自备**：程序不内置任何 key；配置和路线见下。
- **Agent 引导安装**：`AGENT.md` 给 agent 读的配置步骤。

## 运行环境

- Python 3.10+；核心只用标准库，不需要 `pip install`。
- 处理视频、抽取音频、切分长音频时需要 `ffmpeg`。
- DeepSeek API key；路线 A 另需 Cloudflare 账号。

## 转写路线怎么选

| 路线 | 适合谁 | 成本 | 音频去向 |
|------|--------|------|----------|
| A 免费云（Cloudflare） | 不想按量付费，愿意注册 Cloudflare | 免费额度以 Cloudflare 当期规则为准；超额切 DeepSeek 兜底 | Cloudflare；兜底时 DeepSeek |
| B DeepSeek 云 | 不想多注册其他平台 | 按量计费，以 DeepSeek 当期价格为准 | DeepSeek |
| C 本地部署 | 希望音频尽量留在本机 | 本地算力，无 API 费 | 本地成功不出本机；失败回落云端 |

## 30 秒上手

```bash
# 1. 取代码（Gitee 国内；GitHub：https://github.com/MarkMa84/lianmi-transcribe）
git clone https://gitee.com/markma84/lianmi-transcribe.git && cd lianmi-transcribe

# 2. 复制配置
cp config.example.yaml config.yaml

# 3. 编辑 config.yaml：
#    deepseek.api_key 和 search.api_key 填同一把 DeepSeek key（也可 export DEEPSEEK_API_KEY）
#    llm.api_key 可留空，自动沿用 DeepSeek key
#    路线 A 再填 cloudflare.account_id / api_token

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

模板见 `config.example.yaml`。所有 key 由使用者自备。

| 配置项 | 作用 |
|--------|------|
| `llm` | 三段论总结用的 OpenAI 兼容接口；默认 DeepSeek `deepseek-chat` |
| `deepseek.api_key` | DeepSeek key；用于路线 B ASR、OCR，并可回退作 LLM key |
| `search.api_key` | 事实核实用的 DeepSeek 搜索 key；可填同一把 DeepSeek key |
| `asr.route` | `A` / `B` / `C` |
| `cloudflare` | `account_id` + `api_token`，仅路线 A 使用 |
| `ocr.engine` | `deepseek`（默认）或 `rapidocr`（需本机安装） |

## 目录

- `lianmi.py` —— 命令行入口
- `lianmi/` —— 抽取、转写、总结、核实、报告、输入识别、配置
- `AGENT.md` —— agent 配置引导
- `config.example.yaml` —— 配置模板
- `scripts/scan_release.py` —— 发布前扫描

## 边界

- 抖音链接解析依赖平台页面结构，改版或视频被过滤时可能失败；可先下载视频再用本地文件输入。
- 转写和 OCR 的准确率受音质、口音、清晰度影响。
- 路线 A/B 会把音频送往对应云服务；路线 C 本地成功时不出本机，失败可能回落云端。

---

作者：MarkMa84（中国） · https://github.com/MarkMa84 · https://gitee.com/markma84

许可：Apache-2.0（见 [LICENSE](LICENSE)）
