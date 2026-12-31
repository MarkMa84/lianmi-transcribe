"""输入层：识别输入类型（抖音链接/普通URL/音频/图片/PDF/纯文字），分派到对应支路。"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".opus", ".flac", ".wma"}
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".tiff"}
DOC_EXTS = {".pdf", ".doc", ".docx", ".ppt", ".pptx"}
VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".avi", ".flv", ".webm", ".ts"}
URL_PREFIXES = ("http://", "https://")
DOUYIN_MARKERS = ("douyin.com", "iesdouyin.com", "tiktok.com")


@dataclass
class InputItem:
    """一条输入：kind 决定走提取层哪条支路。"""
    kind: str  # video_url | article_url | audio | video_file | image | doc | text
    value: str  # URL 或文件路径或纯文字


def classify(raw: str) -> InputItem:
    raw = raw.strip()
    if not raw:
        raise ValueError("输入为空")
    low = raw.lower()
    if low.startswith(URL_PREFIXES):
        if any(m in low for m in DOUYIN_MARKERS):
            return InputItem("video_url", raw)
        return InputItem("article_url", raw)
    p = Path(raw)
    if p.exists():
        ext = p.suffix.lower()
        if ext in AUDIO_EXTS:
            return InputItem("audio", str(p))
        if ext in VIDEO_EXTS:
            return InputItem("video_file", str(p))
        if ext in IMAGE_EXTS:
            return InputItem("image", str(p))
        if ext in DOC_EXTS:
            return InputItem("doc", str(p))
        raise ValueError(f"不认识的文件类型：{ext}")
    # 不是 URL 也不是存在的文件 ⇒ 纯文字直通总结层
    return InputItem("text", raw)