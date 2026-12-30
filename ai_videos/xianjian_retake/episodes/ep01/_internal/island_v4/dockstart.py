from dockplan import *
def run():
 g=read(loc/'grant.json')
 pack=read(loc/'proposal.json')
 if not (loc/'ready.json').exists():
  cold=read(loc/'check.json');audit=root/cold['evidence'];brief=read(loc/'brief.json')
  assert cold['conclusion'].lstrip('*').startswith('通过') and sha(audit)==cold['source'] and brief['question']==read(audit)['question']
  assert sha(loc/'proposal.json')==brief['source'] and all(sha(root/a)==b for a,b in read(audit)['refs'].items())
  assert g['authorization']==auth and sha(ep/'previews/ep02_crossing/preview.json')==g['before']
  assert any(x['id']=='jimeng_video' and x['available'] for x in read(loc/'models.json')['models'])
  for f in [I/'listen.json',ep/'_internal/market_720/listen.json']:
   c=read(f);s=root/c['source'];assert c['approved'] and c['reply'] and c['sheet']==sha(s) and c['audio']==sha(root/read(s)['audio'])
  assert not shot_take.filming_checks(ep,order)
  assert shot_take.stage_resolution(shot_pack.es.settings(drama).get('prompt',{}),'final')=='720p'
  before=loc/'before';before.mkdir(exist_ok=True)
  if not(before/'prompts.json').exists():assert sha(pp)==g['old'] and sha(drama/'production_checklist.json')==g['live']
  for f in [pp,drama/'production_checklist.json',drama/'production_checklist.md']:
   if not(before/f.name).exists():shutil.copy2(f,before/f.name)
  previous=sha(pp);j=read(pp);did=[]
  for scene in j['content']['scenes']:
   for piece in scene['groups']:
    key=piece['id']
    if key not in order:continue
    row=pack[key]
    for state in ('old','goal'):assert row[state].pop('scene')==key.split('_')[1]
    if key==order[-1]:
     assert '各按台词顺序说完'in cold['conclusion']
     row['goal']['text']=row['goal']['text'].replace('每个人只说自己的一句','各按台词顺序说完')
     row['prompt']=shot_pack.filled(row['goal']['text'],row['goal']['refs'])
     save(loc/'reviewed_correction.json',dict(key=key,final=row['prompt'],reason=cold['conclusion']))
    assert piece in (row['old'],row['goal'])
    if piece==row['old']:assert sha(pack6(key)/'manifest.json')==row['bound']
    if not(before/key).exists():shutil.copytree(pack6(key),before/key)
    piece.update(row['goal']);did.append(key)
  assert did==order and sha(pp)==previous
  if read(pp)!=j:save(pp,j)
  bound=[loc/'reviewed_correction.json',loc/'grant.json',loc/'models.json',loc/'check.json',loc/'brief.json',loc/'proposal.json',audit,loc/'assets.jpg',ep/'story.json',ep/'filming.json',pp,reg]
  for f in [I/'listen.json',ep/'_internal/market_720/listen.json']:
   s=root/read(f)['source'];bound.extend([f,s,root/read(s)['audio']])
  packs={}
  for k in order:
   for mode in ['sync','check']:subprocess.run([sys.executable,'tools/shot_pack.py',mode,str(ep),k],cwd=root,check=True)
   p=pack6(k);m=read(p/'manifest.json');shot,sd=shot_take.shot_info(ep,k)
   assert p.parent==sd and shot_pack.state(p,shot)=='ok'and not reference_use.inspect_pack(root,ep,p,m)
   assert (p/'prompt.txt').read_text('utf-8-sig').strip()==pack[k]['prompt'].strip()
   for r in m['refs']:
    assert r['kind'] in ['audio','image'] and sha(p/r['file'])==sha(root/r['src'])==r['sha256'] and r['sha256']not in read(reg)['review']
    bound.extend([root/r['src'],p/r['upload']])
   bound.extend([p/'manifest.json',p/'prompt.txt'])
   packs[k]=dict(manifest=sha(p/'manifest.json'),prompt=m['prompt_sha256'],uploads=[sha(p/r['upload'])for r in m['refs']],duration=shot['duration'])
  save(loc/'scope.json',dict(authorization=auth,packs=packs,previous=read(I/'listen.json'),episode='重分集后第二集',credits='单次，每组一条',review=sha(loc/'check.json')))
  c=ProductionChecklist();c.bind(drama,list(dict.fromkeys(rel(f)for f in bound+[loc/'scope.json'])))
  def mark(k,n,files,by='Codex · 第二集奔向渡口'):
   c.complete(drama,k,[rel(f)for f in files],by,n)
  mark('vision','让找不到船的着急落在奔跑、求人和被拒上。',[drama/'README.md',loc/'brief.json'])
  mark('story','服药收包以后奔向码头，先问众船家，再被渔翁和水生拒绝，最后张四答应。',[ep/'story.json',loc/'proposal.json'])
  mark('dialogue','用原来听审过的水生叔、渔翁、主角对白，求救先向众人喊，再转向水生。前两段只拍动作。',[loc/'proposal.json',I/'listen.json'])
  mark('audience','由独立上下文只审本次三组拍摄稿、图和前后情境。',[loc/'check.json',audit,loc/'brief.json',loc/'assets.jpg'],'独立 Codex '+cold['thread'])
  mark('truth','同一只包同一把长刀，船工收绳，白发渔翁、斗笠水生及头带张四三人分清。',[loc/'assets.jpg',loc/'scope.json'])
  mark('filming','保留从左向右的跑向，院巷沿岸至栈桥，天色逐渐转阴。',[ep/'filming.json',loc/'scope.json',loc/'proposal.json'])
  mark('assets','三组逐图校验，独立造型与净景。',[loc/'scope.json',loc/'assets.jpg'])
  mark('audio','重分集之前这三组在原第三集，当时整集有声审听已获明确认可。',[I/'listen.json',ep/'_internal/market_720/listen.json',root/read(I/'listen.json')['source']],'用户已确认')
  mark('release','用户已授权第二集出片和问题重拍，本轮只补码头三组。',[loc/'grant.json',loc/'scope.json',loc/'check.json'],'用户授权，Codex 核对')
  c.gate(ep);shutil.copy2(drama/'production_checklist.json',loc/'ready.json')
 assert sha(loc/'ready.json')==sha(drama/'production_checklist.json')
 shoot.work=loc;shoot.groups=order;shoot.pack=pack6;shoot.auth=auth;shoot.scope=read(loc/'scope.json')
 for k in order:
  if not shoot.ledger(k).exists():shoot.guard(k)
 if 'submit'in sys.argv:shoot.main(order)
if __name__=='__main__':run()
