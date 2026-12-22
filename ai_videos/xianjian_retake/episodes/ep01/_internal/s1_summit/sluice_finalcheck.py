from sluice_views import *
from tools import reference_use
pkg=ep/'previews/s1_abyss_cut/_internal'
movie=pkg.parent/'s1_abyss_cut.mp4';digest=sha(movie)
assert read(pkg/'webcheck.json')['video_sha256']==read(pkg/'qc.json')['sha']==read(pkg/'speechcheck.json')['movie']==digest
viewer=work/('sluice_view_'+digest[:10]+'.json')
assert '无妨碍交导演审看的必修'in read(viewer)['conclusion']
before=read(out/'rider/ready.json')
c=ProductionChecklist();doc=c.load(drama)
assert doc==before or rel(viewer)in doc['inputs']
changed={x for x,k in before['source_snapshot'].items()if c.snapshot(drama).get(x)!=k} if False else set()
now=c.snapshot(drama);oldmap=before['source_snapshot']
changed={k for k in set(now)|set(oldmap)if now.get(k)!=oldmap.get(k)}
assert changed=={rel(bp),rel(drama/'README.md'),rel(oldstop.with_suffix('.md')),rel(oldframe.with_suffix('.md'))},changed
for f,h in before['inputs'].items():
 if f!=rel(reg):assert sha(root/f)==h,f
if not (out/'on_set_policy.json').exists():
 assert sha(reg)==before['inputs'][rel(reg)]
 shutil.copy2(reg,out/'on_set_policy.json')
for h,p in read(out/'review_stills.json')['review'].items():
 assert h==sha(root/p) and h not in policy['allowed']
 policy['review'][h]=p
if policy!=read(reg):save(reg,policy)
shots=read(bp)['scenes'][0]['shots'];prompts=read(pp)['content']['scenes'][0]
assert len(shots)==25
for j in prompts['groups']+prompts['shots']:
 p=pack(j['id']);man=read(p/'manifest.json')
 assert shot_pack.state(p,j)=='ok'and not reference_use.inspect_pack(root,ep,p,man)
for x in shots:
 for bundle in x['generationPacks']:
  expected=current(bundle['key'],bundle['kind'])
  assert expected==bundle
for i in read(reel/'audio_preview.json')['items']:
 for j in i['referencePacks']:
  for pic in j['images']:
   f=root/pic['path']
   assert f.is_file()and sha(f).startswith(f.stem)
   assert sha(f)not in policy['review']
assert read(out/'toggle.json')['errors']==[]and len(read(pkg/'webcheck.json')['points'])==47
audit=out/'postcheck.json'
save(audit,dict(sha=digest,s1_packs=33,s1_shots=25,chapters=47,original_scope=rel(out/'rider/ready.json'),changes=sorted(changed),old_inputs_rechecked=True,extra_review_frames=25,status='director review only',closed_at=stamp()))
proof=[bp,nav,cc,reel/'audio_preview.json',out/'review_stills.json',out/'offline/results.json',out/'toggle.json',pkg/'webcheck.json',pkg/'qc.json',pkg/'speechcheck.json',viewer,out/'rider/ready.json',out/'ready.json',audit]
c.bind(drama,list(dict.fromkeys(list(before['inputs'])+[rel(f)for f in proof])))
notes={'vision':'梦里没拔到剑，醒后仍帮着婶婶应客。','story':'追击、避石、受惊醒转及落锁，核对独立观众反馈。','dialogue':'沿用已审台词，核对 38 段字幕及转写。轻声、儿化与语气词有差异，已记录。','audience':'图文审稿与本次 720p 连续抽帧、字幕的独立审稿有据，非整片音频听审。无妨碍导演审看的必改。','truth':'提销、开板、盖平、落锁与深谷绕石为改编设计。','filming':'核对 25 镜、33 包及双版预览。25 张新剧照仅审看，均未进入上传图片。','assets':'五张新造型及道具、场景定型照，模型参考副本已核对。','audio':'本轮只换动作机位，沿用先前整集听审、L4 声样和音乐。','release':'限此前已授权的第一场修订，本次整理交审记录，不追加拍摄授权或锁片批准。'}
for key,note in notes.items():
 ev=list(dict.fromkeys([*before['items'][key]['evidence'],rel(audit),rel(viewer),rel(pkg/'qc.json')]))
 c.complete(drama,key,ev,'Codex 复核 · '+('独立审查 '+read(viewer)['thread']if key=='audience'else'第一场交审'),note)
c.gate(ep)
shutil.copy2(drama/'production_checklist.json',out/'checked.json')
print('PASS',stamp())

