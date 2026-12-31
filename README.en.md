# 炼蜜转写总结

**Lianmi Transcribe & Summarize** · Turn links, audio/video, images, PDFs/Office files, or text into a three-part report with source-checked facts.

Give it a Douyin link, an article URL, a local file, or a passage of text. It extracts the text (or transcribes the audio), then builds a **content skeleton / core viewpoints / fact list** report and checks each fact through search, with source links where results are found.

> Chinese: [README.md](README.md) ｜ Agent setup steps: [AGENT.md](AGENT.md)

## Who it's for

- **People who need to get through long content quickly**: video, podcasts, articles, and PDFs in, a scannable report out.
- **People who care about sources**: every fact has its own verification status and source links.
- **People who can bring their own keys**: you can sign up for DeepSeek (plus Cloudflare for route A), edit `config.yaml`, and run a command.

## Features

- **Many input types**: Douyin links, article URLs, local audio/video, images, PDF/Word/PPT, and plain text.
- **Three-part report**: content skeleton / core viewpoints / fact list; the transcript is kept too.
- **Three transcription routes**: free cloud (Cloudflare) / paid cloud (DeepSeek) / local (whisper.cpp, Vosk, sherpa-onnx).
- **Fact-by-fact checking**: calls DeepSeek's search API and attaches source links.
- **Bring your own keys**: no keys are embedded; see the config and routes below.
- **Agent-guided setup**: `AGENT.md` provides setup steps for your agent.

## Requirements

- Python 3.10+; the core uses only the standard library, so no `pip install` is needed.
- `ffmpeg` for video input, audio extraction, and splitting long audio.
- A DeepSeek API key; route A also needs a Cloudflare account.

## Choosing an ASR route

| Route | Who it's for | Cost | Where audio goes |
|-------|--------------|------|------------------|
| A Free cloud (Cloudflare) | You prefer not to pay per use and can sign up for Cloudflare | Free quota per Cloudflare's current terms; overflow falls back to DeepSeek | Cloudflare; DeepSeek on fallback |
| B DeepSeek cloud | You don't want to sign up elsewhere | Pay per use at DeepSeek's current pricing | DeepSeek |
| C Local deployment | You want audio to stay on your machine as much as possible | Local compute, no API fee | Stays local when it succeeds; falls back to the cloud on failure |

## Quick start

```bash
# 1. Get the code (Gitee for mainland China; GitHub: https://github.com/MarkMa84/lianmi-transcribe)
git clone https://gitee.com/markma84/lianmi-transcribe.git && cd lianmi-transcribe

# 2. Copy the config template
cp config.example.yaml config.yaml

# 3. Edit config.yaml:
#    Put the same DeepSeek key in deepseek.api_key and search.api_key (or export DEEPSEEK_API_KEY)
#    llm.api_key is optional; it falls back to the DeepSeek key
#    For route A, also fill cloudflare.account_id / api_token

# 4. Run
python3 lianmi.py "https://example.com/article" -o report.md
python3 lianmi.py "local_video.mp4" -o report.md
python3 lianmi.py "paste some text here" -o report.md
```

## Interface

```text
python3 lianmi.py [-h] [-o OUTPUT] [-c CONFIG] input
```

- `input`: URL, local file path (audio / video / image / PDF / Office document), or plain text; the type is detected automatically.
- `-o, --output`: report output path; defaults to `report.md`.
- `-c, --config`: config file path; defaults to `./config.yaml`.

## Configuration

See `config.example.yaml`. All keys are user-supplied.

| Key | Purpose |
|-----|---------|
| `llm` | OpenAI-compatible endpoint for the three-part summary; defaults to DeepSeek `deepseek-chat` |
| `deepseek.api_key` | DeepSeek key; used for route B ASR, OCR, and as an LLM fallback |
| `search.api_key` | DeepSeek search key for fact-checking; can be the same DeepSeek key |
| `asr.route` | `A` / `B` / `C` |
| `cloudflare` | `account_id` + `api_token`; route A only |
| `ocr.engine` | `deepseek` (default) or `rapidocr` (requires a local install) |

## Layout

- `lianmi.py` — command-line entry point
- `lianmi/` — extraction, transcription, summary, verification, reporting, input detection, config
- `AGENT.md` — agent setup guide
- `config.example.yaml` — config template
- `scripts/scan_release.py` — pre-release scan

## Boundaries

- Douyin link parsing depends on the platform's page structure; a redesign or filtered video can break it. Download the video and pass a local file instead.
- Transcription and OCR accuracy depend on audio quality, accents, and image clarity.
- Routes A/B send audio to the corresponding cloud service; route C stays local when it succeeds and may fall back to the cloud on failure.

---

Author: MarkMa84 (China) · https://github.com/MarkMa84 · https://gitee.com/markma84

License: Apache-2.0 (see [LICENSE](LICENSE))
