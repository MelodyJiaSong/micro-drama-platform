from groveprep import *
auth2=read(res/'grant.json')['authorization']
def gate():
 cold=accept(loc);dock=accept(res)
 assert read(loc/'grant.json')['authorization']==auth and read(res/'grant.json')['before']==sha(ep/'previews/ep02_crossing/preview.json')
 assert read(loc/'synced.json')['ok']==order+read(loc/'affected.json')['shots']
 assert all(any(x['id']=='jimeng_video' and x['available'] for x in read(s/'models.json')['models'])for s in [loc,res])
 assert not shot_take.filming_checks(ep,order)
 assert shot_take.stage_resolution(shot_pack.es.settings(drama).get('prompt',{}),'final')=='720p'
 bound=[loc/'affected.json',loc/'synced.json',reg,mf,sb,pp,fi,ep/'story.json',preview/'preview.json',preview/'audio_preview.json',root/spoken['audio']]
 for d in [loc,res]:
  bound.extend(d/f for f in ['proposal.json','check.json','grant.json','brief.json','models.json','assets.jpg'])
  bound.append(root/read(d/'check.json')['evidence'])
 for f in [I/'listen.json',ep/'_internal/market_720/listen.json']:
  g=read(f);s=root/g['source']
  assert g['approved'] and g['reply'] and g['sheet']==sha(s) and g['audio']==sha(root/read(s)['audio'])
  bound.extend([f,s,root/read(s)['audio']])
 packs={}
 for k in order:
  p=pack6(k);m=read(p/'manifest.json');shot,folder=shot_take.shot_info(ep,k)
  assert p.parent==folder and shot_pack.state(p,shot)=='ok' and not reference_use.inspect_pack(root,ep,p,m)
  assert (p/'prompt.txt').read_text('utf-8-sig').strip()==(doc.get(k)or rescue[k])['prompt'].strip()
  assert '白模'not in shot['text'] and '救人如救火' not in shot['text'] and 4<=shot['duration']<=30
  for r in m['refs']:
   assert r['kind'] in ('audio','image') and sha(p/r['file'])==sha(root/r['src'])==r['sha256']
   bound.extend([root/r['src'],p/r['upload']])
  bound.extend([p/'manifest.json',p/'prompt.txt'])
  packs[k]=dict(manifest=sha(p/'manifest.json'),prompt=m['prompt_sha256'],uploads=[sha(p/r['upload'])for r in m['refs']],duration=shot['duration'])
 save(loc/'scope.json',dict(authorization=auth,secondAuthorization=auth2,packs=packs,previous=read(I/'listen.json'),episode='第三集林战13组，另第二集渡口求助对白1组',credits='一组一条 720p',review=[sha(d/'check.json')for d in [loc,res]]))
 assert sha(drama/'production_checklist.json')==sha(prior/'production_checklist.json')or (loc/'binding.json').exists()
 c=ProductionChecklist()
 save(loc/'binding.json',dict(bound=list(dict.fromkeys(rel(f)for f in bound+[loc/'scope.json']))))
 c.bind(drama,read(loc/'binding.json')['bound'])
 def mark(k,n,files,by='Codex · 乘船登岸和林战'):
  c.complete(drama,k,[rel(f)for f in files],by,n)
 both=[loc/'proposal.json',res/'proposal.json']
 mark('vision','先看懂青年为何冒险求船，再随着他在岛上从惶恐到找到破绽。',[drama/'README.md',*both])
 mark('story','已有救婶目标，登岸见异状，初战失手，两种叶妖不同的攻法，留在石堤断头。',[ep/'story.json',*both])
 mark('dialogue','船家先听求药目的才回应。船上张四提醒即将抵达，岸边闻叮嘱才答。林中心声只做后期，预览新增台词部分为字幕。',both+[preview/'audio_preview.json'])
 mark('audience','两个独立场次分别由一位独立观众审核最后一版拍摄稿和资产。',[loc/'check.json',res/'check.json',root/cold['evidence'],root/dock['evidence']],'独立 Codex 林战 '+cold['thread']+'；码头 '+dock['thread'])
 mark('truth','叶妖一扑一跃，再到藤袭、风咒，主角未学法术，腰刀长度与包袱不能变化。',[loc/'assets.jpg',loc/'affected.json',mf])
 mark('filming','78镜覆盖登岸至堤头。卡刀、退出、抓树起身、断枝卡甲有明确动作。第二集只补求助与拒绝。',[fi,sb,loc/'scope.json'])
 mark('assets','从15种预览素材中拿掉三张可能误导堤头空间的空景，使用12种独立原件，与预览拟上传文件逐一比对。拒绝真人分镜、白模、旧片与预制风效。',[loc/'scope.json',mf,reg,loc/'synced.json'])
 mark('audio','第二、三集整集均已听审并明确获准。本轮用户看到心声等缺音说明后明确要求开始拍摄；新求船对白由用户指定，本轮并无单独的新录音听审记录。',[I/'listen.json',ep/'_internal/market_720/listen.json',preview/'audio_preview.json',loc/'grant.json',res/'grant.json'],'既有整集听审和最新修订指令')
 mark('release','第三集仅林战及其前后引入、堤头，第二集只补求助，一组各一次。',[loc/'grant.json',res/'grant.json',loc/'scope.json'],'用户授权，Codex 核验')
 c.gate(ep);shutil.copy2(drama/'production_checklist.json',loc/'ready.json')
def run():
 if 'submit' in sys.argv and (I/'reed1/decision.json').exists():raise RuntimeError('此轮林战已结束，导演要求另审白模。原授权不可续拍。')
 if not (loc/'ready.json').exists():gate()
 assert sha(loc/'ready.json')==sha(drama/'production_checklist.json')
 shoot.work=loc;shoot.groups=order;shoot.pack=pack6;shoot.auth=auth+'另有单独授权的第二集求助。'+auth2;shoot.scope=read(loc/'scope.json')
 for k in order:
  if not shoot.ledger(k).exists():shoot.guard(k)
 if 'submit'in sys.argv:
  queue=[order[0],order[1],order[5],order[-1],*order[2:5],*order[6:-1]]
  assert set(queue)==set(order)and len(queue)==len(order)
  shoot.main(queue)
if __name__=='__main__':run()
