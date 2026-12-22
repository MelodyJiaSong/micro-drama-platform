from sluice_ready import *
from tools import reference_use
prior=old/'confirmation.json'
pr=read(prior)
aud=work/'sluice_side.json'
rc=read(aud)
assert '通过' in rc['conclusion'] and '无必改' in rc['conclusion'] and sha(root/rc['evidence'])==rc['source']
assert sha(root/pr['review']['path'])==pr['review']['sha256']
evidence=read(root/rc['evidence'])
assert evidence['refs'][rel(out/'refs.jpg')]==sha(out/'refs.jpg')
auth='你可以不用所有的镜头都重新生成，只把相关的修复，然后重新生成就好了'
ss=ep/'previews/storm_review_s1_s6/audio_preview.json'
board=out/'board.json'
assert read(review)['cues']==read(ss)['cues'][:38]and len(read(review)['cues'])==38
assert next(x for x in read(out/'models.json')['models']if x['id']=='jimeng_video')['available']
assert not shot_take.filming_checks(ep,groups)and shot_take.stage_resolution({},'final')=='720p'
rec={}
bound=[ss,review,root/read(ss)['audio'],root/read(review)['audio'],prior,board,ep/'filming.json',ep/'prompts.json',ep/'_internal/reference_use.json',out/'pickup.json',aud,root/rc['evidence'],out/'models.json',out/'refs.jpg']
for job in s1list['groups']+s1list['shots']:
 k=job['id'];p=pack(k);m=read(p/'manifest.json');t=(p/'prompt.txt').read_text(encoding='utf8')
 assert shot_pack.state(p,job)=='ok' and t.strip()==shot_pack.filled(job['text'],job['refs']).strip()
 assert not reference_use.inspect_pack(root,ep,p,m)
 duration=int(t.splitlines()[1][3:-1])
 assert 4<=duration<=30 and '比例：16:9'in t
 for r in m['refs']:
  assert sha(root/r['src'])==sha(p/r['file'])==r['sha256']
  if r['kind']=='audio':assert r['sha256']==pr['voice_samples'][r['key'][1]]['sha256']
  if r['key'].startswith('c1B_'):assert r['src'].endswith('eye_review/X48B.png')
 if k in groups+pick:
  assert t.strip()in evidence['question']
  bound.extend([p/'prompt.txt',p/'manifest.json']+[p/r['upload']for r in m['refs']]+[root/r['src']for r in m['refs']])
 rec[k]=dict(prompt=m['prompt_sha256'],manifest=sha(p/'manifest.json'),uploads=[sha(p/r['upload'])for r in m['refs']],duration=duration)
bt2=out/"rider";bt2.mkdir(exist_ok=True)
scope=bt2/"scope.json"
save(scope,dict(authorization=auth,primary=groups,settings=pr['render_options'],source=pr['media_source'],previous_review=pr['review'],current_preview=rel(review),voice=pr['voice_samples'],packs=rec,only='本轮只加拍 st25 新的双足御剑全景。新版试剪供本人内部审看。X48 B 选角及身形、S33 L4、鬼婆新造型。'))
c=ProductionChecklist()
if not (out/'before.json').exists():shutil.copy2(drama/'production_checklist.json',out/'before.json')
if c.load(drama)['inputs'].get(rel(scope))!=sha(scope):c.bind(drama,list(dict.fromkeys([rel(scope)]+[rel(f)for f in bound])))
def mark(key,note,proof,by='Codex · S1 石林版'):
 if c.load(drama)['items'][key]['status']=='pending':c.complete(drama,key,[rel(x)for x in proof],by,note)
mark('vision','只出第一场。拔剑两度落空逗人笑，回家吃饭与修床让人舍不得这个家。',[drama/'README.md',review])
mark('story','身后发招、空中连绕三险、擦壁卡剑，醒后拿玩笑哄婶婶，修床与搭巾收尾。',[aud,review,board])
mark('dialogue','核对 38 段。按本轮有声稿保留哎呀与拔剑前的惊呼，人物关系与对话意图未变。',[review,ss,aud])
mark('audience','独立观众审阅八段和五个补镜及参考。审稿意见见附件。',[aud,root/rc['evidence']],'独立 Codex '+rc['thread'])
mark('truth','游戏素材由用户提供并同意内部改编。新妖妆、飞越深峡与床脚铜钮锁门属于剧版。梦剑、木剑、锅铲各有归属。',[prior,review,out/'refs.jpg'])
mark('filming','老妆在后追击，空中连闪，末段意外斜擦。提销开门，关平落锁。33 包分离审看片。',[scope,board,out/'pickup.json'])
mark('assets','X48 B 与 S33 参考、L4 和男声均已核对。鬼婆只给定妆照。未带真人分镜。用户提供原始素材限内部改编。',[prior,scope,out/'refs.jpg'])
mark('audio','整集既有听审记录与原片指纹可核。当前单场与整集开头的 38 条对白一致。沿用已选声样，按本轮有声预览后用户指示出片。',[prior,root/pr['review']['path'],review,ss,scope],'用户此前确认整集，本轮确认 S1 出片')
mark('release','用户在最新预览后要求出片并剪辑给其审看。只做第一场，沿用 Seedance 2.5 正式条 720p 横屏。',[scope,aud,prior],'用户明确出片，Codex 核对')
c.gate(ep)
shutil.copy2(drama/'production_checklist.json',bt2/'ready.json')
print('ready',stamp())


import shoot
k='ep1_s1_st25'
shoot.work=bt2
shoot.auth=auth
shoot.scope=read(scope)
save(bt2/'pickup.json',{k:'两段出现手持剑飞行，本条用两只靴子的近景起幅改为脚踩剑身，保留深谷连闪。'})
shoot.main([k])
