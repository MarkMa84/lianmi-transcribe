"""报告输出：三段论报告 ＋ 缺 key 逐段打标（绝不静默假装有）。"""
from __future__ import annotations

from datetime import datetime


def render_report(result: dict) -> str:
    """result 里允许缺段；缺的段明说为什么缺。"""
    lines = [
        "# 炼蜜转写总结 · 报告",
        "",
        f"- 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"- 输入：{result.get('input_kind', '?')}　{result.get('input_value', '')}",
    ]
    if result.get("asr_route"):
        lines.append(f"- 转写路线：{result['asr_route']}")
    for note in result.get("notes", []):
        lines.append(f"- ⚠ {note}")

    lines += ["", "## 转写文字稿", ""]
    lines.append(result.get("transcript") or "（未生成：见上方提示）")

    lines += ["", "## 内容骨架", ""]
    skeleton = result.get("skeleton")
    if skeleton:
        lines += [f"{i + 1}. {s}" for i, s in enumerate(skeleton)]
    else:
        lines.append(result.get("skeleton_missing_reason", "（未生成）"))

    lines += ["", "## 核心观点", ""]
    viewpoints = result.get("viewpoints")
    if viewpoints:
        lines += [f"- {v}" for v in viewpoints]
    else:
        lines.append(result.get("viewpoints_missing_reason", "（未生成）"))

    lines += ["", "## 事实（逐条核实）", ""]
    verified = result.get("verified_facts")
    if verified:
        for item in verified:
            mark = item.get("status", "未核实")
            src = ""
            if item.get("sources"):
                src = "　来源：" + "；".join(
                    f"[{s['title'] or s['url']}]({s['url']})" for s in item["sources"][:3]
                )
            note = f"（{item['note']}）" if item.get("note") else ""
            lines.append(f"- 【{mark}】{item['fact']}{src}{note}")
    else:
        lines.append(result.get("facts_missing_reason", "（未生成）"))

    lines += ["", "---", "报告由炼蜜转写总结生成；key 全用户自备，内容未经人工复核。", ""]
    return "\n".join(lines)