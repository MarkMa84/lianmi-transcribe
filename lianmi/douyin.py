"""抖音链接解析：分享页 _ROUTER_DATA → 视频播放地址 → 下载视频文件。

抖音网页有反爬，直接抓 www.douyin.com/video/xxx 拿不到数据；
走 iesdouyin.com/share/video/<id>/ 分享页，页面里 window._ROUTER_DATA 带 videoInfoRes。
解析失败（视频不存在/被过滤/改版）时抛 RuntimeError，由调用方引导用户自行下载文件。
"""
from __future__ import annotations

import json
import re
import urllib.request
from pathlib import Path

_SHARE_URL = "https://www.iesdouyin.com/share/video/{vid}/"
_UA = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
)
_ROUTER_RE = re.compile(r"window\._ROUTER_DATA\s*=\s*(\{.*?\})\s*</script>", re.S)
_VID_RE = re.compile(r"/(?:video|share/video|note)/(\d{15,20})")


def extract_video_id(url: str) -> str | None:
    m = _VID_RE.search(url)
    return m.group(1) if m else None


def _fetch_share_page(url: str, timeout: int = 20) -> str:
    vid = extract_video_id(url)
    if not vid:
        # 不是标准 video 链接（可能是短链 v.douyin.com/xxx），先跟跳转拿真实地址
        req = urllib.request.Request(url, headers={"User-Agent": _UA})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            final_url = resp.geturl()
        vid = extract_video_id(final_url)
        if not vid:
            raise RuntimeError(f"无法从链接中识别抖音视频 ID：{url}")
        url = _SHARE_URL.format(vid=vid)
    elif "iesdouyin.com/share" not in url:
        # www.douyin.com/video/<id> 也要换成分享页（网页版有反爬，分享页才带数据）
        url = _SHARE_URL.format(vid=vid)
    req = urllib.request.Request(url, headers={"User-Agent": _UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def parse_douyin(url: str) -> dict:
    """返回 {"desc": 标题/描述, "play_url": 视频播放地址, "aweme_id": ...}。"""
    html = _fetch_share_page(url)
    m = _ROUTER_RE.search(html)
    if not m:
        raise RuntimeError("抖音分享页结构变了（没找到 _ROUTER_DATA），请自行下载视频文件后再喂入")
    data = json.loads(m.group(1))
    page = data.get("loaderData", {}).get("video_(id)/page", {})
    info = page.get("videoInfoRes", {})
    items = info.get("item_list") or []
    if not items:
        reasons = [f.get("filter_reason", "") for f in (info.get("filter_list") or [])]
        raise RuntimeError(f"抖音视频不存在或已被过滤（{','.join(reasons) or '未知'}），请确认链接或自行下载视频文件")
    item = items[0]
    play_urls = (item.get("video", {}).get("play_addr", {}) or {}).get("url_list", [])
    if not play_urls:
        raise RuntimeError("抖音返回里没有视频播放地址，请自行下载视频文件后再喂入")
    return {
        "desc": str(item.get("desc") or ""),
        "play_url": str(play_urls[0]),
        "aweme_id": str(item.get("aweme_id") or ""),
    }


def download_video(play_url: str, out_path: str | Path, timeout: int = 300) -> Path:
    """把播放地址下载成本地视频文件。"""
    out_path = Path(out_path)
    req = urllib.request.Request(play_url, headers={"User-Agent": _UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp, open(out_path, "wb") as f:
        while True:
            chunk = resp.read(65536)
            if not chunk:
                break
            f.write(chunk)
    if out_path.stat().st_size < 1024:
        raise RuntimeError("下载的视频文件太小（可能被拦截），请自行下载视频文件后再喂入")
    return out_path