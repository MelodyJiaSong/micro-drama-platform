from finals6 import *
confirmation=old720/'confirmation.json';pr=read(confirmation)
def ready(w):
 is1=w==w6;checkfile=w/'cold.json';cc0=read(checkfile);report=cc0['report'];evpath=root/report['evidence'];keys=read(w/'keys.json');js=promptmap()
 assert report['conclusion'].lstrip('*').startswith('通过') and sha(evpath)==report['source']
 for f,h in read(evpath)['refs'].items():assert sha(root/f)==h
 assert list(cc0['packs'])==keys and not shot_take.filming_checks(ep,keys)
 assert (keys==retakes if is1 else all(7<=int(x.split('_')[1][1:])<=16 for x in keys))
 assert shot_take.stage_resolution(shot_pack.es.settings(drama).get('prompt',{}),'final')=='720p'
 assert sha(root/pr['review']['path'])==pr['review']['sha256']
 pagepath=(src01 if is1 else out('s7-s16'))/'audio_preview.json'
 sound=root/read(pagepath)['audio']
 listen=[confirmation,root/pr['review']['path'],pagepath,sound]
 if not is1:
  agree=read(w/'listen.json');assert agree['approved'] and agree['audio']==sha(sound) and agree['sheet']==sha(pagepath)
  listen.extend([w/'listen.json',b/'review.json',b/'check5.json',b/'asr.json',b/'webchecked.json'])
 ev=[checkfile,evpath,*[root/t for t in cc0['images']]]
 bound=[*ev,*listen,ep/'story.json',ep/'filming.json',pp,bp,reg,w/'models.json',w/'keys.json',w/'scope.json']
 rec={};review=read(reg)['review'];voice={}
 for k in keys:
  j=js[k];p=pack6(k);m=read(p/'manifest.json')
  assert sha(p/'manifest.json')==cc0['packs'][k]and shot_pack.state(p,j)=='ok'
  assert not reference_use.inspect_pack(root,ep,p,m)
  assert 4<=j['duration']<=30 and not shot_pack.model_problems(j,'seedance2.5')
  assert (p/'prompt.txt').read_text('utf8').strip()==shot_pack.filled(j['text'],j['refs']).strip()
  for r in m['refs']:
   assert sha(root/r['src'])==sha(p/r['file'])==r['sha256']and r['sha256']not in review
   if r['kind']=='audio':
    if is1 or r['key'].split('_')[0] in ('c1','c2'):assert r['sha256']==pr['voice_samples'][r['key'][1]]['sha256'],r['key']
    voice[r['key']]=r['sha256']
   if r['key'].startswith('c1B_'):assert r['src'].endswith('eye_review/X48B.png')
  bound.extend([p/'prompt.txt',p/'manifest.json']+[p/r['upload']for r in m['refs']]+[root/r['src']for r in m['refs']])
  rec[k]=dict(prompt=m['prompt_sha256'],manifest=sha(p/'manifest.json'),uploads=[sha(p/r['upload'])for r in m['refs']],duration=j['duration'])
 label='第一集仅客房催菜、门前寻人两组，各限一次。保留已拍的其他段落。'if is1 else '第二集全部十场，从买虾到河埠许诺，720p。'
 save(w/'scope.json',dict(authorization=auth6,primary=keys,settings=pr['render_options'],packs=rec,only=label,source=pr['media_source'],voice=voice,previous_review=pr['review']))
 c=ProductionChecklist()
 if c.load(drama)['inputs'].get(rel(w/'scope.json'))!=sha(w/'scope.json'):c.bind(drama,list(dict.fromkeys([rel(f)for f in bound])))
 def mark(k,note,files,by='Codex · 连续性复核'):
  if c.load(drama)['items'][k]['status']=='pending':c.complete(drama,k,[rel(x)for x in files],by,note)
 mark('vision','让观众看见少年对婶婶的依恋，顺着他的目光走进余杭。',[drama/'README.md',bp])
 mark('story','屋里催菜，门外失约的错觉，邀约明晚见。'if is1 else '小事串起好奇、买虾与河口许诺。',[ep/'story.json',*ev])
 mark('dialogue','保留原对白和说话人，画外声跟人物动作分开。'if is1 else '逐句核对已听审的64条，三句回忆取自前场。',[*listen,*ev])
 mark('audience','独立图文审查通过。',ev,'独立 Codex '+report['thread'])
 mark('truth','剧目授权素材、余杭游戏记录和自制演员定妆。',[confirmation,w/'scope.json'])
 mark('filming',label+('房内不摇出，门口先拍背影望向空院、再反打堂内。'if is1 else '按场核对动作的先后、说话对象与视线及物件交接。'),[w/'scope.json',*ev])
 mark('assets','上传素材逐件核验原件、用途和指纹，分镜留在审看页。',[w/'scope.json',*ev])
 mark('audio','第一集听审延用，未改变对白和声音。'if is1 else '第二集有声预览，经用户听审。',listen,'用户听审记录')
 mark('release',label,[w/'scope.json',*listen,*ev],'用户授权，Codex 核对')
 c.gate(ep);shutil.copy2(drama/'production_checklist.json',w/'ready.json')
 print('ready',stamp(),flush=True)
def begin(w):
 keys=read(w/'keys.json')
 if not(w/'ready.json').is_file():ready(w)
 assert sha(w/'ready.json')==sha(drama/'production_checklist.json')
 shoot.work=w;shoot.groups=keys;shoot.pack=pack6;shoot.auth=auth6;shoot.scope=read(w/'scope.json')
 if w==w6:shot_take.UPLOAD_RETRIES=1
 for k in keys:
  if not shoot.ledger(k).exists():shoot.guard(k)
 shoot.main(keys)
if __name__=='__main__':begin({'1':w6,'2':w7}[sys.argv[1]])
