#!/usr/bin/env python3
"""发布前清洗扫描：私有词＋密钥，零命中才放行（R7）。"""
from __future__ import annotations

import re
import sys
from pathlib import Path

PRIVATE_WORDS = ["魂忆", "母树", "内部服务", "小蜂"]  # PG 单独按词边界扫，避免误伤 "PG13" 之类
SECRET_PATTERNS = [
    (r"sk-[A-Za-z0-9]{20,}", "疑似 API key（sk- 开头长串）"),
    (r"(api[_-]?key|apikey|token|secret|password|passwd)\s*[:=]\s*['\"][^'\"]{8,}['\"]", "疑似硬编码密钥"),
    (r"AKIA[0-9A-Z]{16}", "疑似 AWS access key"),
]

SCAN_EXTS = {".py", ".md", ".yaml", ".yml", ".txt", ".sh"}
SKIP_DIRS = {".git", "__pycache__", ".venv", "node_modules"}
# 扫描脚本自身的词表会误报，跳过自己
SELF_NAME = "scan_release.py"


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    hits: list[str] = []
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in SCAN_EXTS:
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.name == SELF_NAME:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for word in PRIVATE_WORDS:
            if word in text:
                hits.append(f"{path}: 私有词「{word}」")
        for m in re.finditer(r"\bPG\b", text):
            hits.append(f"{path}: 私有词「PG」(line {text[:m.start()].count(chr(10)) + 1})")
        for pattern, label in SECRET_PATTERNS:
            for m in re.finditer(pattern, text):
                hits.append(f"{path}: {label} (line {text[:m.start()].count(chr(10)) + 1})")
    if hits:
        print("✗ 发布扫描未通过：")
        for h in hits:
            print("  -", h)
        return 1
    print("✓ 发布扫描通过：私有词零命中、密钥零命中")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())