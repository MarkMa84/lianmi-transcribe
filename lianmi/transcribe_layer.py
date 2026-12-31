"""转写层：三路线 ASR。

路线 A（免费路线）：Cloudflare Workers AI（whisper-large-v3-turbo，每天 1 万 Neurons ≈ 约 3.5 小时），
  用完/超额自动 fallback 到 DeepSeek ASR 并明确告知。
路线 B（怕麻烦路线）：DeepSeek ASR（POST /v1/tools/asr，multipart，16-bit PCM WAV 或 Ogg Opus，
  单次最长 120 秒、≤8MiB，超了切片；21 种语言自动识别）。
路线 C（本地部署路线）：whisper.cpp / Vosk / sherpa-onnx（隐私场景：音频不出本机；失败可选切回 A/B）。
"""
from __future__ import annotations

import json
import subprocess
import urllib.error
import urllib.request
import wave
from pathlib import Path

# DeepSeek ASR 单次上限：120 秒、8MiB
ASR_MAX_SECONDS = 120
ASR_MAX_BYTES = 8 * 1024 * 1024


def _deepseek_asr_once(wav_path: Path, api_key: str) -> str:
    """单次送 DeepSeek ASR（一片 ≤120 秒）。"""
    import mimetypes

    with open(wav_path, "rb") as f:
        file_bytes = f.read()
    boundary = "----lianmiasr"
    ctype = mimetypes.guess_type(str(wav_path))[0] or "audio/wav"
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{wav_path.name}"\r\n'
        f"Content-Type: {ctype}\r\n\r\n"
    ).encode() + file_bytes + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(
        "https://api.deepseek.com/v1/tools/asr",
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=300) as resp:
        data = json.loads(resp.read().decode("utf-8", errors="replace"))
    if isinstance(data, dict):
        if "text" in data:
            return str(data["text"])
        if "choices" in data:
            return str(data["choices"][0].get("message", {}).get("content", ""))
    return json.dumps(data, ensure_ascii=False)


