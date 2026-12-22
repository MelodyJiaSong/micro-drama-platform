from read2 import *
from tools.production_checklist import ProductionChecklist
confirmation=old/'confirmation.json'
pr=read(confirmation);aud=work/(tag+'.json')
rc=read(aud);q=read(root/rc['evidence'])
assert '通过' in rc['conclusion'] and '不通过'not in rc['conclusion'],rc['conclusion']
assert q['question']==review()and rc['source']==sha(root/rc['evidence'])
for a,h in q['refs'].items():assert sha(root/a)==h
assert sha(root/pr['review']['path'])==pr['review']['sha256']
assert next(x for x in read(d/'models.json')['models']if x['id']=='jimeng_video')['available']
assert not shot_take.filming_checks(ep,keys)
assert shot_take.stage_resolution(shot_pack.es.settings(drama).get('prompt',{}),'final')=='720p'
f=src2/'audio_preview.json';p0=read(park(f));rec={}
bound=[ep/'story.json',ep/'filming.json',pp,bp,reg,d/'scope.json',d/'dispatch.json',d/'models.json',d/'finalrefs.jpg',f,root/p0['audio'],confirmation,root/pr['review']['path'],aud,root/rc['evidence']]
for j in sc2['groups']+sc2['shots']:
 k=j['id'];p=p2(k);m=read(p/'manifest.json');txt=(p/'prompt.txt').read_text('utf8')
 assert shot_pack.state(p,j)=='ok' and txt.strip()==shot_pack.filled(j['text'],j['refs']).strip()
 assert not reference_use.inspect_pack(root,ep,p,m)
 if k not in keys:continue
 assert read(d/'dispatch.json')['packs'][k]==sha(p/'manifest.json')
 images=[]
 for r in m['refs']:
  assert sha(root/r['src'])==sha(p/r['file'])==r['sha256'] and r['sha256']not in read(reg)['review']
  if r['kind']=='audio':assert r['sha256']==pr['voice_samples'][r['key'][1]]['sha256']
  if r['key'].startswith('c1B_'):assert r['src'].endswith('eye_review/X48B.png')
  if r['kind']=='image':images.append(dict(path=rel(p/r['upload']),tag=r['tag'],name=r['key'].split('_',1)[-1],role=r['role']))
 bound.extend([p/'prompt.txt',p/'manifest.json']+[p/r['upload']for r in m['refs']]+[root/r['src']for r in m['refs']])
 rec[k]=dict(prompt=m['prompt_sha256'],manifest=sha(p/'manifest.json'),uploads=[sha(p/r['upload'])for r in m['refs']],duration=j['duration'])
 for i in p0['items']:
  if 'ep1_s2_'+i['shot'] in j['shots']:
   i['referencePacks']=[dict(key=k,kind='main',images=images)]
   i['note']=i['detail']+'｜分镜仅看走位。人物按 X48 B，米白店巾搭右肩。'
   for pic in i['frames']:pic['referenceUse']='review-only'
assert len(p0['items'])==22 and all(i['referencePacks']and(root/i['image']).exists()for i in p0['items'])
assert p0['cues']==page(src2)['cues'] and len(p0['cues'])==12
assert abs(float(probe(root/p0['audio'])['streams'][0]['duration'])-p0['duration'])<.1
p0['tagline']='院里跳绳，楼上迎客，门口来了醉汉。分镜看走位，切换参考图可核对实际提交物。'
save(f,p0)
save(d/'scope.json',dict(authorization=auth,primary=keys,settings=pr['render_options'],packs=rec,only='仅第二场五组。',source=pr['media_source'],voice=pr['voice_samples'],previous_review=pr['review']))
print('packs validated',stamp(),flush=True)
c=ProductionChecklist()
if c.load(drama)['inputs'].get(rel(d/'scope.json'))!=sha(d/'scope.json'):
 c.bind(drama,list(dict.fromkeys([rel(f)for f in bound])))
def mark(k,note,files,by='Codex · 第二场客栈'):
 if c.load(drama)['items'][k]['status']=='pending':c.complete(drama,k,[rel(f)for f in files],by,note)
mark('vision','从领头的眼神到伙计口风骤变，让观众从小事看出人物。',[drama/'README.md',bp])
mark('story','迎客、改口、得赏、下楼赶人，留下醉汉的悬念。',[ep/'木头剑.md',aud])
mark('dialogue','十二句核对听审版，客人关门后才报钱数。',[f,aud])
mark('audience',rc['conclusion'],[aud,root/rc['evidence']],'独立 Codex '+rc['thread'])
mark('truth','原作源自用户提供游戏，院里跳绳作生活观察。',[confirmation,d/'dispatch.json'])
mark('filming','核对五组走位和道具，门口醉汉始终坐地。',[d/'dispatch.json',aud])
mark('assets','实传图片逐项核对。角色按定妆照，不传分镜。',[d/'scope.json',d/'finalrefs.jpg',confirmation])
mark('audio','整集听审确认，沿用 L4、H5 等声样。',[confirmation,root/pr['review']['path'],f],'沿用用户整集听审及本次出片确认')
mark('release','本次授权第二场五组 720p。',[d/'dispatch.json',d/'scope.json',confirmation,aud],'用户授权，Codex 核对')
c.gate(ep);shutil.copy2(drama/'production_checklist.json',d/'ready.json')
print('ready',stamp())
