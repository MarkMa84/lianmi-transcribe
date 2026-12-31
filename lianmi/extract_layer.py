"""提取层：音视频抽取（视频→音频）、网页正文抓取（URL→文字）、OCR（图片/PDF→文字）。

- 网页正文抓取：GET URL，剥 HTML 标签出正文。
- OCR：默认 DeepSeek OCR（POST /v1/tools/ocr）；本机 RapidOCR 可选，不默认装。
- 音视频抽取：调本机 ffmpeg 抽 16-bit PCM WAV（DeepSeek ASR 与本地路线都要这个格式）。
"""
from __future__ import annotations

import html
import re
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

_TAG_RE = re.compile(r"<(script|style|noscript)[^>]*>.*?</\1>", re.S | re.I)
_ANY_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")


def fetch_article_text(url: str, timeout: int = 30) -> str:
    """URL → 正文文字：抓取 HTML，剥标签。"""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (lianmi-transcribe)"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
    text = _TAG_RE.sub(" ", raw)
    text = _ANY_TAG_RE.sub(" ", text)
    text = html.unescape(text)
    text = _WS_RE.sub(" ", text).strip()
    if not text:
        raise RuntimeError(f"网页正文为空：{url}")
    return text


def extract_audio(video_path: str | Path, out_dir: str | Path | None = None) -> Path:
    """视频/音频 → 16-bit PCM WAV（ffmpeg；缺 ffmpeg 时报错并提示安装）。"""
    video_path = Path(video_path)
    out_dir = Path(out_dir) if out_dir else video_path.parent
    out_path = out_dir / (video_path.stem + ".wav")
    cmd = [
        "ffmpeg", "-y", "-i", str(video_path),
        "-ac", "1", "-ar", "16000", "-sample_fmt", "s16",
        str(out_path),
    ]
    try:
        subprocess.run(cmd, check=True, capture_output=True, timeout=600)
    except FileNotFoundError as e:
        raise RuntimeError("本机没有 ffmpeg，无法抽取音频；请先安装 ffmpeg（brew install ffmpeg / apt install ffmpeg）") from e
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"ffmpeg 抽音失败：{e.stderr.decode(errors='replace')[-300:]}") from e
    return out_path


def ocr_file(path: str | Path, cfg) -> str:
    """图片/PDF → 文字。默认 DeepSeek OCR；engine=rapidocr 时用本机 RapidOCR（可选，不默认装）。"""
    path = Path(path)
    if cfg.ocr_engine == "rapidocr":
        try:
            from rapidocr_onnxruntime import RapidOCR  # 可选依赖，不默认装
        except ImportError as e:
            raise RuntimeError("未安装 RapidOCR；请用默认 DeepSeek OCR，或 pip install rapidocr_onnxruntime") from e
        engine = RapidOCR()
        result, _ = engine(str(path))
        return "\n".join(line[1] for line in (result or []))
    # 默认：DeepSeek OCR（POST /v1/tools/ocr，支持 PDF/Word/PPT/图片，按页）
    # 必填两字段：file ＋ purpose（传其他字段会 400）；purpose 用 text_recognition
    import json
    import mimetypes
    from urllib.request import Request

    api_key = cfg.effective_deepseek_key
    if not api_key:
        raise RuntimeError("缺 DeepSeek key，OCR 段未生成")
    boundary = "----lianmiocr"
    with open(path, "rb") as f:
        file_bytes = f.read()
    ctype = mimetypes.guess_type(str(path))[0] or "application/octet-stream"
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{path.name}"\r\n'
        f"Content-Type: {ctype}\r\n\r\n"
    ).encode() + file_bytes + (
        f"\r\n--{boundary}\r\n"
        f'Content-Disposition: form-data; name="purpose"\r\n\r\n'
        f"text_recognition\r\n"
        f"--{boundary}--\r\n"
    ).encode()
    req = Request(
        "https://api.deepseek.com/v1/tools/ocr",
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")[:300]
        raise RuntimeError(f"DeepSeek OCR 返回 HTTP {e.code}：{detail}") from e
    if isinstance(data, dict) and "error" in data:
        raise RuntimeError(f"DeepSeek OCR 报错：{data['error']}")
    # 响应：pages[].text 逐页拼接
    if isinstance(data, dict) and isinstance(data.get("pages"), list):
        return "\n".join(str(p.get("text", "")) for p in data["pages"])
    return json.dumps(data, ensure_ascii=False)