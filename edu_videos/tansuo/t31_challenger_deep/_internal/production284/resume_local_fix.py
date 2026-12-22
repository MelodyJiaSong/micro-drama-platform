import hashlib
import json
from pathlib import Path
import shutil

TOPIC=Path(__file__).resolve().parents[2]
WORK=Path(__file__).resolve().parent
before=WORK/'before_resumed_local_fix'
before.mkdir(exist_ok=True)
changes=[
 {'id':'l18','lang':'zh','text':'更深的地方水压还要大，但也有鱼在那里生活。你看这条狮子鱼，这是照着研究者以前拍到的影像还原的。他们是在马里亚纳海沟的另一处拍到这些鱼的，那里差不多八千米深。当时他们放了诱饵，用相机拍到了这些鱼。','basis':'中文第三轮原审稿人给出的完整替换；事实和来源限定不变。'},
 {'id':'l20','lang':'en','text':"So far, nobody's found clear evidence of fish there. But other small animals do live there. Let's see what we find when we get there.",'basis':'英文第三轮原审稿人给出的完整替换；保留缺乏确认而非绝对无鱼的边界。'}
]
inputs={}
for lang,name in [('zh','script.md'),('en','script.en.md')]:
 file=TOPIC/name
 original=file.read_text(encoding='utf-8')
 if not (before/name).exists():shutil.copy2(file,before/name)
 rows=original.splitlines()
 for change in [c for c in changes if c['lang']==lang]:
  prefix=f'- {change["id"]}: '
  index=next(i for i,row in enumerate(rows) if row.startswith(prefix))
  header=rows[index].split('] ',1)[0]+'] '
  change['before']=rows[index][len(header):]
  rows[index]=header+change['text']
 file.write_text('\n'.join(rows)+'\n',encoding='utf-8')
 inputs[name]=hashlib.sha256(file.read_bytes()).hexdigest()
receipt={'scope':'用户中断后说continue；主代理选一次两句局部修复及原审稿人复核，不声称用户选择了ready或听审通过。','full_review_repeated':False,'old_reports_preserved':True,'changes':changes,'input_sha256':inputs,'audio_generated':False,'video_generated':False}
(WORK/'resumed_local_fix.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(inputs))
