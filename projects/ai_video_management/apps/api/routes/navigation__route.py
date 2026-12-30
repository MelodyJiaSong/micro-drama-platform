"""Removable same-site links. The registry never stores or deletes page content."""
import json
import re
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Lock
from typing import Literal
from urllib.parse import parse_qsl, unquote, urlsplit

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field, field_validator

from apps.api.container import Container

router = APIRouter()
_lock = Lock()
_INDEX = Path("specs/development/ai_video_management/_internal/transient_pages.json")
_DEFAULTS = [
    {"href": "/eval-review/index.html", "title": "评测数据结构评审"},
    {"href": "/shot-duration-v1/index.html", "title": "镜头时长实验"},
    {"href": "/pose-match-v1/index.html", "title": "机位与姿态对照"},
]


class Entry(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    href: str = Field(min_length=2, max_length=4096)
    title: str = Field(min_length=1, max_length=120)

    @field_validator("href")
    @classmethod
    def page_only(cls, href: str) -> str:
        url = urlsplit(href)
        path = unquote(url.path)
        if (not re.match(r"^/[a-zA-Z0-9_-]", href) or url.scheme or url.netloc
                or "\\" in path or ".." in path.split("/") or any(ord(c) < 32 for c in href)
                or path.split("/")[1] in {"api", "assets", "__navigation", "src", "node_modules"}
                or re.search(r"\.(?!html?$)[a-z0-9]{1,8}$", path, re.I) and not path.startswith("/file/")
                or any(re.search(r"token|passw|secret|signature|authorization|cookie|ticket|confirm|api.?key", key, re.I)
                       for key, _ in parse_qsl(url.query, keep_blank_values=True))):
            raise ValueError("仅允许不含凭据的站内页面地址")
        return href


class Edit(Entry):
    action: Literal["register", "remove"]


def _read(path: Path) -> list[dict]:
    if not path.exists():
        return list(_DEFAULTS)
    try:
        return [Entry.model_validate(row).model_dump() for row in json.loads(path.read_bytes())]
    except (TypeError, ValueError, OSError) as exc:
        raise HTTPException(409, "临时导航登记损坏，未覆盖原件") from exc


def _index(root: Path) -> Path:
    path = root / _INDEX
    if path.resolve() != root.resolve() / _INDEX:
        raise HTTPException(409, "临时导航存储路径不合法")
    return path


@router.get("/api/navigation/transient")
@inject
def entries(response: Response, root: Path = Depends(Provide[Container.repo_root_path])):
    response.headers["Cache-Control"] = "no-store"
    return _read(_index(root))


@router.post("/api/navigation/transient")
@inject
def update(edit: Edit, root: Path = Depends(Provide[Container.repo_root_path])):
    path = _index(root)
    with _lock:
        rows = _read(path)
        changed = [row for row in rows if row["href"] != edit.href]
        if edit.action != "remove":
            changed.insert(0, {"href": edit.href, "title": edit.title})
        if changed != rows:
            path.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(dir=path.parent, delete=False, suffix=".tmp") as stream:
                tmp = Path(stream.name)
                stream.write((json.dumps(changed, ensure_ascii=False, indent=2) + "\n").encode())
            try:
                tmp.replace(path)
            finally:
                tmp.unlink(missing_ok=True)
        return changed
