"""总结层：用户自备 LLM 三段论（内容骨架 / 核心观点 / 事实）。

缺 LLM key ⇒ 这三段都不生成，报告里明说「缺 LLM key，未生成」，绝不静默假装有。
"""
from __future__ import annotations

import json
import urllib.request

PROMPT = """你是一个内容分析助手。请把下面的内容按三段论整理：

1. 内容骨架：这段内容讲了哪几块，按顺序列出来（每块一句话说清）。
2. 核心观点：作者/讲者最想传达的 3-5 个观点，每条一句话。
3. 事实清单：内容里出现的关键事实/数据/主张，逐条列出（这些条目稍后会逐条联网核实）。

只输出这三段，用下面的 JSON 格式（不要输出别的）：
{{"skeleton": ["..."], "viewpoints": ["..."], "facts": ["..."]}}

内容如下：
---
{text}
---
"""


def summarize(text: str, cfg) -> dict:
    """返回 {"skeleton": [...], "viewpoints": [...], "facts": [...]}；缺 key 抛 RuntimeError。"""
    if not cfg.has_llm():
        raise RuntimeError("缺 LLM key，内容骨架/核心观点/事实段未生成")
    body = json.dumps({
        "model": cfg.llm_model,
        "messages": [
            {"role": "user", "content": PROMPT.format(text=text[:24000])},
        ],
        "temperature": 0.2,
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{cfg.llm_api_base.rstrip('/')}/chat/completions",
        data=body,
        headers={
            "Authorization": f"Bearer {cfg.effective_llm_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=300) as resp:
        data = json.loads(resp.read().decode("utf-8", errors="replace"))
    content = data["choices"][0]["message"]["content"]
    # LLM 可能包一层 ```json ... ```，剥掉再解析
    content = content.strip()
    if content.startswith("```"):
        content = content.split("```")[1] if "```" in content[3:] else content.strip("`")
        if content.lstrip().startswith("json"):
            content = content.lstrip()[4:]
    start, end = content.find("{"), content.rfind("}")
    if start >= 0 and end > start:
        content = content[start:end + 1]
    try:
        parsed = json.loads(content)
    except json.JSONDecodeError:
        return {"skeleton": [content[:2000]], "viewpoints": [], "facts": [], "raw": content}
    return {
        "skeleton": [str(x) for x in parsed.get("skeleton", [])],
        "viewpoints": [str(x) for x in parsed.get("viewpoints", [])],
        "facts": [str(x) for x in parsed.get("facts", [])],
    }