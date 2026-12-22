# -*- coding: utf-8 -*-
"""图片引擎唯一路由：auto 只用 Codex；ElevenLabs 须用户明确允许并显式点名。

Dreamina / 即梦不出图。任何引擎失败或结果未知都不自动换家、不盲目重提；
收费提交前由 tools/service_request.py 拒绝即梦图片操作。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from projects.ai_video_management.libs.common.production_key import BACKGROUND_DIR_NAME, SCENES_DIR_NAME

CODEX = "codex"
ELEVENLABS = "elevenlabs"
DREAMINA = "dreamina"   # 只用于视频；出图器拿它比较时一律视为禁用
AUTO = "auto"
CHOICES = (AUTO, CODEX, ELEVENLABS)
AUTO_ORDER = (CODEX,)   # 2026-11-08 用户：出图一律 Codex，没有用户允许不用 ElevenLabs（ai_video_management follow-up 341；代码先由 chuanyue_yiri follow-up 036 改）
SCENE_ORDER = AUTO_ORDER
SCENE_MODEL = "gpt-image-2.5-sunburst"  # 2026-10-03 官方文档 / ElevenLabs schema 已核实；后续调用核对最新型号
NO_DREAMINA = "图片禁止 Dreamina（即梦只用于视频）；使用 Codex，或经用户明确允许后使用 ElevenLabs"


def scene_choice(override: str = AUTO) -> list[str]:
    """scene/bg（含 plate）的引擎顺序：与所有图片相同，只用 Codex（2026-11-08 用户定）。"""
    return order(override)


def is_scene(target: Path | str, prompt: str = "") -> bool:
    """scene/bg 归属（scenes / background 目录或 bg 路由键）；出图器用它分流，不再决定能否用即梦。"""
    path = Path(target)
    first_line = prompt.strip().splitlines()[0] if prompt.strip() else ""
    environment = BACKGROUND_DIR_NAME in path.parts or (SCENES_DIR_NAME in path.parts and "episodes" not in path.parts)
    return bool(environment or re.match(r"^bg\d+(?:-\d+)?(?:_|\b)", path.stem)
                or re.match(r"^bg\d+(?:-\d+)?(?:_|\b)", first_line))


def reject_dreamina_image(target: Path | str | None = None, prompt: str = "") -> None:
    """收费提交前兜底：即梦出图一律拒绝，不看归属。"""
    raise ValueError(NO_DREAMINA)


reject_dreamina_scene = reject_dreamina_image   # 旧名：原先只拒 scene/bg，现在所有图片都拒


def order(override: str = AUTO, *, target: Path | str | None = None, prompt: str = "",
          dreamina_ok: bool = True) -> list[str]:
    """auto 只用 Codex；显式点名只用那一家；点名即梦直接报错。
    `target` / `prompt` / `dreamina_ok` 仅为旧调用签名兼容，不影响路由。"""
    if override == DREAMINA:
        raise ValueError(NO_DREAMINA)
    if override not in CHOICES:
        raise ValueError(f"未知引擎 {override}；可选 {', '.join(CHOICES)}")
    return list(AUTO_ORDER) if override == AUTO else [override]
