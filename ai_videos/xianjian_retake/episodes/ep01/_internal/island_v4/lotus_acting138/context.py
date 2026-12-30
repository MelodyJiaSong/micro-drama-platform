from inventory import *
qc=u/'qc'
def put(f,v):
 f.parent.mkdir(exist_ok=True,parents=True)
 if f.is_file():assert f.read_text('utf8')==v
 else:f.write_text(v,encoding='utf8',newline='\n')
# Point readers to the episode-specific sources. The physical ep01/story.json is a different narrative.
world=d/'2_世界观人设'
c1=world/'characters/c1_李逍遥'
for a in c1.glob('*.md'):put(qc/a.relative_to(d),a.read_text('utf-8-sig'))
vision=(d/'README.md').read_text('utf8').split('## Vision（观众体验）')[-1].split('核心：',1)
put(qc/'bible.md','# 现有剧级文字的适用范围\n\n'+(d/'README.md').as_posix()+' · Vision（观众体验）\n\n'+vision[0].strip()+'\n\n核心：'+vision[1].splitlines()[0]+'\n\n本材料仅为这一段的剪后审看，没找到本段单独定稿的系列规则。角色卡来自当前剧目录。')
goals=[dict(id=c['id'],title=c['title'],items=[dict(key=t['key'],beat=t['note']) for t in clips if t['chapter']==c['id']])for c in cur['chapters']]
src='# 改剪前可查的本段叙事资料\n\n逐字取自 134B 的逐镜说明。只用于核对原有故事信息，不能视作独立故事定稿或要求保留每个旧镜。'+ref.as_posix()+'/preview.json\n\n'+'\n\n'.join('## '+c['title']+'\n\n'+'\n'.join('- '+a['key']+' '+a['beat']for a in c['items']) for c in goals)
put(qc/'ep03_138/story.md',src)
write(qc/'ep03_138/story.json',dict(status='前版逐镜信息，非故事定稿',prior=cur['sha256'],scenes=goals))
a=['# 现场与道具设计来源','未找到完整的当前场景卡。此处附剧中现存的设计文字，非锁定标准。']
for folder in ['p12_破天锤','p23_阵眼石像','p25_断裂的破天锤','p30_灰麻行囊']:
 for f in (world/'props'/folder).glob('*_prompt.txt'):
  a.extend([f.as_posix(),f.read_text('utf-8-sig')])
put(qc/'2_世界观人设/background/原剧现存设计文字.md','\n\n'.join(a))
if not (qc/'runs.json').exists():sys.exit(0)
for r in read(qc/'runs.json').values():
 run=Path(r);f=run/'BRIEF.md';t=f.read_text('utf8')
 head='## 材料\n'
 hint='本轮投影只审对应试剪的实际画面与声音。原片 '+(u/'review138.mp4').resolve().as_posix()+' ，24 fps，0 起算。严格按各自任务书的取材限制。初看观众可按顺序看 '+(qc/'film').resolve().as_posix()+' 中 page01.jpg 至 page12.jpg，共 60 镜，各四格。其他角色有场内 *_look*.jpg、*_play*.jpg 及分镜拼图。在任务书允许听音时，电影原声也有等时的 10 秒一段 WAV，见 '+(qc/'film/audio').resolve().as_posix()+' ，最后一段按实际长度。声音未能实际听见时如实标注，波形不能代替听感。不使用外部服务、本地模型或本地 GPU。报告依照本单的记录要求，表中相同证据用行号互引即可。只据本轮材料写一份完整报告，保留逐项依据，避免重复抄录。\n'
 if hint not in t:
  assert t.count(head)==1
  f.write_text(t.replace(head,head+hint),encoding='utf8',newline='\n')
print('context ready',flush=True)