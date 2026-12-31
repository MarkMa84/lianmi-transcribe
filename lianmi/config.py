"""配置读取与启动自检：逐把查 key，缺哪把降级哪段并打标。"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

CONFIG_NAME = "config.yaml"

# 报告里每一段的缺 key 提示（缺哪把、对应哪段、怎么标）
DEGRADE_NOTES = {
    "llm": "缺 LLM key，内容骨架/核心观点未生成",
    "deepseek": "缺 DeepSeek key，ASR 路线 B 不可用；OCR 未生成",
    "cloudflare": "缺 Cloudflare 配置，路线 A 免费额度不可用（已兜底 DeepSeek）",
    "search": "缺搜索 key，事实段未核实",
    "ocr": "缺 OCR key，图片/PDF 段未生成",
}


@dataclass
class Config:
    llm_api_base: str = "https://api.deepseek.com"
    llm_api_key: str = ""
    llm_model: str = "deepseek-chat"
    deepseek_api_key: str = ""
    asr_route: str = "A"
    cf_account_id: str = ""
    cf_api_token: str = ""
    search_api_key: str = ""
    ocr_engine: str = "deepseek"
    # 自检结果：缺哪把 key（报告里逐段打标用）
    missing: list[str] = field(default_factory=list)

    @property
    def effective_deepseek_key(self) -> str:
        return self.deepseek_api_key or self.search_api_key

    @property
    def effective_llm_key(self) -> str:
        # R5：DeepSeek 一把 key 通所有——llm key 没填时用 DeepSeek key 兜底
        return self.llm_api_key or self.effective_deepseek_key

    def has_llm(self) -> bool:
        return bool(self.effective_llm_key)

    def has_deepseek(self) -> bool:
        return bool(self.effective_deepseek_key)

    def has_search(self) -> bool:
        return bool(self.search_api_key)

    def has_cloudflare(self) -> bool:
        return bool(self.cf_account_id and self.cf_api_token)

    def has_ocr(self) -> bool:
        return self.ocr_engine == "rapidocr" or self.has_deepseek()


def _parse_simple_yaml(text: str) -> dict:
    """极简 YAML 解析：只支持 key: value 与两级缩进，够用且无三方依赖。"""
    root: dict = {}
    stack = [(-1, root)]
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip())
        while stack and indent <= stack[-1][0]:
            stack.pop()
        key, _, value = line.strip().partition(":")
        value = value.strip().strip('"').strip("'")
        parent = stack[-1][1]
        if value == "":
            child: dict = {}
            parent[key] = child
            stack.append((indent, child))
        else:
            parent[key] = value
    return root


def load_config(path: str | os.PathLike | None = None) -> Config:
    path = Path(path) if path else Path.cwd() / CONFIG_NAME
    cfg = Config()
    if path.exists():
        data = _parse_simple_yaml(path.read_text(encoding="utf-8"))
        llm = data.get("llm", {})
        ds = data.get("deepseek", {})
        asr = data.get("asr", {})
        cf = data.get("cloudflare", {})
        search = data.get("search", {})
        ocr = data.get("ocr", {})
        cfg.llm_api_base = llm.get("api_base", cfg.llm_api_base)
        cfg.llm_api_key = llm.get("api_key", "")
        cfg.llm_model = llm.get("model", cfg.llm_model)
        cfg.deepseek_api_key = ds.get("api_key", "")
        cfg.asr_route = asr.get("route", "A")
        cfg.cf_account_id = cf.get("account_id", "")
        cfg.cf_api_token = cf.get("api_token", "")
        cfg.search_api_key = search.get("api_key", "")
        cfg.ocr_engine = ocr.get("engine", "deepseek")
    # 环境变量兜底（CI/临时用，不进仓库）
    cfg.llm_api_key = cfg.llm_api_key or os.environ.get("LIANMI_LLM_KEY", "")
    cfg.deepseek_api_key = cfg.deepseek_api_key or os.environ.get("DEEPSEEK_API_KEY", "")
    cfg.search_api_key = cfg.search_api_key or os.environ.get("DEEPSEEK_API_KEY", cfg.search_api_key)
    cfg.cf_account_id = cfg.cf_account_id or os.environ.get("CLOUDFLARE_ACCOUNT_ID", "")
    cfg.cf_api_token = cfg.cf_api_token or os.environ.get("CLOUDFLARE_API_TOKEN", "")
    return cfg


def self_check(cfg: Config) -> list[str]:
    """逐把查 key，返回缺失清单。缺哪把降级哪段，报告里明说，绝不静默假装有。"""
    missing = []
    if not cfg.has_llm():
        missing.append("llm")
    if not cfg.has_deepseek():
        missing.append("deepseek")
    if cfg.asr_route == "A" and not cfg.has_cloudflare():
        missing.append("cloudflare")
    if not cfg.has_search():
        missing.append("search")
    if not cfg.has_ocr():
        missing.append("ocr")
    cfg.missing = missing
    return missing