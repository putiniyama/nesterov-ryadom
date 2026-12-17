"""Опциональная локальная офлайн-расшифровка речи (faster-whisper).

Модель загружается лениво при первом запросе и строго с `local_files_only=True`
(без обращений к внешним серверам и без платных API). Если пакет `faster_whisper`
или кеш модели не установлены (или задан `NESTEROV_STT_DISABLED=1`), сервер
продолжает работу без расшифровки и честно сообщает `available: false` в `/api/health`.
"""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import tempfile
import threading
import time
from typing import Any


DEFAULT_STT_MODEL = "small"
NESTEROV_STT_PROMPT = (
    "Нестеровский муниципальный округ, Калининградская область: "
    "Нестеров, Краснолесье, Ясная Поляна, Токаревка, Чистые Пруды, "
    "Илюшино, Пригородное, Уварово, ЖКХ, управляющая компания, "
    "постановление № 1526, освещение, фонарь, дорога, яма."
)

_LOCK = threading.Lock()
_MODEL: Any = None
_MODEL_NAME: str = ""

_EXT_BY_MIME = {
    "audio/webm": ".webm",
    "audio/ogg": ".ogg",
    "audio/mp4": ".m4a",
    "audio/mpeg": ".mp3",
    "audio/wav": ".wav",
}


class SttUnavailableError(RuntimeError):
    """Локальная модель распознавания речи недоступна."""


def _configured_model() -> str:
    return (os.environ.get("NESTEROV_STT_MODEL") or DEFAULT_STT_MODEL).strip() or DEFAULT_STT_MODEL


def _is_disabled() -> bool:
    return (os.environ.get("NESTEROV_STT_DISABLED") or "").strip().lower() in ("1", "true", "yes")


def _hf_hub_dir() -> Path:
    hub = (os.environ.get("HF_HUB_CACHE") or "").strip()
    if hub:
        return Path(hub).expanduser()
    hf_home = (os.environ.get("HF_HOME") or "").strip()
    if hf_home:
        return Path(hf_home).expanduser() / "hub"
    return Path.home() / ".cache" / "huggingface" / "hub"


def _has_cached_model(model_name: str) -> bool:
    direct = Path(model_name).expanduser()
    if direct.is_dir() and (direct / "model.bin").is_file():
        return True
    slug = model_name.replace("/", "--") if "/" in model_name else f"Systran--faster-whisper-{model_name}"
    snapshots = _hf_hub_dir() / f"models--{slug}" / "snapshots"
    if not snapshots.is_dir():
        return False
    try:
        for snap in snapshots.iterdir():
            if snap.is_dir() and (snap / "model.bin").exists():
                return True
    except OSError:
        return False
    return False


def stt_status() -> dict[str, Any]:
    """Быстрая проверка доступности локальной модели без загрузки весов в память."""
    if _is_disabled():
        return {"available": False, "engine": None, "loaded": False, "offline": True}
    model_name = _configured_model()
    if _MODEL is not None and _MODEL_NAME == model_name:
        return {
            "available": True,
            "engine": f"faster-whisper-{model_name} (int8, локально)",
            "loaded": True,
            "offline": True,
        }
    has_pkg = importlib.util.find_spec("faster_whisper") is not None
    has_weights = has_pkg and _has_cached_model(model_name)
    return {
        "available": bool(has_weights),
        "engine": f"faster-whisper-{model_name} (int8, локально)" if has_weights else None,
        "loaded": False,
        "offline": True,
    }


def _get_model() -> tuple[Any, str]:
    global _MODEL, _MODEL_NAME
    if _is_disabled():
        raise SttUnavailableError("Локальная расшифровка речи отключена настройками сервера.")
    model_name = _configured_model()
    if _MODEL is not None and _MODEL_NAME == model_name:
        return _MODEL, model_name
    if importlib.util.find_spec("faster_whisper") is None:
        raise SttUnavailableError("Пакет faster-whisper не установлен на сервере.")
    if not _has_cached_model(model_name):
        raise SttUnavailableError(
            f"Локальный кеш модели faster-whisper-{model_name} не найден (онлайн-загрузка отключена)."
        )
    with _LOCK:
        if _MODEL is not None and _MODEL_NAME == model_name:
            return _MODEL, model_name
        from faster_whisper import WhisperModel  # type: ignore[import-not-found]

        _MODEL = WhisperModel(
            model_name,
            device="cpu",
            compute_type="int8",
            local_files_only=True,
        )
        _MODEL_NAME = model_name
        return _MODEL, model_name


def transcribe_audio_bytes(raw: bytes, mime_type: str) -> dict[str, Any]:
    """Расшифровывает байты аудио на русском языке строго локально (0 внешних запросов)."""
    if not raw:
        raise ValueError("Пустой аудиофайл.")
    model, model_name = _get_model()
    ext = _EXT_BY_MIME.get(mime_type, ".bin")
    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="nest-stt-") as td:
        audio_path = Path(td) / f"voice{ext}"
        audio_path.write_bytes(raw)
        try:
            segments, info = model.transcribe(
                str(audio_path),
                language="ru",
                beam_size=1,
                vad_filter=True,
                initial_prompt=NESTEROV_STT_PROMPT,
            )
            parts = [seg.text.strip() for seg in segments if seg.text and seg.text.strip()]
        except Exception as exc:
            raise ValueError("Не удалось декодировать аудиофайл для расшифровки.") from exc
    elapsed_ms = max(1, int(round((time.perf_counter() - t0) * 1000)))
    text = " ".join(parts).strip()
    return {
        "text": text,
        "durationSec": round(float(getattr(info, "duration", 0.0) or 0.0), 1),
        "elapsedMs": elapsed_ms,
        "model": f"faster-whisper-{model_name} (int8, локально)",
        "language": getattr(info, "language", None) or "ru",
        "offline": True,
    }
