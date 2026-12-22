from lens import *
from tools import reference_use
from tools.production_checklist import ProductionChecklist
confirmation=old/'confirmation.json'
pr=read(confirmation)
aud=work/(tag+'.json')
review=entry/'audio_preview.json'
ss=folders[1]/'audio_preview.json'
d=read(t/'approval.json')
assert d['message']==auth and read(s/'review.json')['approved']
assert [sha(dest/(i+'.mp4'))for i in 'AB']==[u['sha256']for u in d['material']]
assert [sha(f)for f in material()]==[u['sha256']for u in d['references']]
assert len(read(review)['cues'])==38 and read(review)['cues']==read(ss)['cues'][:38] and sha(root/pr['review']['path'])==pr['review']['sha256']
assert read(review)['cues']==prior(review)['cues'] and read(ss)['cues']==prior(ss)['cues']
assert next(x for x in read(t/'models.json')['models']if x['id']=='jimeng_video')['available']
assert not shot_take.filming_checks(ep,selected)
assert shot_take.stage_resolution(shot_pack.es.settings(drama).get('prompt',{}),'final')=='720p'
rec={};vids=[]
bound=[ep/'story.json',ep/'filming.json',pp,bp,reg,s/'review.json',t/'approval.json',t/'models.json',t/'view.json',s/'arm_step_check.json',s/'blade_clearance.json',s/'blend_audit.json',review,ss,root/read(ss)['audio'],root/read(review)['audio'],dest/'A.mp4',dest/'B.mp4',confirmation,aud,root/pr['review']['path']]
for f,h in read(t/'view.json').items():
 assert sha(root/f)==h;bound.append(root/f)
for j in s1list['groups']+s1list['shots']:
 k=j['id'];p=pack(k);m=read(p/'manifest.json');txt=(p/'prompt.txt').read_text('utf8')
 assert shot_pack.state(p,j)=='ok' and txt.strip()==shot_pack.filled(j['text'],j['refs']).strip()
 assert not reference_use.inspect_pack(root,ep,p,m)
 if k not in selected:continue
 duration=int(txt.splitlines()[1][3:-1])
 assert duration==(20 if k.endswith('g1')else 15) and '自行自然发挥' in txt and '无须逐帧模仿'in txt
 for r in m['refs']:
  assert sha(root/r['src'])==sha(p/r['file'])==r['sha256'] and r['sha256']not in read(reg)['review']
  if r['kind']=='audio':assert r['sha256']==pr['voice_samples'][r['key'][1]]['sha256']
  if r['key'].startswith('c1B_'):assert r['src'].endswith('eye_review/X48B.png')
  if r['kind']=='video':
   assert sha(p/r['upload'])==r['sha256']
   vids.append(r['sha256'])
 bound.extend([p/'prompt.txt',p/'manifest.json']+[p/r['upload']for r in m['refs']]+[root/r['src']for r in m['refs']])
 rec[k]=dict(prompt=m['prompt_sha256'],manifest=sha(p/'manifest.json'),uploads=[sha(p/r['upload'])for r in m['refs']],duration=duration)
assert vids==[sha(f)for f in material()] and set(rec)==set(selected)
print('packs OK',[(k,r['duration']) for k,r in rec.items()],flush=True)
rc=read(aud);q=read(root/rc['evidence'])
assert '通过' in rc['conclusion'] and '不通过'not in rc['conclusion'] and '无必改' in rc['conclusion'],rc['conclusion']
assert q['question']==brief()and rc['source']==sha(root/rc['evidence'])
for a,h in q['refs'].items():assert sha(root/a)==h
bound.append(root/rc['evidence'])
save(t/'scope.json',dict(authorization=auth,primary=selected,settings=pr['render_options'],packs=rec,only='S1 梦境两镜。白模给动作方向和受力，细节自由发挥。',motion=d,source=pr['media_source'],voice=pr['voice_samples'],previous_review=pr['review']))
c=ProductionChecklist()
if c.load(drama)['inputs'].get(rel(t/'scope.json'))!=sha(t/'scope.json'):
 c.bind(drama,list(dict.fromkeys([rel(t/'scope.json')]+[rel(f)for f in bound])))
def mark(k,note,files,by='Codex · 开场动作第四版'):
 if c.load(drama)['items'][k]['status']=='pending':c.complete(drama,k,[rel(f)for f in files],by,note)
mark('vision','够不到剑柄的喜感接回婶婶和家人的牵挂，梦境动作服务于梦醒的反差。',[drama/'README.md',bp])
mark('story','踏剑逃离追兵、掌风封路、穿瀑后避障、斜擦、摔落和够剑。醒后卧房不重拍。',[ep/'木头剑.md',aud])
mark('dialogue','核对既有对白和声样，保留整集听审版本。A 无台词，B 仅婶婶从梦外呼喊。',[ss,review,aud])
mark('audience',rc['conclusion'],[aud,root/rc['evidence']],'独立 Codex '+rc['thread'])
mark('truth','用户已提供 Pal98 素材，允许本集改编与内部制作。追逐与避险为剧版设计。',[confirmation,t/'view.txt'])
mark('filming','A 与 B 采用获准白模。手部仅球标位置，前臂保持定长，步态和表演细节自由发挥。',[s/'review.json',t/'stride_view.jpg',t/'approval.json',s/'arm_step_check.json',s/'blade_clearance.json'])
mark('assets','核对 X48 B、老妪、青穗剑和实景。仅三段无声动作上传，故事板、带声连播及对照未入包。',[t/'scope.json',t/'stride_cast.jpg',confirmation])
mark('audio','已核对听审和整集音频文件，原对白和 L4 声样不变。',[confirmation,root/pr['review']['path'],review,ss],'沿用用户整集听审及本次出片确认')
mark('release','用户已确认开场新版白模和两条 720p 正式出片，授权范围仅限本次。',[t/'approval.json',t/'scope.json',confirmation,aud],'用户授权，Codex 核对')
c.gate(ep);shutil.copy2(drama/'production_checklist.json',t/'ready.json')
print('ready',stamp())

