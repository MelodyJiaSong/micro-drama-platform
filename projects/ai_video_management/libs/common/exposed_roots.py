"""网页只开放 ai_videos，教学视频是其中一个分类。"""
from __future__ import annotations

EXPOSED_TOP_LEVEL: frozenset[str] = frozenset({"ai_videos"})
EDU_VIDEOS_DIR = "ai_videos/edu_videos"
