"""DI wiring for the ai_video_management API.

Per follow-ups 051 + 060 + 061: route handlers receive aggregate-level
application Query / Command instances (one Factory per aggregate). Each
aggregate class exposes one method per operation. The infrastructure
Readers / Writers are Singleton providers feeding into those Factories. The
route layer does NOT import infrastructure classes — see apps/api/routes/.

Per follow-up 062: routes split into apps/api/routes/{aggregate}__route.py.
`wiring_config` uses `packages=` so every per-aggregate route module's
@inject decorators bind automatically.

Follow-up 233 removed the providers of every old-pipeline feature; what is
left serves the episode workflow, the global workflow catalog, request logs,
the file tree / file / media browsing, the Downloads import, character view
extraction and the topic research workspace.
"""
from __future__ import annotations

from pathlib import Path

from dependency_injector import containers, providers
from libs.application.commands.game_capture__command import GameCaptureCommand
from libs.application.commands.game_music__command import GameMusicCommand
from libs.application.queries.game_music__query import GameMusicQuery
from libs.infrastructure.readers.game_music__reader import GameMusicReader
from libs.infrastructure.writers.game_music__writer import GameMusicWriter
from libs.application.queries.game_capture__query import GameCaptureQuery
from libs.infrastructure.readers.game_capture__reader import GameCaptureReader
from libs.infrastructure.writers.game_capture__writer import GameCaptureWriter
from libs.application.commands.eval_suite__command import EvalSuiteCommand
from libs.application.commands.rubric__command import RubricCommand
from libs.application.queries.rubric__query import RubricQuery
from libs.infrastructure.readers.rubric__reader import RubricReader
from libs.infrastructure.writers.rubric__writer import RubricWriter
from libs.application.queries.eval_suite__query import EvalSuiteQuery
from libs.infrastructure.readers.eval_suite__reader import EvalSuiteReader
from libs.infrastructure.writers.eval_suite__writer import EvalSuiteWriter

