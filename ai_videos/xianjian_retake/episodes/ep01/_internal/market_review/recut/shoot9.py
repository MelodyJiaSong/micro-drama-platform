from context9 import *
auth='按照你的发现修复吧，需要重新出片就出'
keys=read(rd/'keys.json')
def package():
 c=ProductionChecklist();pre=read(rd/'precheck.json');v=read(rd/'viewer.json')
 assert v['conclusion'].strip('*').startswith('通过') and v['source']==sha(root/v['evidence'])
 assert pre['brief'] in read(root/v['evidence'])['question']
 for z in [pre,read(root/v['evidence'])]:
  for f,h in z['refs'].items():assert h==sha(root/f)
 pg=out('s7-s16')/'audio_preview.json';au=root/read(pg)['audio'];listen=read(w7/'listen.json')
 assert listen['audio']==sha(au) and listen['sheet']==sha(pg) and listen['approved']
 assert not shot_take.filming_checks(ep,keys) and shot_take.stage_resolution(shot_pack.es.settings(drama).get('prompt',{}),'final')=='720p'
 materials=[rd/'precheck.json',rd/'inserts.json',rd/'models.json',rd/'viewer.json',root/v['evidence'],ep/'story.json',ep/'filming.json',pp,reg,rd/'keys.json',pg,au,w7/'listen.json',w7/'cut/edl.json',*[root/f for f in pre['images']]]
 packs={}
 for k in keys:
  p=pack6(k);m=read(p/'manifest.json');job,sd=shot_take.shot_info(ep,k)
  assert p.parent==sd and sha(p/'manifest.json')==pre['packs'][k] and shot_pack.state(p,job)=='ok' and not reference_use.inspect_pack(root,ep,p,m)
  assert (p/'prompt.txt').read_text('utf8').strip()==shot_pack.filled(job['text'],job['refs']).strip()
  for x in m['refs']:
   assert sha(p/x['file'])==sha(root/x['src'])==x['sha256'] and x['sha256'] not in read(reg)['review']
   assert x['kind']=='image'and x['key'].startswith(('bg','p21_'))
   materials.extend([root/x['src'],p/x['upload']])
  materials.extend([p/'manifest.json',p/'prompt.txt'])
  packs[k]=dict(manifest=pre['packs'][k],duration=job['duration'],uploads=[sha(p/r['upload'])for r in m['refs']],prompt=m['prompt_sha256'])
 save(rd/'scope.json',dict(authorization=auth,review=sha(rd/'precheck.json'),only='EP02 S7–16 原正片修订，七条无台词实景细节，720p，16:9',packs=packs,primary=keys))
 materials.append(rd/'scope.json')
 for p in (drama/'production_checklist.json',drama/'production_checklist.md'):back6(rd,p)
 c.bind(drama,list(dict.fromkeys(map(rel,materials))))
 def mark(k,why,files,by='Codex · EP02 补拍复核'):
  c.complete(drama,k,[rel(f)for f in files],by,why)
 ev=[rd/'precheck.json',rd/'viewer.json',root/v['evidence']]
 mark('vision','让观众跟着买虾的少年发现小虎的孝心，看见他对婶婶的挂念。',[drama/'README.md',rd/'precheck.json'])
 mark('story','去井边、听到仙丹、见到小虎、船家离岸、河边立誓，维持原有剧情。',ev)
 mark('dialogue','沿用听审台词和原声，补拍不引入说话者。',[pg,w7/'listen.json',*ev])
 mark('audience','本次完整台词和补拍稿、实传参考经独立审查。',ev,'独立 Codex '+v['thread'])
 mark('truth','剧目场景资产及实物参考，菜市场按斤称后才拎走。',[rd/'scope.json',reg])
 mark('filming','以井边脚步、跳绳、锄头、院外辣椒、渔船和秤盘等补动作与空间。',[rd/'inserts.json',*ev])
 mark('assets','逐张检查来源与同步。无人物、声样、故事板上传。',[rd/'scope.json',*ev])
 mark('audio','本批只有环境与动作音。对白沿用第二集用户听审版本。',[w7/'listen.json',pg,au],'用户听审记录')
 mark('release','用户授权审片问题返修，限本批七个无台词补镜，每镜一条。',[rd/'scope.json',*ev])
 c.gate(ep);shutil.copy2(drama/'production_checklist.json',rd/'ready.json')
if __name__=='__main__':
 if not (rd/'ready.json').exists():package()
 assert sha(rd/'ready.json')==sha(drama/'production_checklist.json')
 shoot.work=rd;shoot.groups=keys;shoot.pack=pack6;shoot.auth=auth;shoot.scope=read(rd/'scope.json')
 for k in keys:
  if not shoot.ledger(k).exists():shoot.guard(k)
 shoot.main(keys)
