from __future__ import annotations

HOTSPOT_CONFIG_FILE = "hotspot_tracking.json"
HOTSPOT_WORKFLOW = "hotspot-tracking"
HOTSPOT_MODULES = (
    ("01_research", "1 · Research：热点扫描"),
    ("02_topic", "2 · Topic：深研与素材"),
    ("03_production", "3 · Production：视频制作"),
)
HOTSPOT_RESEARCH_FILES = frozenset({"selection.json", "claims.json", "media_ledger.json"})
HOTSPOT_UNDATED = "_undated"