def _wav_duration_seconds(wav_path: Path) -> float:
    with wave.open(str(wav_path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def _split_wav(wav_path: Path, chunk_seconds: int = ASR_MAX_SECONDS, out_dir: Path | None = None) -> list[Path]:
    """超 120 秒的 WAV 按秒切片（ffmpeg），返回分片路径列表。"""
    duration = _wav_duration_seconds(wav_path)
    if duration <= chunk_seconds:
        return [wav_path]
    out_dir = out_dir or wav_path.parent
    chunks: list[Path] = []
    start = 0.0
    idx = 0
    while start < duration:
        chunk = out_dir / f"{wav_path.stem}_part{idx:03d}.wav"
        cmd = [
            "ffmpeg", "-y", "-ss", str(start), "-t", str(chunk_seconds),
            "-i", str(wav_path), "-ac", "1", "-ar", "16000", "-sample_fmt", "s16",
            str(chunk),
        ]
        subprocess.run(cmd, check=True, capture_output=True, timeout=600)
        chunks.append(chunk)
        start += chunk_seconds
        idx += 1
    return chunks


def transcribe_deepseek(wav_path: str | Path, api_key: str) -> str:
    """路线 B：DeepSeek ASR；>120 秒自动切片＋拼回完整文字稿。"""
    wav_path = Path(wav_path)
    chunks = _split_wav(wav_path)
    parts: list[str] = []
    for chunk in chunks:
        parts.append(_deepseek_asr_once(chunk, api_key))
    return "\n".join(p for p in parts if p)


def _cloudflare_asr(wav_path: Path, cfg) -> str:
    """路线 A 主力：Cloudflare Workers AI（whisper-large-v3-turbo）。"""
    import mimetypes

    url = f"https://api.cloudflare.com/client/v4/accounts/{cfg.cf_account_id}/ai/run/@cf/openai/whisper-large-v3-turbo"
    with open(wav_path, "rb") as f:
        file_bytes = f.read()
    if len(file_bytes) > ASR_MAX_BYTES:
        raise RuntimeError("Cloudflare 单次音频超限，需切片；本路线先走 DeepSeek 兜底")
    boundary = "----lianmicf"
    ctype = mimetypes.guess_type(str(wav_path))[0] or "audio/wav"
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="audio"; filename="{wav_path.name}"\r\n'
        f"Content-Type: {ctype}\r\n\r\n"
    ).encode() + file_bytes + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Authorization": f"Bearer {cfg.cf_api_token}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as e:
        # 超额/限流 ⇒ 走 fallback
        raise RuntimeError(f"Cloudflare Workers AI 调用失败（可能超额）：HTTP {e.code}") from e
    if isinstance(data, dict):
        result = data.get("result") or {}
        if isinstance(result, dict) and "text" in result:
            return str(result["text"])
        if "text" in data:
            return str(data["text"])
    raise RuntimeError(f"Cloudflare 返回无法解析：{str(data)[:200]}")


def transcribe(wav_path: str | Path, cfg) -> tuple[str, list[str]]:
    """按配置路线转写。返回 (文字稿, 提示列表)。

    路线 A：Cloudflare 主力，超额自动 fallback DeepSeek 并明确告知。
    路线 B：DeepSeek ASR。
    路线 C：本地部署（whisper.cpp / Vosk / sherpa-onnx），失败可选切回 A/B。
    """
    notes: list[str] = []
    wav_path = Path(wav_path)

    if cfg.asr_route == "B":
        if not cfg.has_deepseek():
            raise RuntimeError("路线 B 需要 DeepSeek key；缺 key，转写段未生成")
        return transcribe_deepseek(wav_path, cfg.effective_deepseek_key), notes

    if cfg.asr_route == "C":
        text = _transcribe_local(wav_path, notes)
        if text:
            return text, notes
        # 本地失败可选切回 A/B
        notes.append("本地转写失败，按配置切回路线 A/B")
        if cfg.has_deepseek():
            return transcribe_deepseek(wav_path, cfg.effective_deepseek_key), notes
        if cfg.has_cloudflare():
            cfg2 = type(cfg)(**{**cfg.__dict__, "asr_route": "A"})
            return transcribe(wav_path, cfg2)[0], notes
        raise RuntimeError("本地转写失败且无 A/B 可用 key，转写段未生成")

    # 路线 A（默认）
    if cfg.has_cloudflare():
        try:
            return _cloudflare_asr(wav_path, cfg), notes
        except RuntimeError as e:
            notes.append(f"Cloudflare 免费额度不可用（{e}），已自动切换到 DeepSeek 兜底")
    if cfg.has_deepseek():
        return transcribe_deepseek(wav_path, cfg.effective_deepseek_key), notes
    raise RuntimeError("路线 A 需要 Cloudflare 配置或 DeepSeek key（兜底）；都缺，转写段未生成")


def _transcribe_local(wav_path: Path, notes: list[str]) -> str:
    """路线 C：本地部署。依次尝试 whisper.cpp / Vosk / sherpa-onnx（哪个装了就哪个跑）。"""
    # whisper.cpp
    whisper_cli = _which("whisper-cli") or _which("main", paths=("~/whisper.cpp/build/bin",))
    if whisper_cli:
        try:
            model = Path.home() / "whisper.cpp" / "models" / "ggml-base.bin"
            if not model.exists():
                notes.append("whisper.cpp 模型未下载（ggml-base.bin），跳过")
            else:
                out = subprocess.run(
                    [str(whisper_cli), "-m", str(model), "-f", str(wav_path), "-nt", "-np"],
                    capture_output=True, text=True, timeout=1800,
                )
                if out.returncode == 0:
                    return out.stdout.strip()
        except Exception as e:  # noqa: BLE001
            notes.append(f"whisper.cpp 失败：{e}")
    # Vosk
    try:
        from vosk import KaldiRecognizer, Model  # 可选依赖

        model_dir = Path.home() / ".cache" / "vosk-model-small-cn-0.22"
        if model_dir.exists():
            import wave as _wave

            with _wave.open(str(wav_path), "rb") as w:
                rec = KaldiRecognizer(Model(str(model_dir)), w.getframerate())
                rec.SetWords(True)
                texts = []
                while True:
                    data = w.readframes(4000)
                    if not data:
                        break
                    if rec.AcceptWaveform(data):
                        texts.append(json.loads(rec.Result()).get("text", ""))
                texts.append(json.loads(rec.FinalResult()).get("text", ""))
            return "".join(texts).strip()
    except ImportError:
        pass
    except Exception as e:  # noqa: BLE001
        notes.append(f"Vosk 失败：{e}")
    # sherpa-onnx
    try:
        import sherpa_onnx  # 可选依赖

        model_dir = Path.home() / ".cache" / "sherpa-onnx-sense-voice"
        if model_dir.exists():
            recognizer = sherpa_onnx.OfflineRecognizer.from_sense_voice(
                model=str(model_dir / "model.onnx"),
                tokens=str(model_dir / "tokens.txt"),
                num_threads=4,
            )
            stream = recognizer.create_stream()
            import numpy as np
            import wave as _wave

            with _wave.open(str(wav_path), "rb") as w:
                samples = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
            stream.accept_waveform(16000, samples)
            recognizer.decode_stream(stream)
            return stream.result.text.strip()
    except ImportError:
        pass
    except Exception as e:  # noqa: BLE001
        notes.append(f"sherpa-onnx 失败：{e}")
    notes.append("本机未装 whisper.cpp / Vosk / sherpa-onnx，路线 C 不可用")
    return ""


def _which(name: str, paths: tuple[str, ...] = ()) -> str | None:
    import shutil

    found = shutil.which(name)
    if found:
        return found
    import os

    for p in paths:
        cand = Path(os.path.expanduser(p)) / name
        if cand.exists():
            return str(cand)
    return None