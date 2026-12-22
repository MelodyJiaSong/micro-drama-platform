from __future__ import annotations

from typing import Literal

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from apps.api.container import Container
from libs.application.commands.game_capture__command import GameCaptureCommand
from libs.application.commands.game_music__command import GameMusicCommand
from libs.application.queries.game_music__query import GameMusicQuery
from libs.application.dtos.game_capture__dto import GameCaptureCdto
from libs.application.queries.game_capture__query import GameCaptureQuery
from libs.common.game_capture import CAPTURE_ROUTE, Decision, Digest, SceneId

router = APIRouter(prefix="/api" + CAPTURE_ROUTE)
UTF8_JSON = "application/json; charset=utf-8"


class Change(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    drama: str = Field(max_length=200)
    scene: SceneId
    revision: Digest
    action: Literal["ingest"] | Decision
    target: str = Field(default="", max_length=90)
    note: str = Field(default="", max_length=1000)


class MusicChoice(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    drama: str = Field(max_length=200)
    track: int = Field(gt=0)
    version: Literal["original", "A", "B"] | None
    revision: Digest


@router.get("/music")
@inject
def music_view(drama: str, query: GameMusicQuery = Depends(Provide[Container.game_music_query])) -> JSONResponse:
    return JSONResponse(query.catalog(drama).content, headers={"Cache-Control": "no-store"}, media_type=UTF8_JSON)


@router.get("/music/edit")
@inject
def music_edit(drama: str, episode: str, scene: str,
               query: GameMusicQuery = Depends(Provide[Container.game_music_query])) -> JSONResponse:
    data = query.edit(drama, episode, scene).content
    return JSONResponse(data, headers={"Cache-Control": "no-store"}, media_type=UTF8_JSON)


@router.post("/music")
@inject
def music_choose(body: MusicChoice, command: GameMusicCommand = Depends(Provide[Container.game_music_command])) -> JSONResponse:
    data = command.choose(**body.model_dump()).content
    return JSONResponse(data, headers={"Cache-Control": "no-store"}, media_type=UTF8_JSON)


@router.get("")
@inject
def scene_view(drama: str, scene: str | None = None,
               query: GameCaptureQuery = Depends(Provide[Container.game_capture_query])) -> JSONResponse:
    return JSONResponse(query.scene(drama, scene).content, headers={"Cache-Control": "no-store"}, media_type=UTF8_JSON)


@router.get("/casting")
@inject
def cast_photos(drama: str, scene: SceneId,
                query: GameCaptureQuery = Depends(Provide[Container.game_capture_query])) -> JSONResponse:
    return JSONResponse(query.casting(drama, scene).content, headers={"Cache-Control": "no-store"}, media_type=UTF8_JSON)


@router.post("")
@inject
def scene_change(body: Change, command: GameCaptureCommand = Depends(Provide[Container.game_capture_command])) -> JSONResponse:
    result = command.change(GameCaptureCdto(**body.model_dump()))
    return JSONResponse(result.content, headers={"Cache-Control": "no-store"}, media_type=UTF8_JSON)
