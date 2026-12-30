import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[6]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tools'))
from tools import edu_review,edu_video,edu_web

TOPIC=ROOT/'ai_videos/edu_videos/tansuo/t31_challenger_deep'
RUN=TOPIC/'_internal/reviews/lines_r1'
roster=json.loads((RUN/'roster.json').read_text(encoding='utf-8'))
if any(item.get('runtime_slots') for item in roster['items']):
    raise SystemExit('已有实际派单，不能覆盖审查材料；必须新开修订轮次')
for lang in ['zh','en']:
    shots=edu_web.screen_dump(edu_video.Topic(TOPIC,lang),RUN/'materials/screen'/lang)
    (RUN/f'materials/voice_{lang}.md').write_text(edu_review.voice_md(TOPIC,lang,shots),encoding='utf-8')
    (RUN/f'materials/screen_{lang}.md').write_text(edu_review.screen_md(TOPIC,lang,RUN/'materials',shots),encoding='utf-8')
    print(lang,len(shots),'screens refreshed',flush=True)
for item in roster['items']:
    if item['id'].startswith('voice_'):
        item['retell_min']=int(38*.8)
roster['materials']=edu_review.material_fingerprint(RUN,TOPIC)
roster['preparation_note']='未派单前刷新到38句/21镜与两张修订图；原37句准备稿未执行审查，不冒称已有审查通过。'
(RUN/'roster.json').write_text(json.dumps(roster,ensure_ascii=False,indent=2),encoding='utf-8')
edu_review.write_checklist(RUN)
print('Unreviewed materials refreshed; reviewer dispatch still pending')
