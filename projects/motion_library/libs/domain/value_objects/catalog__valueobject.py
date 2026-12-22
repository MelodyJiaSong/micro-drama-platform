import math
import re
from typing import Any
from urllib.parse import urlsplit, urlunsplit

from libs.domain.errors.catalog__error import CatalogValidationError

ID_PATTERN = re.compile(r"^(src|clip|motion)_[0-9]{4}$")


def reject_unknown(data: dict[str, Any], allowed: set[str], path: str) -> None:
    unknown = sorted(set(data) - allowed)
    if unknown:
        raise CatalogValidationError(f"{path}: unknown keys {unknown}")


def require_keys(data: dict[str, Any], required: set[str], path: str) -> None:
    missing = sorted(required - set(data))
    if missing:
        raise CatalogValidationError(f"{path}: missing keys {missing}")


def valid_id(value: Any, prefix: str) -> bool:
    return isinstance(value, str) and bool(ID_PATTERN.fullmatch(value)) and value.startswith(prefix + "_")


def finite_number(value: Any, path: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise CatalogValidationError(f"{path}: expected finite number")
    return float(value)


def validate_interval(start: Any, end: Any) -> None:
    start_value = finite_number(start, "start_seconds")
    end_value = finite_number(end, "end_seconds")
    if start_value < 0 or end_value <= start_value:
        raise CatalogValidationError("invalid clip interval")


def normalize_url(value: str) -> str:
    if not value:
        return ""
    try:
        parts = urlsplit(value)
        if parts.scheme.lower() not in ("http", "https") or not parts.hostname:
            raise ValueError
        port = parts.port
        default = (parts.scheme.lower() == "http" and port == 80) or (parts.scheme.lower() == "https" and port == 443)
        host = parts.hostname.lower()
        netloc = host if not port or default else f"{host}:{port}"
        return urlunsplit((parts.scheme.lower(), netloc, parts.path, parts.query, parts.fragment))
    except ValueError as error:
        raise CatalogValidationError(f"invalid URL: {value}") from error


def normalize_sha(value: Any) -> Any:
    if value in (None, ""):
        return value
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", value):
        raise CatalogValidationError("invalid SHA-256")
    return value.lower()


def pending_visual() -> dict[str, Any]:
    return {
        "full_body": "pending", "occlusion": "pending", "stability": "pending",
        "reviewer": None, "reviewed_at": None, "evidence": [],
    }
