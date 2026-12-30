from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[4]
PROJECT = ROOT / 'projects/rsi_content_agent'
STATE = Path(os.environ.get('RSI_STATE_DIR', str(ROOT / '.audit/rsi_content_agent'))).resolve()
PORT = int(os.environ.get('RSI_PORT', '8790'))
CREATION_SOURCE_NAMES = ('README.md', 'workflow.json', 'story.json')
SOURCE_PATHS = (
    'AGENTS.md', 'CONVENTIONS.md',
    '.agents/skills/ai-videos-pipeline/modules/story-audience.md',
    '.agents/skills/ai-videos-pipeline/modules/story-characters.md',
    '.agents/skills/ai-videos-pipeline/modules/story-structure.md',
    '.agents/skills/ai-videos-pipeline/modules/filming.md',
    '.agents/skills/ai-videos-pipeline/modules/prompts.md',
    '.agents/skills/ai-videos-pipeline/modules/sound.md',
    '.agents/skills/ai-videos-pipeline/modules/decisions.md',
    '.agents/references/project/media_generation_service.md',
    'specs/development/rsi_content_agent/research.md',
)
BASELINE = {'title_weight': 1.0, 'graph_weight': 0.0, 'max_evidence': 5}

