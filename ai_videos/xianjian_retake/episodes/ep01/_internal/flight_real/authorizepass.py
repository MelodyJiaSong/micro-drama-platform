from natview import *
nat=t
from tools import reference_use
confirmation=old/'confirmation.json';pr=read(confirmation)
aud=work/(scopeid+'.json')
review=ep/'previews/abyss_review_s1/audio_preview.json'
ss=ep/'previews/abyss_review_s1_s6/audio_preview.json'
motion=read(nat/'videos.json')
assert sha(white/'A.mp4')==motion['approved']['A']['source'] and sha(white/'B.mp4')==motion['approved']['B']['source']
assert [a['sha256']for a in read(z/'approval.json')['material']]==[motion['approved']['A']['source'],motion['approved']['B']['source']]
assert len(read(review)['cues'])==38 and read(review)['cues']==read(ss)['cues'][:38] and sha(root/pr['review']['path'])==pr['review']['sha256']
assert next(x for x in read(z/'models.json')['models']if x['id']=='jimeng_video')['available']
assert not shot_take.filming_checks(ep,selected)
assert shot_take.stage_resolution(shot_pack.es.settings(drama).get('prompt',{}),'final')=='720p'
rec={};vids=[]
bound=[ep/'story.json',ep/'filming.json',ep/'prompts.json',z/'board.json',reg,z/'motion.jpg',z/'refs.jpg',z/'approval.json',nat/'videos.json',nat/'real_motion.jpg',z/'linen.png',z/'proxy_pass.py',z/'models.json',review,ss,root/read(ss)['audio'],root/read(review)['audio'],white/'A.mp4',white/'B.mp4',confirmation,aud]
for j in s1list['groups']+s1list['shots']:
 k=j['id'];p=pack(k);m=read(p/'manifest.json');t=(p/'prompt.txt').read_text('utf8')
 assert shot_pack.state(p,j)=='ok' and t.strip()==shot_pack.filled(j['text'],j['refs']).strip()
 assert not reference_use.inspect_pack(root,ep,p,m)
 assert not any(term in t for term in ('铜钮','铁箍里','木梯','销脚','梯口','红剑柄','朱柄','红柄','铁销')),(k,t[-220:])
 duration=int(t.splitlines()[1][3:-1])
 assert 4<=duration<=30
 if k not in selected:continue
 for r in m['refs']:
  assert sha(root/r['src'])==sha(p/r['file'])==r['sha256']
  assert all(f not in r['src'] for f in ['_internal/pin/','_internal/recess/','p26_梦中飞剑.png'])
  if r['kind']=='audio':assert r['sha256']==pr['voice_samples'][r['key'][1]]['sha256']
  if r['key'].startswith('c1B_'):assert r['src'].endswith('eye_review/X48B.png')
  if r['kind']=='video':
   assert k.endswith(('g1','g3'))
   assert sha(p/r['upload'])==r['sha256']
   vids.append(r['sha256'])
 bound.extend([p/'prompt.txt',p/'manifest.json']+[p/r['upload']for r in m['refs']]+[root/r['src']for r in m['refs']])
 rec[k]=dict(prompt=m['prompt_sha256'],manifest=sha(p/'manifest.json'),uploads=[sha(p/r['upload'])for r in m['refs']],duration=duration)
assert vids==motion['hashes'] and set(rec)==set(selected)
print('packs OK',[(k,r['duration'])for k,r in rec.items()],flush=True)
rc=read(aud);q=read(root/rc['evidence'])
assert '通过' in rc['conclusion'] and '不通过' not in rc['conclusion'] and '无必改'in rc['conclusion'],rc['conclusion']
assert q['question']==query2()and rc['source']==sha(root/rc['evidence'])
for a,h in q['refs'].items():assert sha(root/a)==h
bound.append(root/rc['evidence'])
assert len(vids)==3 and motion['frames']==[244,224,359]
save(nat/'scope.json',dict(authorization=auth,primary=selected,settings=pr['render_options'],packs=rec,only='S1 开场两镜，第一轮出现衣摆硬条、岩片和树冠复制，保持动作和机位不变，仅修实拍质感。',motion=motion,source=pr['media_source'],voice=pr['voice_samples'],previous_review=pr['review']))
c=ProductionChecklist()
if c.load(drama)['inputs'].get(rel(nat/'scope.json'))!=sha(nat/'scope.json'):
 c.bind(drama,list(dict.fromkeys([rel(nat/'scope.json')]+[rel(f)for f in bound])))
def mark(k,note,files,by='Codex · 开场与地道修订'):
 if c.load(drama)['items'][k]['status']=='pending':c.complete(drama,k,[rel(f)for f in files],by,note)
mark('vision','梦里够不到剑柄的滑稽留到最后，醒来保留贴近婶婶和家人的表演。',[drama/'README.md',z/'board.json'])
mark('story','追兵断路，洞中连避后斜擦，人被甩出，醒后按床沿，欲从暗口溜走却被叫住。',[ep/'木头剑.md',aud])
mark('dialogue','沿用原对白，S1 的 38 句与整集预览对应。楼下声只作画外音。',[ss,review,aud])
mark('audience','独立审查本次两条拍摄稿、白模抽样和素材，详见审稿意见。',[aud,root/rc['evidence']],'独立 Codex '+rc['thread'])
mark('truth','用户提供游戏源素材并允许内部改编。G001 确认暗口，G065 核对独杆。内扣和侧壁构造属于剧版。',[confirmation,drama/'0_research/game_capture/_internal/G065/r01/pole_3100.png',z/'refs.jpg'])
mark('filming','用户确认的动作、机位、帧数均沿用。此次对模型隐藏误读为实物的辅助衣摆和树冠，非用户复审。仅修正两条实拍。',[nat/'real_motion.jpg',nat/'videos.json',z/'board.json',z/'approval.json'])
mark('assets','X48 B、老妆、青穗实物道具和天坑空景。原声样含 L4。上传目录无真人分镜、旧梯子或旧剑图。',[nat/'scope.json',z/'refs.jpg',confirmation])
mark('audio','已核对整集既有听审证据和文件指纹，保留同版对白及选定的男女声样。白模为无声动作引导。',[confirmation,root/pr['review']['path'],review,ss,z/'approval.json'],'沿用用户整集听审及本次出片确认')
mark('release','用户明确批准这版白模并指示直接提交，本轮仅补拍 S1 梦境两镜，720p 正式条。',[z/'approval.json',nat/'scope.json',confirmation,aud],'用户明确授权，Codex 核对')
c.gate(ep);shutil.copy2(drama/'production_checklist.json',nat/'ready.json')
print('ready',stamp())

