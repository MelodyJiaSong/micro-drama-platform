"""One registered reference card’s media reel."""
from __future__ import annotations

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, Query

from apps.api.container import Container
from libs.application.dtos.character_reel__dto import CharacterReelQdto
from libs.application.queries.character_reel__query import CharacterReelQuery

router = APIRouter()


@router.get("/api/character-reel")
@inject
def character_reel(path: str = Query(...),
                   query: CharacterReelQuery = Depends(Provide[Container.character_reel_query])) -> CharacterReelQdto:
    return query.read(path)
