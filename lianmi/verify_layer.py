"""核实层：DeepSeek Search API 逐条事实核实（POST /v1/tools/search）。

缺搜索 key ⇒ 事实段逐条标「未核实」，绝不静默假装有。
"""
from __future__ import annotations

import json
import urllib.request

SEARCH_URL = "https://api.deepseek.com/v1/tools/search"


def _search_once(query: str, api_key: str) -> list[dict]:
    body = json.dumps({"query": query}).encode("utf-8")
    req = urllib.request.Request(
        SEARCH_URL,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8", errors="replace"))
    # 兼容 {results:[...]} / {web:[...]} / 纯列表
    if isinstance(data, list):
        return data
    for key in ("results", "web", "items", "data"):
        if isinstance(data.get(key), list):
            return data[key]
    return []


def verify_facts(facts: list[str], cfg) -> list[dict]:
    """逐条核实。返回 [{"fact":..., "status": "已核实|未核实", "sources": [...], "note": ...}]。"""
    if not cfg.has_search():
        return [
            {"fact": f, "status": "未核实", "sources": [], "note": "缺搜索 key，未核实"}
            for f in facts
        ]
    out = []
    for fact in facts:
        try:
            results = _search_once(fact, cfg.search_api_key)
        except Exception as e:  # noqa: BLE001
            out.append({"fact": fact, "status": "未核实", "sources": [], "note": f"核实失败：{e}"})
            continue
        sources = [
            {"title": str(r.get("title") or r.get("name") or ""), "url": str(r.get("url") or r.get("link") or "")}
            for r in results[:5]
            if isinstance(r, dict)
        ]
        out.append({
            "fact": fact,
            "status": "已核实" if sources else "未核实",
            "sources": sources,
            "note": "" if sources else "搜索无结果，未核实",
        })
    return out