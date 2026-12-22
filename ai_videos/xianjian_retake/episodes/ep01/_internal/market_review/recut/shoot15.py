from river11 import *
auth='你自己review一下剪辑的结果，感觉每个镜头的衔接顺畅吗？ 还有音乐连贯吗，有你觉得不对的就修正，还有把第二集还没有出片的出片，然后完整剪辑第二集给我看'
run11=rd/'r15'
keys=read(run11/'keys.json')
assert keys==['ep1_s18_g1','ep1_s18_g2','ep1_s18_g3','ep1_s22_g1']
def package(verify=False):
 c=ProductionChecklist();pre=read(run11/'cold.json');v=pre['report']
 assert v['conclusion'].lstrip('*').startswith('通过') and v['source']==sha(root/v['evidence'])
 proof=read(root/v['evidence'])
 assert hashlib.sha256(proof['question'].encode()).hexdigest()[:12]==pre['brief']
 for f,h in proof['refs'].items():assert h==sha(root/f)
 assert not shot_take.filming_checks(ep,keys) and shot_take.stage_resolution(shot_pack.es.settings(drama).get('prompt',{}),'final')=='720p'
 materials=[run11/'cold.json',run11/'timeline.json',run11/'models.json',root/v['evidence'],ep/'story.json',ep/'filming.json',pp,reg,run11/'keys.json',rd/'mix14/edit.json',rd/'mix14/screen.json',run11/'models15.json',run11/'recovery.json',*[root/f for f in pre['images']]]
 packs={}
 for k in keys:
  p=pack6(k);m=read(p/'manifest.json');job,sd=shot_take.shot_info(ep,k)
  assert p.parent==sd and sha(p/'manifest.json')==pre['packs'][k] and shot_pack.state(p,job)=='ok' and not reference_use.inspect_pack(root,ep,p,m)
  assert (p/'prompt.txt').read_text('utf8').strip()==shot_pack.filled(job['text'],job['refs']).strip()
  for x in m['refs']:
   assert sha(p/x['file'])==sha(root/x['src'])==x['sha256'] and x['sha256'] not in read(reg)['review']
   assert x['kind']in ('image','audio')
   materials.extend([root/x['src'],p/x['upload']])
  materials.extend([p/'manifest.json',p/'prompt.txt'])
  packs[k]=dict(manifest=pre['packs'][k],duration=job['duration'],uploads=[sha(p/r['upload'])for r in m['refs']],prompt=m['prompt_sha256'])
  print(k,job['duration'],len(m['refs']),'ok',flush=True)
 assert all(p.is_file()for p in materials)
 if verify:return
 listen=read(run11/'listen.json')
 assert listen['approved']and listen['reply'].strip() and listen['authorization']==auth
 pg=root/listen['source'];au=root/read(pg)['video']
 assert pg.parent.name in ['ep02_river_cut','ep02_river_mix'] and listen['sheet']==sha(pg) and listen['audio']==sha(au)==read(pg)['sha256']
 materials.extend([pg,au,run11/'listen.json'])
 save(run11/'scope.json',dict(authorization=auth,review=sha(run11/'cold.json'),only='EP02 码头问虾和香兰报急，16镜合为4组，720p，16:9。',packs=packs,primary=keys))
 materials.append(run11/'scope.json')
 for p in (drama/'production_checklist.json',drama/'production_checklist.md'):back6(run11,p)
 c.bind(drama,list(dict.fromkeys(map(rel,materials))))
 def mark(k,why,files,by='Codex · EP02 码头与报急'):
  c.complete(drama,k,[rel(f)for f in files],by,why)
 ev=[run11/'cold.json',root/v['evidence']]
 mark('vision','少年随口夸口愿意求药，消息传来，夸口变成了必须兑现的承诺。',[drama/'README.md',*ev])
 mark('story','先巡鱼市再到码头问虾，听完船家争执后上岸遇香兰。',ev)
 mark('dialogue','使用本版听审对白。问虾一句已明示在对白预览中仅有字幕，正式镜头内由演员开口。',[pg,run11/'listen.json',*ev])
 mark('audience','当集对白、补拍稿和实传图片经独立观众审查。',ev,'独立 Codex '+v['thread'])
 mark('truth','与人物和码头原场景相符，两位船家的说法源自各自经历。',[run11/'scope.json',reg])
 mark('filming','强调三人位置、上岸走位、急讯先后和奔回客栈。',[run11/'timeline.json',*ev])
 mark('assets','逐组核对定妆、空间和声音。审阅分镜不上传。',[run11/'scope.json',*ev])
 mark('audio','用户已确认本次新增两场听审，问虾用字幕告知。',[run11/'listen.json',pg,au],'用户听审记录')
 mark('release','仅提交码头与报急四组，每组一条。',[run11/'scope.json',*ev])
 c.gate(ep);shutil.copy2(drama/'production_checklist.json',run11/'ready.json')
if __name__=='__main__':
 if sys.argv[1:]!=['submit']:package(True);sys.exit()
 if not (run11/'ready.json').exists():package()
 assert sha(run11/'ready.json')==sha(drama/'production_checklist.json')
 shoot.work=run11;shoot.groups=keys;shoot.pack=pack6;shoot.auth=auth;shoot.scope=read(run11/'scope.json')
 for k in keys:
  if not shoot.ledger(k).exists():shoot.guard(k)
 shoot.main(keys)
