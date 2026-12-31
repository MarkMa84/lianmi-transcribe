# 炼蜜转写总结

**Lianmi Transcribe & Summarize** · Turn links / audio / video / images / text into a three-part report:
content skeleton / core viewpoints / facts (each one verified).

Feed in a short-video link, an audio/video file, an image, a PDF, or an article URL → extract audio → ASR to text →
three-part summary → online fact-checking → report. Every fact in the report carries a verification mark:
verified ones are tagged 【已核实 / verified】 with a clickable source; anything that cannot be verified is honestly
tagged 【未核实 / unverified】 — never silently faked.

> 中文: [README.md](README.md) ｜ Steps for an AI agent to reproduce: [AGENT.md](AGENT.md)

## Who it's for

This project is for users who **have an AI / agent framework** (something that can run shell commands and read/write
files, e.g. OpenClaw, Claude Code). No agent framework yet? Learn to attach one first — that's a threshold, not a
flaw: **teaching people to use AI and attach agents is part of what this project does.**
Once your agent is attached, tell it "set up Lianmi for me" and it will follow `AGENT.md` in this repo to walk you
through: apply for keys → pick a transcription route → fill in config → verify it works.

## Features

- **Three-part report**: content skeleton / core viewpoints / facts (verified one by one), each fact with a
  verification mark and a clickable source.
- **Three ASR routes, your choice**: free cloud (Cloudflare) / paid cloud (DeepSeek) / local deployment (audio never
  leaves your machine).
- **All keys are user-supplied**: the program never embeds any key. Missing a key? The dependent section is skipped
  and the report says so plainly: "missing X, not generated / not verified".
- **Agent-guided setup**: your agent follows `AGENT.md` to help you apply for keys, pick a route, fill config, verify.
- **Built-in OCR and web search**: images/PDFs go through OCR; fact-checking goes through a search API.

## Requirements

- Python 3.10+
- ffmpeg (for extracting audio from video)
- Any AI / agent framework (for guided setup; optional if you configure keys yourself)

## Choosing an ASR route

| Route | Who it's for | Cost | Privacy |
|-------|--------------|------|---------|
| A Free cloud | Don't want to pay; ok with one extra signup (Cloudflare) | ¥0; free tier ≈ 3.5 h audio/day, falls back to DeepSeek on overflow | Audio goes to the cloud |
| B No-hassle cloud | Don't want any extra signup (DeepSeek only) | Pay per use: roughly ¥0.5–1/day for everyday use | Audio goes to the cloud |
| C Local deployment | Don't want your voice leaving the machine (privacy / offline) | ¥0; hardware reference table in `AGENT.md` | **Audio never leaves your machine** |

## 30-second start

```bash
# 1. clone (Gitee mirror for mainland China; GitHub: github.com/MarkMa84/lianmi-transcribe)
git clone https://gitee.com/markma84/lianmi-transcribe.git && cd lianmi-transcribe

# 2. install deps (Python 3.10+ only; ffmpeg needed on the machine for audio extraction)
pip install pyyaml

# 3. fill in keys (all user-supplied; follow AGENT.md with your agent)
cp config.example.yaml config.yaml
# edit config.yaml, fill in your DeepSeek key, etc.

# 4. run
python3 lianmi.py "https://example.com/article" -o report.md
python3 lianmi.py "some_video.mp4" -o report.md
python3 lianmi.py "paste raw text here" -o report.md
```

## Interface

```
python3 lianmi.py [-h] [-o OUTPUT] [-c CONFIG] input
```

- `input`: URL / local file path (audio, video, image, PDF) / plain text — type is auto-detected.
- `-o, --output`: report output path.
- `-c, --config`: config file path (default `./config.yaml`).

## Configuration

`config.yaml` (template: `config.example.yaml`), all keys user-supplied:

- `llm`: OpenAI-compatible endpoint for the three-part summary (default DeepSeek `deepseek-chat`).
- `deepseek.api_key`: one key for search / ASR / OCR.
- `asr.route`: A (free Cloudflare → DeepSeek fallback) / B (paid DeepSeek) / C (local).
- `cloudflare`: account_id + api_token (route A only).
- `search.api_key`: search API for fact-checking; without it the facts section is marked "unverified".
- `ocr.engine`: deepseek (default) / rapidocr (optional, used only if installed locally).

## Layout

- `lianmi.py` — entry script
- `lianmi/` — pipeline modules (input / extraction / transcription / summary / verification / report / config self-check)
- `AGENT.md` — setup guide for the user's agent (key application / route choice / hardware table)
- `config.example.yaml` — config template

## Boundaries

- **No embedded keys**: everything is user-supplied; a missing key skips its section and is flagged in the report.
- **Fact-checking only trusts real sources**: unverifiable claims are tagged 【未核实 / unverified】; sources are never invented.
- **Short-video link parsing depends on the platform's page structure**: a platform redesign may break parsing
  (audio/video files are unaffected).
- **Transcription accuracy is bounded by the model**: dialects, noise and overlapping speech affect results;
  hardware thresholds for route C are in the table in `AGENT.md`.
- Routes A/B send audio to the respective cloud; choose route C to keep audio on your machine.

---

Author: MarkMa84 (China) · https://github.com/MarkMa84 · https://gitee.com/markma84

License: Apache-2.0 (see [LICENSE](LICENSE))
