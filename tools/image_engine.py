# -*- coding: utf-8 -*-
"""图片引擎唯一路由：auto 只用 Codex；ElevenLabs 须用户明确允许并显式点名。

Dreamina / 即梦不出图。任何引擎失败或结果未知都不自动换家、不盲目重提；
收费提交前由 tools/service_request.py 拒绝即梦图片操作。
"""
from __future__ import annotations

from typing import NoReturn

CODEX = "codex"
ELEVENLABS = "elevenlabs"
AUTO = "auto"
CHOICES = (AUTO, CODEX, ELEVENLABS)
SCENE_MODEL = "gpt-image-2.5-sunburst"


def reject_dreamina_image() -> NoReturn:
    raise ValueError("图片禁止 Dreamina，使用 Codex 或经用户明确允许后显式指定 ElevenLabs")


def resolve(engine: str = AUTO) -> str:
    """一次只选择一个引擎。图片的类别、路径和字数都不改变授权。"""
    if engine == "dreamina":
        reject_dreamina_image()
    if engine not in CHOICES:
        raise ValueError(f"未知引擎 {engine}，可选 {', '.join(CHOICES)}")
    return CODEX if engine == AUTO else engine
