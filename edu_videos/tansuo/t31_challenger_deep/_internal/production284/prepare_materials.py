import argparse
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT/'tools'))
import edu_review
import edu_video
import edu_web

parser=argparse.ArgumentParser();parser.add_argument('run');parser.add_argument('--append-only',action='store_true');args=parser.parse_args()
run=(ROOT/args.run).resolve()
topic=run.parents[2]
work=topic/'_internal/production284'
inventory=json.loads((work/'chart_texts_v5.json').read_text(encoding='utf-8'))
for lang in ['zh','en']:
 if args.append_only:
  text=(run/f'materials/screen_{lang}.md').read_text(encoding='utf-8')
 else:
  frames=edu_web.screen_dump(edu_video.Topic(topic,lang),run/'materials/screen'/lang)
  (run/f'materials/voice_{lang}.md').write_text(edu_review.voice_md(topic,lang,frames),encoding='utf-8')
  text=edu_review.screen_md(topic,lang,run/'materials',frames)
 schedule=json.loads((work/f'screen_schedule_{lang}.json').read_text(encoding='utf-8'))
 text+='\n\n## Pre-audio review scope / 配音前屏幕文字审查边界\n\n'
 text+='This is a pre-audio screen-text review, not final-cut acceptance. The standard screenshot generator deliberately omits narration subtitles. Evaluate P5 against the current planned fixed display intervals below and the actual screenshots; speech estimates beside lNN are not shot durations. Final recorded timing, burned-in subtitle clearance and audio performance remain later checks. Scores remain your independent judgment.\n\n'
 text+='本轮是配音前的屏幕文字方案审，不是最终成片验收。按原模板，截图没有后期口播字幕。下表是当前HTML实际排定的显示区间；lNN旁估计口播秒数不是镜长。P5按当前截图与此区间审，最终实际音频、字幕净空及共读另审，不冒称本轮已验。\n\n'
 text+='|Shot|Visible interval (seconds)|Lines|\n|---|---|---|\n'
 for shot in schedule['shots']:
  text+=f'|{shot["id"]}|{shot["start"]:.1f}–{shot["start"]+shot["duration"]:.1f} ({shot["duration"]:.1f}s)|{", ".join(shot["lines"]) or "silent"}|\n'
 for shot in schedule['shots']:
  if shot['lines']:continue
  scene=shot['scene'];key=shot['id']
  timeline=json.loads((topic/('timeline.en.json' if lang=='en' else 'timeline.json')).read_text(encoding='utf-8'))
  local_time=shot['start']-timeline['segments'][scene]['offset']+shot['duration']/2
  edu_web.shots(edu_video.Topic(topic,lang),scene,[(key,local_time)],run/'materials/screen'/lang)
  image=(run/f'materials/screen/{lang}/{scene}_{key}.png').relative_to(ROOT).as_posix()
  text+=f'\n### Silent shot {key} / 无对白镜头\n- Planned display: {shot["duration"]} seconds\n- Heading: {shot["title"]}\n- Screenshot: `{image}`\n- Inspect every visible label in the actual image; silence does not imply absence of screen text.\n'
 text+='\n## Embedded chart lettering / 图内文字清单\n\nThe DOM extraction misses lettering embedded in raster diagrams. The following text objects come from the actual chart-rendering source, not OCR and not an independent visual pass. Inspect the screenshots and include these labels in the count. Terrain stills have no embedded lettering; their titles, source and 3× vertical exaggeration are in the DOM.\n\n'
 for key in ['V07','V16','V15b','V17']:
  entry=inventory[f'{key}/{lang}']
  text+=f'### {key}\n'
  for obj in entry['texts']:
   if obj['text'].strip():text+=f'- {obj["text"]}\n'
 (run/f'materials/screen_{lang}.md').write_text(text,encoding='utf-8')
roster_path=run/'roster.json'
roster=json.loads(roster_path.read_text(encoding='utf-8'))
if roster.get('after'):
 previous=ROOT/roster['after']/'issues.json'
 if previous.exists():
  issues=json.loads(previous.read_text(encoding='utf-8'))['issues']
  for item in ['voice_zh','voice_en','screen_zh','screen_en']:
   own=[{k:x.get(k) for k in ['id','where','orig','problem','suggest','status','solution','reason','files']} for x in issues if x['item']==item]
   (run/f'materials/previous_{item}.md').write_text('# Own previous issues only\n\n'+json.dumps(own,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if any(s.get('status')=='done' for item in roster['items'] for s in item.get('runtime_slots',{}).values()):
 raise SystemExit('Cannot replace reviewed materials; open a new round.')
roster['materials']=edu_review.material_fingerprint(run,topic)
roster_path.write_text(json.dumps(roster,ensure_ascii=False,indent=1),encoding='utf-8')
edu_review.write_checklist(run)
print('Prepared both languages with actual static screenshots and planned display intervals.')
