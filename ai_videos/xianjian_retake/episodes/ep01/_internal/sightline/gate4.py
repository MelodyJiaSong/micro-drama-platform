from current import *
q=l;keys=keys2
from tools.production_checklist import ProductionChecklist
import shoot
confirmation=old/'confirmation.json';pr=read(confirmation)
def gate():
 rec={};ev=[];messages=[];pinned={}
 for n in (2,):
  aud=work/(tag(n)+'.json');rc=read(aud);u=root/rc['evidence'];v=read(u)
  assert '通过'in rc['conclusion']and '不通过'not in rc['conclusion']
  assert v['question']==review(n)and sha(u)==rc['source']
  for f,h in v['refs'].items():assert sha(root/f)==h
  ev.extend([aud,u,q/f'rev_{n}.jpg',q/f'rev_{n}.json']);messages.append(rc['thread']);pinned.update(read(q/f'rev_{n}.json')['packs'])
 assert sha(root/pr['review']['path'])==pr['review']['sha256']
 assert next(x for x in read(q/'models.json')['models']if x['id']=='jimeng_video')['available']
 assert not shot_take.filming_checks(ep,keys)
 assert shot_take.stage_resolution(shot_pack.es.settings(drama).get('prompt',{}),'final')=='720p'
 f=src01/'audio_preview.json'
 bound=ev+[ep/'story.json',ep/'filming.json',pp,bp,reg,q/'scope.json',q/'models.json',q/'flow.json',f,root/page(src01)['audio'],confirmation,root/pr['review']['path']]
 for k,j in jobs().items():
  if not k.startswith('ep1_s2_'):continue
  p=live(k);m=read(p/'manifest.json')
  assert sha(p/'manifest.json')==pinned[k] and shot_pack.state(p,j)=='ok'
  assert not reference_use.inspect_pack(root,ep,p,m)
  if k not in keys:continue
  for r in m['refs']:
   assert sha(root/r['src'])==sha(p/r['file'])==r['sha256'] and r['sha256']not in read(reg)['review']
   if r['kind']=='audio':assert r['sha256']==pr['voice_samples'][r['key'][1]]['sha256']
   if r['key'].startswith('c1B_'):assert r['src'].endswith('eye_review/X48B.png')
  bound.extend([p/'prompt.txt',p/'manifest.json']+[p/r['upload']for r in m['refs']]+[root/r['src']for r in m['refs']])
  rec[k]=dict(prompt=m['prompt_sha256'],manifest=sha(p/'manifest.json'),uploads=[sha(p/r['upload'])for r in m['refs']],duration=j['duration'])
 save(q/'scope.json',dict(authorization=auth,primary=keys,settings=pr['render_options'],packs=rec,only='EP01 第二场仅第2及4组各补拍一次，其他组仍暂停。',source=pr['media_source'],voice=pr['voice_samples'],previous_review=pr['review']))
 print('packs validated',stamp(),flush=True)
 c=ProductionChecklist()
 if c.load(drama)['inputs'].get(rel(q/'scope.json'))!=sha(q/'scope.json'):c.bind(drama,list(dict.fromkeys([rel(a)for a in bound])))
 def mark(k,note,files,by='Codex · 客栈与酒约'):
  if c.load(drama)['items'][k]['status']=='pending':c.complete(drama,k,[rel(z)for z in files],by,note)
 mark('vision','客栈里一桩小事点破少年的梦，观众跟着他心动。',[drama/'README.md',bp])
 mark('story','从招呼客人、赏钱到门边讨酒，退回的酒引出练剑之约。',[ep/'story.json',*ev])
 mark('dialogue','第二场12句逐条核对。迎客仍用上次拍摄的哎，音频预演的嘿为同义叹词。',[f,*ev])
 mark('audience','独立观众审第二场连贯拍摄稿和参考图，详见回执。',ev,'独立 Codex '+', '.join(messages))
 mark('truth','素材由用户提供，沿用原作客栈与酒约，保留三更之约。',[confirmation,q/'scope.json'])
 mark('filming','核对完整连续戏与本次补拍范围，迎客手向门，钱袋完整藏好。先对视再吩咐，领头对着画左的伙计说话。',[q/'flow.json',*ev])
 mark('assets','逐一核实实传图片与声音。无审看分镜。',[q/'scope.json',q/'rev_2.jpg',confirmation])
 mark('audio','沿用已听审整集，声样逐项核验。',[confirmation,root/pr['review']['path'],f],'沿用用户整集听审及本次出片确认')
 mark('release','用户明确授权第二场视线修复各一次，720p。',[q/'scope.json',confirmation,*ev],'用户授权，Codex 核对')
 c.gate(ep);shutil.copy2(drama/'production_checklist.json',q/'ready.json')
 print('ready',stamp())
def begin(todo):
 shoot.work=q;shoot.groups=keys;shoot.pack=live;shoot.auth=auth;shoot.scope=read(q/'scope.json')
 assert sha(q/'ready.json')==sha(drama/'production_checklist.json')
 for k in todo:
  if not shoot.ledger(k).exists():shoot.guard(k)
 shoot.main(todo)
if __name__=='__main__':
 if not(q/'ready.json').exists():gate()
 assert len(sys.argv)==1 and keys==keys2 and len(keys)==2
 begin(keys)