from libs.application.commands.character_video__command import CharacterVideoCommand
from libs.application.commands.downloads__command import DownloadsCommand
from libs.application.commands.episode_workflow__command import EpisodeWorkflowCommand
from libs.application.commands.file__command import FileCommand
from libs.application.commands.media__command import MediaCommand
from libs.application.commands.research__command import ResearchCommand
from libs.application.commands.review_reel__command import ReviewReelCommand
from libs.application.commands.shot_take__command import ShotTakeCommand
from libs.application.queries.character__query import CharacterQuery
from libs.application.queries.character_reel__query import CharacterReelQuery
from libs.application.queries.asset_overview__query import AssetOverviewQuery
from libs.application.queries.demo_status__query import DemoStatusQuery
from libs.application.queries.shop_items__query import ShopItemsQuery
from libs.application.queries.rank_preview__query import RankPreviewQuery
from libs.application.queries.episode_workflow__query import EpisodeWorkflowQuery
from libs.application.queries.file__query import FileQuery
from libs.application.queries.global_workflow__query import GlobalWorkflowQuery
from libs.application.queries.process_qc__query import ProcessQcQuery
from libs.application.queries.media__query import MediaQuery
from libs.application.queries.request_log__query import RequestLogQuery
from libs.application.queries.review_run__query import ReviewRunQuery
from libs.application.queries.research__query import ResearchQuery
from libs.application.queries.review_reel__query import ReviewReelQuery
from libs.application.queries.scene_cut__query import SceneCutQuery
from libs.application.queries.tree__query import TreeQuery
from libs.common.exposed_tree import ExposedTree
from libs.common.origin import BoundOrigin
from libs.common.safe_resolve import SafeResolver
from libs.infrastructure.readers.character__reader import CharacterReader
from libs.infrastructure.readers.character_reel__reader import CharacterReelReader
from libs.infrastructure.readers.asset_overview__reader import AssetOverviewReader
from libs.infrastructure.readers.demo_status__reader import DemoStatusReader
from libs.infrastructure.readers.shop_items__reader import ShopItemsReader
from libs.infrastructure.readers.rank_preview__reader import RankPreviewReader
from libs.infrastructure.readers.episode_workflow__reader import EpisodeWorkflowReader
from libs.infrastructure.readers.equipment_route__reader import EquipmentKeyRouter
from libs.infrastructure.readers.file__reader import FileReader
from libs.infrastructure.readers.global_workflow__reader import GlobalWorkflowReader
from libs.infrastructure.readers.process_qc__reader import ProcessQcReader
from libs.infrastructure.readers.prop_route__reader import PropKeyRouter
from libs.infrastructure.readers.request_log__reader import RequestLogReader
from libs.infrastructure.readers.review_run__reader import ReviewRunReader
from libs.infrastructure.readers.research__reader import ResearchReader
from libs.infrastructure.readers.review_reel__reader import ReviewReelReader
from libs.infrastructure.readers.scene_cut__reader import SceneCutReader
from libs.infrastructure.readers.scene_registry__reader import SceneRegistryReader
from libs.infrastructure.readers.scene_route__reader import SceneKeyRouter
from libs.infrastructure.readers.shot_materials__reader import ShotMaterialsReader
from libs.infrastructure.readers.tree__reader import TreeReader
from libs.infrastructure.writers.character_video__writer import CharacterViewExtractor
from libs.infrastructure.writers.downloads__writer import DownloadsImporter
from libs.infrastructure.writers.episode_workflow__writer import EpisodeWorkflowWriter
from libs.infrastructure.writers.file__writer import FileWriter
from libs.infrastructure.writers.media__writer import MediaArchiver, MediaRenamer
from libs.infrastructure.writers.research__writer import ResearchWriter
from libs.infrastructure.writers.review_reel__writer import ReviewReelWriter
from libs.infrastructure.writers.shot_take__writer import ShotTakeWriter
from libs.infrastructure.watchers.file_change__watcher import FileChangeWatcher


