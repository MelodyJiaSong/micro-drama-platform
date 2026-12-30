"""Routes package — per-aggregate route files combined into one APIRouter.

Per follow-up 062: the single 850-line `routes.py` was split into
`{aggregate}__route.py` files, one per aggregate. This `__init__.py`
exposes a combined `router` that `apps/api/app_factory.py` mounts on
the FastAPI app via `app.include_router(router)`. Each per-aggregate
file defines its own `APIRouter()`.

Follow-up 233 removed every route that only served the old 0–7 stage
pipeline (eval center, writers room, prompt editing, previz, frames/plates,
intro cards, production export, takes/concat/subtitles, seams, novels,
voices, actors/casting, performance library).
"""
from __future__ import annotations

from fastapi import APIRouter
from apps.api.routes.game_capture__route import router as _game_capture_router
from apps.api.routes.global_workflow__route import router as _global_workflow_router
from apps.api.routes.process_qc__route import router as _process_qc_router
from apps.api.routes.request_log__route import router as _request_log_router
from apps.api.routes.review_run__route import router as _review_run_router
from apps.api.routes.episode_workflow__route import router as _episode_workflow_router
from apps.api.routes.review_reel__route import router as _review_reel_router
from apps.api.routes.scene_cut__route import router as _scene_cut_router
from apps.api.routes.shot_take__route import router as _shot_take_router
from apps.api.routes.eval_suite__route import router as _eval_suite_router

from apps.api.routes.demo_status__route import router as _demo_status_router
from apps.api.routes.shop_items__route import router as _shop_items_router
from apps.api.routes.rank_preview__route import router as _rank_preview_router
from apps.api.routes.character__route import router as _character_router
from apps.api.routes.character_video__route import router as _character_video_router
from apps.api.routes.downloads__route import router as _downloads_router
from apps.api.routes.health__route import router as _health_router
from apps.api.routes.navigation__route import router as _navigation_router
from apps.api.routes.file__route import router as _file_router
from apps.api.routes.media__route import router as _media_router
from apps.api.routes.research__route import router as _research_router
from apps.api.routes.tree__route import router as _tree_router
from apps.api.routes.video_review__route import router as _video_review_router

router = APIRouter()
router.include_router(_game_capture_router)
router.include_router(_eval_suite_router)
router.include_router(_global_workflow_router)
router.include_router(_process_qc_router)
router.include_router(_episode_workflow_router)
router.include_router(_review_reel_router)
router.include_router(_scene_cut_router)
router.include_router(_shot_take_router)
router.include_router(_video_review_router)
router.include_router(_request_log_router)
router.include_router(_review_run_router)
router.include_router(_tree_router)
router.include_router(_file_router)
router.include_router(_media_router)
router.include_router(_downloads_router)
router.include_router(_health_router)
router.include_router(_navigation_router)
router.include_router(_demo_status_router)
router.include_router(_shop_items_router)
router.include_router(_rank_preview_router)
router.include_router(_character_router)
router.include_router(_character_video_router)
router.include_router(_research_router)

from apps.api.routes.publisher__route import router as _publisher_router
router.include_router(_publisher_router)
