from __future__ import annotations

import json
from pathlib import Path


class SubtitleStyle:
    def __init__(self) -> None:
        path = Path(__file__).resolve().parents[1] / '.agents/references/project/subtitle_style.json'
        self.settings = json.loads(path.read_text(encoding='utf-8'))

    def font_px(self, lang: str, width: int, height: int) -> float:
        return self.settings['font_px'][lang] * min(width, height) / self.settings['reference_short_edge']

    def srt_font_size(self, lang: str, width: int, height: int) -> float:
        # SRT import uses libass's 288-line script canvas, unlike native-resolution ASS.
        return self.font_px(lang, width, height) * self.settings['libass_srt_playres_y'] / height

    def srt_margin_v(self, width: int, height: int) -> float:
        scale = min(width, height) / self.settings['reference_short_edge']
        return self.settings['safe_bottom_px'] * scale * self.settings['libass_srt_playres_y'] / height
