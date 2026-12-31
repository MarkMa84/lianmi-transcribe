"""入口脚本：URL/文件进来 → 抽音 → ASR → 三段论总结 → 事实核实 → 出报告。

用法：
    python3 lianmi.py <URL|文件路径|纯文字> [-o 报告.md] [-c config.yaml]

缺哪把 key 降级哪段，报告里逐段明说，绝不静默假装有。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from lianmi import config as config_mod
from lianmi import extract_layer, input_layer, report_layer, summary_layer, transcribe_layer, verify_layer


def run_one(raw: str, cfg, report_path: str | None) -> str:
    item = input_layer.classify(raw)
    result: dict = {"input_kind": item.kind, "input_value": item.value, "notes": []}

    text_for_summary = ""
    if item.kind == "text":
        # 纯文字直通总结层（无转写段）
        result["transcript"] = "（纯文字输入，无需转写）"
        text_for_summary = item.value
    elif item.kind in ("audio", "video_file", "video_url"):
        # 抖音链接：先试分享页解析出播放地址并下载；解析失败再引导用户自行下载文件
        if item.kind == "video_url":
            from lianmi import douyin

            try:
                info = douyin.parse_douyin(item.value)
            except RuntimeError as e:
                raise RuntimeError(
                    f"抖音链接自动解析失败（{e}）。可以自行把视频下载成文件，"
                    "再把本地文件路径喂进来（支持 mp4/mov/mp3/wav/m4a 等）。"
                ) from e
            result["douyin_desc"] = info["desc"]
            tmp_video = Path("/tmp") / f"lianmi_{info['aweme_id'] or 'dl'}.mp4"
            try:
                douyin.download_video(info["play_url"], tmp_video)
            except RuntimeError as e:
                raise RuntimeError(
                    f"抖音视频下载失败（{e}）。可以自行把视频下载成文件，再把本地文件路径喂进来。"
                ) from e
            src = tmp_video
        else:
            src = Path(item.value)
        wav = extract_layer.extract_audio(src) if src.suffix.lower() in (".mp4", ".mov", ".mkv", ".avi", ".flv", ".webm", ".ts") else src
        result["asr_route"] = cfg.asr_route
        transcript, notes = transcribe_layer.transcribe(wav, cfg)
        result["notes"].extend(notes)
        result["transcript"] = transcript
        text_for_summary = transcript
    elif item.kind == "article_url":
        text_for_summary = extract_layer.fetch_article_text(item.value)
        result["transcript"] = "（网页正文，无音频）"
    elif item.kind in ("image", "doc"):
        ocr_text = extract_layer.ocr_file(item.value, cfg)
        result["transcript"] = ocr_text
        text_for_summary = ocr_text

    # 三段论总结（缺 LLM key ⇒ 标缺失）
    if text_for_summary:
        try:
            summary = summary_layer.summarize(text_for_summary, cfg)
            result.update(summary)
        except RuntimeError as e:
            result["skeleton_missing_reason"] = str(e)
            result["viewpoints_missing_reason"] = str(e)
            result["facts_missing_reason"] = str(e)

    # 事实核实（缺搜索 key ⇒ 逐条未核实）
    facts = result.get("facts") or []
    if facts:
        result["verified_facts"] = verify_layer.verify_facts(facts, cfg)

    report = report_layer.render_report(result)
    if report_path:
        Path(report_path).write_text(report, encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="炼蜜转写总结：链接/文件 → 转写 → 三段论总结 → 事实核实 → 报告")
    parser.add_argument("input", help="URL / 本地文件路径 / 纯文字")
    parser.add_argument("-o", "--output", default="report.md", help="报告输出路径")
    parser.add_argument("-c", "--config", default=None, help="配置文件路径（默认 ./config.yaml）")
    args = parser.parse_args()

    cfg = config_mod.load_config(args.config)
    missing = config_mod.self_check(cfg)
    if missing:
        print(f"⚠ 启动自检：缺 {', '.join(missing)} key/配置；对应段会在报告里标明，不会静默跳过", file=sys.stderr)

    try:
        report = run_one(args.input, cfg, args.output)
    except RuntimeError as e:
        print(f"✗ {e}", file=sys.stderr)
        return 1
    print(report)
    print(f"\n✓ 报告已写入 {args.output}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())