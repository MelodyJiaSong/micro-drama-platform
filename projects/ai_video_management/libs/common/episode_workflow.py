from __future__ import annotations

import hashlib
import json
from typing import Any

# Opaque ID stored in project files. It never selects the number or layout of modules.
WORKFLOW_ID = "three-module-v1"
WORKFLOW_MARKER = "workflow.json"
MODULES = ("story", "filming", "prompts")
# The second half of the workflow has its own readers for cuts, sound and delivery.
PLACEHOLDER_STAGES = ("edit", "sound", "delivery")
MODULE_LABELS = {"story": "故事创作", "filming": "影视改编", "prompts": "Prompt 编译与出片"}
STAGE_LABELS = {**MODULE_LABELS, "edit": "剪辑", "sound": "声音与音乐", "delivery": "成片交付"}
MODULE_NAV_LABELS = {"story": "2_故事", "filming": "3_影视改编", "prompts": "4_Prompt编译与出片",
                     "edit": "5_剪辑", "sound": "6_声音与音乐", "delivery": "7_成片交付"}
WORLD_FACTS_FILE = "world_rules.md"
STATE_CHANGES_FILE = "state_changes.md"


def fingerprint(value: Any) -> str:
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def empty_document(module: str) -> dict[str, Any]:
    content = {"brief": "", "text": ""} if module == "story" else {"scenes": []}
    return {"content": content, "source_revision": None, "approved_revision": None}