class Container(containers.DeclarativeContainer):
    wiring_config = containers.WiringConfiguration(packages=["apps.api.routes"])

    repo_root_path: providers.Dependency[Path] = providers.Dependency()
    bound_origin: providers.Dependency[BoundOrigin] = providers.Dependency()

    game_capture_reader = providers.Singleton(GameCaptureReader, repo_root=repo_root_path)
    game_music_reader = providers.Singleton(GameMusicReader, capture=game_capture_reader)
    game_music_writer = providers.Singleton(GameMusicWriter, repo_root=repo_root_path)
    game_music_query = providers.Factory(GameMusicQuery, reader=game_music_reader)
    game_music_command = providers.Factory(GameMusicCommand, reader=game_music_reader, writer=game_music_writer)
    game_capture_writer = providers.Singleton(GameCaptureWriter, repo_root=repo_root_path)
    game_capture_query = providers.Factory(GameCaptureQuery, reader=game_capture_reader)
    game_capture_command = providers.Factory(GameCaptureCommand, reader=game_capture_reader, writer=game_capture_writer)

    rubric_reader = providers.Singleton(RubricReader, repo_root=repo_root_path)
    rubric_writer = providers.Singleton(RubricWriter, repo_root=repo_root_path)
    rubric_query = providers.Factory(RubricQuery, reader=rubric_reader)
    rubric_command = providers.Factory(RubricCommand, reader=rubric_reader, writer=rubric_writer)
    eval_suite_reader = providers.Singleton(EvalSuiteReader, repo_root=repo_root_path)
    eval_suite_writer = providers.Singleton(EvalSuiteWriter, repo_root=repo_root_path)
    eval_suite_query = providers.Factory(EvalSuiteQuery, reader=eval_suite_reader)
    eval_suite_command = providers.Factory(EvalSuiteCommand, reader=eval_suite_reader, writer=eval_suite_writer)

    # --- Episode workflow (three-module-v1) + global workflow catalog ---------
    episode_workflow_reader = providers.Singleton(EpisodeWorkflowReader, repo_root=repo_root_path)
    episode_workflow_writer = providers.Singleton(EpisodeWorkflowWriter, repo_root=repo_root_path)
    shot_materials_reader = providers.Singleton(ShotMaterialsReader, repo_root=repo_root_path)
    episode_workflow_query = providers.Factory(EpisodeWorkflowQuery, reader=episode_workflow_reader)
    episode_workflow_command = providers.Factory(EpisodeWorkflowCommand, reader=episode_workflow_reader, writer=episode_workflow_writer,
                                                 materials=shot_materials_reader)
    # 整集审片串联（follow-up 260）：writer 是单例，记着正在拼的任务
    review_reel_reader = providers.Singleton(ReviewReelReader, repo_root=repo_root_path)
    review_reel_writer = providers.Singleton(ReviewReelWriter, repo_root=repo_root_path)
    review_reel_query = providers.Factory(ReviewReelQuery, reader=review_reel_reader)
    review_reel_command = providers.Factory(ReviewReelCommand, reader=review_reel_reader, writer=review_reel_writer)
    scene_cut_reader = providers.Singleton(SceneCutReader, repo_root=repo_root_path)
    scene_cut_query = providers.Factory(SceneCutQuery, reader=scene_cut_reader)
    # 人物卡的样片与正片（follow-up 286）
    character_reel_reader = providers.Singleton(CharacterReelReader, repo_root=repo_root_path)
    character_reel_query = providers.Factory(CharacterReelQuery, reader=character_reel_reader)
    # 资产总览（follow-up 293）
    asset_overview_reader = providers.Singleton(AssetOverviewReader, repo_root=repo_root_path)
    asset_overview_query = providers.Factory(AssetOverviewQuery, reader=asset_overview_reader)
    # 英雄 demo 定版标记（follow-up 315）
    demo_status_reader = providers.Singleton(DemoStatusReader, repo_root=repo_root_path)
    demo_status_query = providers.Factory(DemoStatusQuery, reader=demo_status_reader)
    # 商店货单（follow-up 316）
    shop_items_reader = providers.Singleton(ShopItemsReader, repo_root=repo_root_path)
    shop_items_query = providers.Factory(ShopItemsQuery, reader=shop_items_reader)
    # 排行榜预览（follow-up 320）
    rank_preview_reader = providers.Singleton(RankPreviewReader, repo_root=repo_root_path)
    rank_preview_query = providers.Factory(RankPreviewQuery, reader=rank_preview_reader)
    # 草稿条的用户审核（follow-up 265）
    shot_take_writer = providers.Singleton(ShotTakeWriter, repo_root=repo_root_path)
    shot_take_command = providers.Factory(ShotTakeCommand, writer=shot_take_writer)
    global_workflow_reader = providers.Singleton(GlobalWorkflowReader, repo_root=repo_root_path)
    global_workflow_query = providers.Factory(GlobalWorkflowQuery, reader=global_workflow_reader)
    process_qc_reader = providers.Singleton(ProcessQcReader, repo_root=repo_root_path)
    process_qc_query = providers.Factory(ProcessQcQuery, reader=process_qc_reader)

    # --- Infrastructure singletons -----------------------------------------
    exposed_tree: providers.Singleton[ExposedTree] = providers.Singleton(
        ExposedTree, repo_root=repo_root_path
    )
    safe_resolver: providers.Singleton[SafeResolver] = providers.Singleton(
        SafeResolver, root=repo_root_path
    )

    file_reader: providers.Singleton[FileReader] = providers.Singleton(
        FileReader, exposed=exposed_tree, resolver=safe_resolver
    )
    file_writer: providers.Singleton[FileWriter] = providers.Singleton(
        FileWriter, exposed=exposed_tree, resolver=safe_resolver
    )
    scene_registry_reader: providers.Singleton[SceneRegistryReader] = providers.Singleton(
        SceneRegistryReader
    )
    tree_reader: providers.Singleton[TreeReader] = providers.Singleton(
        TreeReader, exposed=exposed_tree, scene_registry=scene_registry_reader
    )
    # Live updates (follow-up 280): one ai_videos/ watcher per process, fanned out to /api/events.
    file_change_watcher: providers.Singleton[FileChangeWatcher] = providers.Singleton(
        FileChangeWatcher, exposed=exposed_tree
    )
    media_renamer: providers.Singleton[MediaRenamer] = providers.Singleton(
        MediaRenamer, exposed=exposed_tree, resolver=safe_resolver
    )
    media_archiver: providers.Singleton[MediaArchiver] = providers.Singleton(
        MediaArchiver, exposed=exposed_tree, resolver=safe_resolver
    )
    research_reader: providers.Singleton[ResearchReader] = providers.Singleton(
        ResearchReader, repo_root=repo_root_path
    )
    research_writer: providers.Singleton[ResearchWriter] = providers.Singleton(
        ResearchWriter, repo_root=repo_root_path, reader=research_reader
    )
    scene_key_router: providers.Singleton[SceneKeyRouter] = providers.Singleton(SceneKeyRouter)
    prop_key_router: providers.Singleton[PropKeyRouter] = providers.Singleton(PropKeyRouter)
    equipment_key_router: providers.Singleton[EquipmentKeyRouter] = providers.Singleton(EquipmentKeyRouter)
    downloads_importer: providers.Singleton[DownloadsImporter] = providers.Singleton(
        DownloadsImporter,
        exposed=exposed_tree,
        resolver=safe_resolver,
        renamer=media_renamer,
        scene_router=scene_key_router,
        prop_router=prop_key_router,
        equipment_router=equipment_key_router,
    )
    character_view_extractor: providers.Singleton[CharacterViewExtractor] = providers.Singleton(
        CharacterViewExtractor, exposed=exposed_tree, resolver=safe_resolver
    )
    character_reader: providers.Singleton[CharacterReader] = providers.Singleton(
        CharacterReader, exposed=exposed_tree, resolver=safe_resolver
    )
    request_log_reader = providers.Singleton(RequestLogReader, exposed_tree=exposed_tree)
    review_run_reader = providers.Singleton(ReviewRunReader, exposed_tree=exposed_tree)

    # --- Application-layer factories: one per aggregate Q/C -----------------
    media_command: providers.Factory[MediaCommand] = providers.Factory(
        MediaCommand, archiver=media_archiver, renamer=media_renamer
    )
    media_query: providers.Factory[MediaQuery] = providers.Factory(
        MediaQuery, exposed=exposed_tree, resolver=safe_resolver
    )
    file_command: providers.Factory[FileCommand] = providers.Factory(
        FileCommand, writer=file_writer
    )
    file_query: providers.Factory[FileQuery] = providers.Factory(
        FileQuery, reader=file_reader
    )
    tree_query: providers.Factory[TreeQuery] = providers.Factory(
        TreeQuery, reader=tree_reader
    )
    request_log_query = providers.Factory(RequestLogQuery, reader=request_log_reader)
    review_run_query = providers.Factory(ReviewRunQuery, reader=review_run_reader)
    research_query: providers.Factory[ResearchQuery] = providers.Factory(
        ResearchQuery, reader=research_reader, writer=research_writer
    )
    research_command: providers.Factory[ResearchCommand] = providers.Factory(
        ResearchCommand, writer=research_writer
    )
    downloads_command: providers.Factory[DownloadsCommand] = providers.Factory(
        DownloadsCommand, importer=downloads_importer
    )
    character_video_command: providers.Factory[CharacterVideoCommand] = providers.Factory(
        CharacterVideoCommand, extractor=character_view_extractor
    )
    character_query: providers.Factory[CharacterQuery] = providers.Factory(
        CharacterQuery, reader=character_reader
    )
