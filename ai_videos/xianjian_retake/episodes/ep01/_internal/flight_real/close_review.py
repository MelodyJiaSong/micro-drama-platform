from present import *
c=ProductionChecklist()
r=read(t/'ready.json');first=read(z/'ready.json')
pkg=release/'_internal'
proof=read(pkg/'verified.json');delivery=read(pkg/'delivery.json')
assert proof['video']==read(pkg/'qc.json')['sha']==read(pkg/'speechcheck.json')['movie']==delivery['sha256']==sha(movie)==sha(release/movie.name)
assert read(pkg/'webcheck.json')['errors']==[] and len(read(pkg/'webcheck.json')['points'])==46 and proof['reviewStills']==46 and proof['scenePacks']==32
audit=root/delivery['additional_review']
view=read(audit)
assert '无阻断性必修'in view['conclusion'] and view['source']==sha(root/view['evidence'])
assert proof['video']in read(root/view['evidence'])['question']
deltaInputs={rel(reg),rel(tape/'audio_preview.json'),rel(ep/'previews/abyss_review_s1_s6/audio_preview.json')}
assert set(proof['inputsChanged'])==deltaInputs
for f,h in r['inputs'].items():
 if f not in deltaInputs:assert sha(root/f)==h,f
for name in ['abyss_review_s1','abyss_review_s1_s6']:
 f=ep/'previews'/name/'audio_preview.json'
 original=snap(f)
 assert sha(original)==r['inputs'][rel(f)]and read(original)['cues']==read(f)['cues']and read(f)['audio']==read(original)['audio']
p=read(reg)
for f in ['assets','allowed']:assert all(p[f][k]==v for k,v in read(t/'first_reference_use.json')[f].items())
prev=r['source_snapshot'];now=c.snapshot(drama)
assert {k for k in set(now)|set(prev)if prev.get(k)!=now.get(k)}=={rel(f)for f in [bp,oldstop.with_suffix('.md'),oldframe.with_suffix('.md'),drama/'README.md',white/'开场动作与实拍.md']}
for path in [z,t]:
 for k in read(path/'scope.json')['primary']:
  item=read(path/'ledger'/(k+'.json'))
  assert item['status']=='stored'and sha(root/item['path'])==item['sha']and item['prompt']==read(path/'scope.json')['packs'][k]['prompt']
assert c.load(drama)==r
files=[z/'ready.json',z/'scope.json',t/'ready.json',z/'record.json',z/'final.json',bp,cc,nav,audit,pkg/'delivery.json',pkg/'verified.json',pkg/'webcheck.json',pkg/'speechcheck.json',pkg/'qc.json',pkg/'edl.json',z/'ui_verified.json',z/'offline/results.json',main]
c.bind(drama,list(dict.fromkeys(list(r['inputs'])+[rel(f)for f in files])))
notes={'vision':'回看逍遥伸手够不到剑的喜感与理衣、父母、下楼这几个情感转折。','story':'追兵在后出手，天坑避险，人剑分离。卧房掀盖只有一根杆。','dialogue':'38 条字幕，远程核对。保留原用字的三处语气、儿化差异有据。催促用上一版 L4 的“还得我”。','audience':'独立观众看连续抽帧及字幕，认为无妨碍交审的必修，指出第二击空间交代与洞壁棱角。未代替导演听审。','truth':'核实 G001 卧房与 G065 独杆。床尾暗扣为剧版设计。','filming':'第一场 25 镜，32 个资料包，剪辑有 46 个定位点。开场两镜沿用获准动作和机位，已对比补拍版。','assets':'剧照全部标记仅供审看；参考包独立。核对投递视频、剑、衣服、各声样及密道。','audio':'已核对整集听审指纹和前后对白。核对实机与已生成音乐，响度 -16.7 LUFS。','release':'只记录本次已完成的七条 S1 正式生成。授权、两轮提交快照和回执逐项对应。未批准新增任务、未来重拍、锁片或公开发行。'}
for k,note in notes.items():
 ev=list(dict.fromkeys([*r['items'][k]['evidence'],rel(pkg/'verified.json'),rel(pkg/'delivery.json'),rel(audit),rel(pkg/'qc.json'),rel(z/'ready.json'),rel(t/'ready.json')]))
 c.complete(drama,k,ev,'本次出片复核 · '+('独立审稿 '+view['thread'] if k=='audience' else 'Codex'),note)
c.gate(ep);shutil.copy2(drama/'production_checklist.json',z/'delivered.json')
print('已复核本轮交审版本',stamp())
