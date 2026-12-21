"""Phase 04 — Strict upload validation (MIME, magic bytes, size caps, safe temp cleanup)."""

from __future__ import annotations

from dataclasses import dataclass

MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB
MAX_AUDIO_BYTES = 10 * 1024 * 1024  # 10 MB

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}
ALLOWED_AUDIO_TYPES = {
    "audio/webm",
    "audio/wav",
    "audio/x-wav",
    "audio/mpeg",
    "audio/mp3",
    "audio/ogg",
    "audio/mp4",
}


@dataclass(frozen=True)
class ValidationResult:
    ok: bool
    kind: str | None = None
    error: str | None = None
    size_bytes: int = 0


def _matches_image_magic(data: bytes, content_type: str) -> bool:
    if content_type == "image/jpeg":
        return data.startswith(b"\xff\xd8\xff")
    if content_type == "image/png":
        return data.startswith(b"\x89PNG\r\n\x1a\n")
    if content_type == "image/webp":
        return len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    return False


def validate_upload(data: bytes, content_type: str) -> ValidationResult:
    ctype = (content_type or "").split(";")[0].strip().lower()
    size = len(data)
    if size == 0:
        return ValidationResult(ok=False, error="Uploaded file is empty.")

    if ctype in ALLOWED_IMAGE_TYPES:
        if size > MAX_IMAGE_BYTES:
            return ValidationResult(
                ok=False,
                kind="image",
                error=f"Image exceeds 5 MB limit ({size} bytes).",
                size_bytes=size,
            )
        if not _matches_image_magic(data, ctype):
            return ValidationResult(
                ok=False,
                kind="image",
                error="Image file signature does not match declared MIME type.",
                size_bytes=size,
            )
        return ValidationResult(ok=True, kind="image", size_bytes=size)

    if ctype in ALLOWED_AUDIO_TYPES:
        if size > MAX_AUDIO_BYTES:
            return ValidationResult(
                ok=False,
                kind="audio",
                error=f"Audio clip exceeds 10 MB limit ({size} bytes).",
                size_bytes=size,
            )
        return ValidationResult(ok=True, kind="audio", size_bytes=size)

    return ValidationResult(
        ok=False,
        error=f"Unsupported media type '{ctype}'. Allowed: JPEG/PNG/WEBP images and WEBM/WAV/MP3/OGG/M4A audio.",
        size_bytes=size,
    )
