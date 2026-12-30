import hashlib
import json
import re
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[6]
TOPIC=ROOT/'ai_videos/edu_videos/tansuo/t31_challenger_deep'
WORK=TOPIC/'_internal/production284'
sys.path.insert(0,str(ROOT/'tools'))
import edu_web
import edu_video
import edu_review

cuts=WORK/'selection_cuts.json'
data=json.loads(cuts.read_text(encoding='utf-8'))
change={'id':'l20','lang':'zh','before':'我们要去的最深处，到现在还没有确定的鱼类发现。','after':'现在还不能确定，那里有没有鱼。','basis':'联合解决角色审对名词化报告腔与母语审对嵌套确认/见过的冲突：用直接不确定陈述，保留非绝对无鱼边界，后文他类生命不变。'}
if not any(c['id']=='l20' and c['lang']=='zh' for c in data['cuts']):data['cuts'].append(change)
cuts.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
old=change['before'];new=change['after']
script=TOPIC/'script.md'
script.write_text(script.read_text(encoding='utf-8').replace(old,new),encoding='utf-8')
run=TOPIC/'_internal/reviews/visual2_lines_r3'
for filename in ['voice_zh.md','screen_zh.md']:
 file=run/'materials'/filename
 file.write_text(file.read_text(encoding='utf-8').replace(old,new),encoding='utf-8')
for lang in ['zh','en']:
 timeline=json.loads((TOPIC/('timeline.en.json' if lang=='en' else 'timeline.json')).read_text(encoding='utf-8'))
 a,b=timeline['segments']['s4']['lines']['l20']
 for filename in [f'voice_{lang}.md',f'screen_{lang}.md']:
  file=run/'materials'/filename
  text=file.read_text(encoding='utf-8')
  text=re.sub(r'((?:- |### )l20（)[\d.]+s',lambda m:m.group(1)+f'{b-a:.1f}s',text)
  file.write_text(text,encoding='utf-8')
 end=timeline['segments']['s4']['lines']['l20'][1]-.15
 edu_web.shots(edu_video.Topic(TOPIC,lang),'s4',[('l20',end)],run/f'materials/screen/{lang}')
roster_path=run/'roster.json'
roster=json.loads(roster_path.read_text(encoding='utf-8'))
roster['materials']=edu_review.material_fingerprint(run,TOPIC)
roster_path.write_text(json.dumps(roster,ensure_ascii=False,indent=1),encoding='utf-8')
edu_review.write_checklist(run)
print({n:hashlib.sha256((TOPIC/n).read_bytes()).hexdigest() for n in ['script.md','script.en.md']})
