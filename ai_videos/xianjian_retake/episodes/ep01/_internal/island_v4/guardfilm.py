from guardstage import *
def gate():
 report=review()
 auth=read(L/'approval.json');assert auth['authorization']==auth5 and auth['edition']==sha(root/read(N/'preview.json')['video'])
 keys=read(L/'synced.json')['ok']
 assert keys==order+read(L/'scope_change.json')['shots']
 assert sha(W/'staging.json')==auth['staging']
 assert not shot_take.filming_checks(ep,order),shot_take.filming_checks(ep,order)
 assert shot_take.stage_resolution(shot_pack.es.settings(drama).get('prompt',{}),'final')=='720p'
 assert read(L/'conform.json')['new']==doc
 files=[fi,pp,sb,reg,ep/'story.json',drama/'README.md',I/'listen.json',W/'staging.json',W/'browser.json',W/'movement.json',W/'editor.jpg',W/'guards.jpg',N/'preview.json',N/'audio_preview.json',root/read(N/'preview.json')['video'],root/report['evidence'],loc/'assets.jpg']+[L/(n+'.json')for n in ['proposal','brief','approval','synced','models','scope_change','conform','check']]
 heard=read(I/'listen.json');s=root/heard['source'];au=root/read(s)['audio']
 assert heard['approved']and heard['sheet']==sha(s)and heard['audio']==sha(au)
 files.extend([s,au])
 packs={}
 for k in order:
  p=pack6(k);shot,sd=shot_take.shot_info(ep,k);assert sd==p.parent and shot_pack.state(p,shot)=='ok'
  m=read(p/'manifest.json')
  assert not reference_use.inspect_pack(root,ep,p,m)
  assert (p/'prompt.txt').read_text('utf-8-sig').strip()==doc[k]['prompt'].strip()
  files.extend([p/'manifest.json',p/'prompt.txt'])
  for r in m['refs']:
   f=root/r['src'];assert sha(f)==sha(p/r['file'])==r['sha256']
   files.extend([f,p/r['upload']])
  assert [r['kind']for r in m['refs']]==['image']*6+['video'] and sha(p/m['refs'][-1]['upload'])==auth['clips'][k]
  packs[k]=dict(manifest=sha(p/'manifest.json'),duration=shot['duration'],uploads=[sha(p/r['upload'])for r in m['refs']],prompt=m['prompt_sha256'])
 save(L/'scope.json',dict(authorization=auth5,packs=packs,viewer=report['thread'],episode='第三集 S32–33 四段正片，使用确认过的白模，720p 16:9，每段一次。'))
 c=ProductionChecklist()
 assert sha(drama/'production_checklist.json')==sha(prior/'production_checklist.json') or (L/'binding.json').exists()
 save(L/'binding.json',dict(bound=list(dict.fromkeys(rel(f) for f in files+[L/'scope.json']))))
 c.bind(drama,read(L/'binding.json')['bound'])
 def mark(k,n,files,by='Codex · 第三集林战'):
  c.complete(drama,k,[rel(f)for f in files],by,n)
 mark('vision','为救婶独闯陌生密林，让观众在新手的慌张中看见他舍不得家、硬着头皮向前走。',[drama/'README.md',L/'brief.json'])
 mark('story','独行、识破双妖、临敌挡扑、风压失衡、斩根、循水入阵。只借树一次。',[ep/'story.json',N/'preview.json',L/'conform.json'])
 mark('dialogue','四段没有口播，惊疑到拼命的心声走后期。有声版前后均有喘息。',[N/'audio_preview.json',W/'staging.json'])
 mark('audience','独立观众复核通过，按其要求统一刀路及刀锋。',[L/'conform.json',L/'check.json',root/report['evidence']],'独立 Codex '+report['thread'])
 mark('truth','横刀六次，风咒来自叶甲，受击一次，风停后仅一扑一鞭，前后身位相接。',[W/'movement.json',L/'top.jpg',L/'conform.json'])
 mark('filming','四段白模的主视角、轴线、步伐和节奏按照已确认镜头编排。叶妖由扑袭转为放风，挥刀斩主根。',[fi,sb,L/'scope.json'])
 mark('assets','各一条白模和六张场地、定妆及道具图。核实无真人分镜、效果视频、俯视、心声或混音上传。',[loc/'assets.jpg',L/'synced.json',reg,L/'scope.json'])
 mark('audio','第三集整集有声版已听审。动作段无现场对白。导演看过新版试配说明后明确出片。',[I/'listen.json',s,N/'audio_preview.json',L/'approval.json'],'用户听审记录与本轮授权')
 mark('release','用户确认 6b2303c9d74d 版。只拍四组，其余使用已有镜头，剪后交审。',[L/'approval.json',L/'scope.json'],'用户授权，Codex 核对')
 c.gate(ep);shutil.copy2(drama/'production_checklist.json',L/'ready.json')
if __name__=='__main__':
 if not(L/'ready.json').exists():gate()
 assert sha(L/'ready.json')==sha(drama/'production_checklist.json')
 shoot.work=L;shoot.groups=order;shoot.pack=pack6;shoot.auth=auth5;shoot.scope=read(L/'scope.json')
 for k in order:
  if not shoot.ledger(k).exists():shoot.guard(k)
 print(stamp(),'checked',order,flush=True)
 if 'submit'in sys.argv:shoot.main(order)

