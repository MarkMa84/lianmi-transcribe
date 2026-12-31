# 炼蜜转写总结

**Lianmi Transcribe & Summarize** · Turn links, audio/video, images, PDFs/Office files, or plain text into a three-part report with source-checked facts.

Give it a Douyin link, an article URL, a local audio/video file, an image/document, or a block of text. It extracts the text (or transcribes the audio), produces a report with **content skeleton / core viewpoints / fact list**, then checks each fact through search. Facts with results are marked [verified] and linked to sources; facts that cannot be checked are marked [unverified].

> Chinese: [README.md](README.md) ｜ Agent setup steps: [AGENT.md](AGENT.md)

## Who it's for

- **People who need to get through long content quickly**: video, podcasts, articles and PDFs in, a scannable three-part report out.
- **People who care about sources**: every fact has its own verification status; the report never presents "not found" as "confirmed".
- **People who can bring their own keys**: you can sign up for DeepSeek (plus Cloudflare for route A), edit `config.yaml`, and run a command; or let an agent follow `AGENT.md` to set it up.
- Not intended for zero-configuration setups or human-grade fact-checking.

## Features

- **Many input types**: Douyin links, article URLs, local audio/video, images, PDF/Word/PPT, and plain text.
- **Three-part report**: content skeleton / core viewpoints / fact list; the report also keeps the transcript and any missing-key or fallback notes.
- **Three transcription routes**: free cloud (Cloudflare) / paid cloud (DeepSeek) / local deployment (whisper.cpp, Vosk, sherpa-onnx).
- **Fact-by-fact checking**: calls DeepSeek's search API and lists matching sources under each fact; no result or no search key means [unverified].
- **Missing keys are disclosed**: no keys are embedded; sections that can degrade do so and are labeled, never filled with invented content.
- **Agent setup guide**: `AGENT.md` covers applying for keys, choosing a route, setting up the environment, and verifying the installation.

## Requirements

- Python 3.10+; the core uses only the standard library, so no `pip install` is required.
- `ffmpeg`: needed for video input, audio extraction, and splitting very long audio.
- A DeepSeek API key: used for summarization (LLM), OCR, route B transcription, and search verification.
- Optional: a Cloudflare account (route A); RapidOCR (local OCR); local ASR tools and models (route C).

## Choosing an ASR route

| Route | Who it's for | Cost | Where audio goes |
|-------|--------------|------|------------------|
| A Free cloud (Cloudflare) | You prefer not to pay per use and can sign up for Cloudflare | Free quota is subject to Cloudflare's current terms; on overflow or failure it automatically falls back to DeepSeek | Cloudflare; DeepSeek on fallback |
| B DeepSeek cloud | You don't want to sign up elsewhere | Pay per use; see DeepSeek's current pricing | DeepSeek |
| C Local deployment | You want audio to stay on your machine as much as possible | Local compute; no API fee when local transcription succeeds, A/B rates apply on fallback | Stays local when local transcription succeeds; on local failure the current code falls back to A/B if keys are configured |

## Quick start

```bash
# 1. Get the code (Gitee for mainland China; GitHub: https://github.com/MarkMa84/lianmi-transcribe)
git clone https://gitee.com/markma84/lianmi-transcribe.git && cd lianmi-transcribe

# 2. Copy the config template
cp config.example.yaml config.yaml

# 3. Edit config.yaml:
#    - deepseek.api_key: your DeepSeek key
#    - search.api_key: the same DeepSeek key (the search key is read separately in this version; or export DEEPSEEK_API_KEY)
#    - llm.api_key: optional; falls back to the DeepSeek key above
#    - for route A, also fill cloudflare.account_id / api_token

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

See `config.example.yaml`. All keys are user-supplied; the repository contains none.

- `llm`: OpenAI-compatible endpoint for the three-part summary; defaults to DeepSeek `deepseek-chat`. If `llm.api_key` is empty, `deepseek.api_key` (or the environment variable) is used.
- `deepseek.api_key`: DeepSeek key; used for route B ASR, OCR, and as a fallback for the LLM key.
- `search.api_key`: DeepSeek search key for fact-checking; read separately in this version. If missing, all facts are marked [unverified]. Setting `DEEPSEEK_API_KEY` provides both the DeepSeek and search keys.
- `asr.route`: `A` (Cloudflare → DeepSeek fallback) / `B` (DeepSeek) / `C` (local).
- `cloudflare`: `account_id` + `api_token`, used only by route A.
- `ocr.engine`: `deepseek` (default) or `rapidocr` (optional local dependency).

## Layout

- `lianmi.py` — command-line entry point.
- `lianmi/input_layer.py` — input classification (URL / file / plain text).
- `lianmi/extract_layer.py` — web text extraction, audio extraction, OCR.
- `lianmi/transcribe_layer.py` — the three ASR routes and local/cloud fallbacks.
- `lianmi/summary_layer.py` — content skeleton, core viewpoints, fact list.
- `lianmi/verify_layer.py` — fact-by-fact search verification.
- `lianmi/report_layer.py` — Markdown report output.
- `lianmi/douyin.py` — Douyin share-page parsing and video download.
- `lianmi/config.py` — config loading and startup self-check.
- `AGENT.md` — setup guide for the user's agent.
- `scripts/scan_release.py` — pre-release scan script.
- `config.example.yaml` — config template.

## Boundaries

- **"Verified" is not a human endorsement**: it only means the search API returned a result and a source was attached; the report footer also says the content was not reviewed by a person. Missing search key, failed search, or no result means [unverified].
- **Missing keys degrade different stages**: without an LLM key, the three-part summary is not generated; without a search key, every fact is marked unverified. If the transcription or OCR route needed by the input is entirely unavailable, the program exits with an error rather than producing a fake report.
- **Short-video parsing covers only Douyin share pages**: it depends on the `_ROUTER_DATA` page structure; a platform redesign or filtered video can break it. Download the video and pass a local file instead. Other short-video platforms are not guaranteed.
- **Web text extraction strips HTML**: pages behind a login, rendered by JavaScript, or protected by anti-bot measures may not yield usable text and may leave some navigation/footer text.
- **Privacy boundary of local route C**: audio stays local only when local ASR succeeds; on local failure the current code tries A/B if keys are configured. For strict offline operation, remove the cloud keys or adjust the fallback behavior.
- **Transcription and OCR have model limits**: dialects, noise, overlapping speech, and low-resolution images affect results. Prepare a working local model and environment before choosing route C.
- Routes A/B send audio to the corresponding cloud service; quotas, prices, and API behavior are subject to each provider's current terms.

---

Author: MarkMa84 (China) · https://github.com/MarkMa84 · https://gitee.com/markma84

License: Apache-2.0 (see [LICENSE](LICENSE))
