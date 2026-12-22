import json
from pathlib import Path

WORK=Path(__file__).resolve().parent
source=(WORK/'build_science_stills_v4.py').read_text(encoding='utf-8')
source='\n'.join(line for line in source.splitlines() if 'ax.text(.7, 8.15, title' not in line and 'ax.text(.7, 7.45, subtitle' not in line)+'\n'
source=source.replace('diagram_v4','diagram_v5').replace('science_stills_receipt_v4','science_stills_receipt_v5').replace('chart_texts_v4','chart_texts_v5')
(WORK/'build_science_stills_v5.py').write_text(source,encoding='utf-8')
path=WORK/'selection_cuts.json'
data=json.loads(path.read_text(encoding='utf-8'))
data['cuts']=[c for c in data['cuts'] if c['id'] not in ['l02','l07']]
data['cuts'].append({'id':'l07','lang':'zh','before':'它肚子下面那些亮点','after':'这条鱼肚子下面那些亮点','basis':'整段会话D4建议明确可见指代；简单澄清，待凯本人局部复核。'})
path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print('Prepared body-only diagrams and exact selection edits.')
