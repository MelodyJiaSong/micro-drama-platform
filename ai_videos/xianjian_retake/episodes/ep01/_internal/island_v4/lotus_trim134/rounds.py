from timeline import *
sys.path.insert(0,str(Path.cwd()))
from tools import scene_review as sr
d=e.parents[1]
links=read(w/'links.json');sources=read(out/'sources.json')
def snapshot():
 ep=sr.Episode(d.name,e.name)
 return dict(binding=ep.binding,pending=[j['id']for j in ep.pending],scenes=[u.key[-1]for u in ep.related])
def material(n,role):
 z=sources[str(n)];g=ords[n]
 assert z['group']==g['id'] and sha(z['video'])==z['sha256'] and sha(g['promptPath'])==g['promptSha256']
 return dict(role=role,label=f"{g['id']} · {len(g['inputs'])} 份原始输入",model=s['seedance']['model'],spec=f"{g['seconds']} 秒 · 720p · 16:9",video=z['video'],prompt=g['promptPath'],refs=g['inputs'])
def record(c):
 return sr.Scene(d.name,e.name,c)
def version(m):
 return opts[m][2]
def removed(m):
 return read(w/m/'cut.json')['removedKeys']
def review(m):
 v=read(w/m/'verified.json');k=read(w/m/'cut.json')
 assert v['sha256']==k['cut']
 return f"134{m} · {v['sha256'][:12]}，保留 {v['allDecodedFramesMatched']} 帧，与 133 版对应画面逐帧相同。混音 {v['loudness']['LUFS']} LUFS。"
def issue(uid,c,anchor,problem,solution,removedKeys,materials,analysis,origin='review'):
 return dict(id=uid,origin=origin,shots=[f'{c}_{anchor}'],removedShots=removedKeys,problem=problem,solution=solution,state='noted',analysis=analysis,materials=materials)
a34=dict(cause='第 133 版从第一尊倒下转到柱脚莲蓬，取出种子、认出并收进包里，再回到水道。这 4 镜连同两句原声可整体移除，不影响辨认下一尊。',precheck='从拟拍清单和整集声画中一起查 S34 ST30、ST33、ST34、ST35 以及两句台词，检查后段有没有再用这件东西。',miss='原方案有意保留这段。上一轮只按材质统计，ST35 列入重拍，ST34 列为观察。用户本轮决定删整段。',prevention='此后按无莲子版本核对，移出 S34-G06-1、M030、M031，保留第一尊入水和下一目标。新批次逐项核对实际使用图像与完整音轨。',decision='沿用现有检查',rationale='这是本剧的剧情取舍。TC-0007 判断预览素材的用途，TC-0068 检查定位色块，两项都不能替代剧情复查。无需增加跨剧规则。',evidence='第 133 版 00:57.50 至 01:07.58，帧 1380 至 1621。原问题 XJ-EP01-S34-07、09 随删段退出本轮。下方保留的 ST26 是两版共同的定位点。',postcheck='删 242 帧及对应的两句声音。134A 仍演换叶，134B 直接望见第二尊。后续对白和镜头没有依赖这颗种子。未重拍、未锁片。',postEvidence=review('A')+review('B')+' 原有机位链及仅预览图不符合新生成要求，历史原件只供审看。')
primary=issue('lotus_seed_trim','s34','st26','去掉第一尊之后的莲子支线，减少重拍。','134A 从第一尊入水切到东岔换叶。删掉发现、摘取、认出及收起莲子的 4 镜，两句对白同步移除。原 17 镜降为 16 镜，按 15 条共 60 秒估约 1,200 积分。134B 的进一步取舍见 S35。',removed('A'),[material(26,'入水剪点'),material(27,'整组移除 · 发现和摘取'),material(29,'移除 · 认出'),material(30,'移除 · 收好'),material(31,'134A 接回的换叶镜头')],a34,'user')
def revise(uid,c,anchor,removedKeys,problem,solution,postcheck,postEvidence):
 prior=next(row for entry in record(c).rounds for row in entry['issues']if row['id']==uid)
 an=copy.deepcopy(prior['analysis']);an.update(postcheck=postcheck,postEvidence=postEvidence)
 return issue(uid,c,anchor,problem,solution,removedKeys,prior['materials'],an,prior['origin'])
pillar=revise('lotus_st35_pillar','s34','st26',['s34_st35'],'ST35 收包拉远时的悬空柱脚与带孔叶片。','随支线一起删掉，撤回此前保留收包动作和声音的建议。同一剪点用 ST26 定位。','两版均不含 M031 的 96 帧和该句原声。从主重拍预算减 1 条、4 秒、约 80 积分。',review('A')+review('B'))
palm=revise('lotus_st34_water','s34','st26',['s34_st34'],'ST34 掌心特写后的水面偏平。','134A 和 134B 均移除这 58 帧。原本只观察，没有另算重拍费用。定位在入水处。','两版均没有认出莲子的镜头和这句原声。',review('A')+review('B'))
cross=revise('lotus_st2_crossing','s35','st9',['s35_st2','s35_st8'],'ST2、ST8 岔口换叶的水面和叶片像模型。','134A 保留这 2 镜供对照。134B 再省掉 133 帧，让入水的飞沫接到逍遥站在褐叶上望见第二尊。ST9 是两版共同定位点。少 2 条、8 秒、约 160 积分。待用户审看。','134B 额外省去一次找路和一次换乘，保留第二尊的方向和随后的出锤。134A 中这两镜仍有原问题。','总计 14 镜、13 条、52 秒，按每秒 20 积分估约 1,040 积分。'+review('B'))
cross['materials']+=[material(26,'剪点前 · 第一尊落水'),material(33,'两版共用 · 对岸第二尊')]
entries={'s34':dict(title='EP3 试剪 134A · 去掉莲子支线',name='荷叶水阵',storyboard=version('A'),before=old.name,after=version('A'),issues=[primary,pillar,palm]),'s35':dict(title='EP3 试剪 134B · 水花直切第二尊',name='第二尊与第三尊',storyboard=version('B'),before=version('A'),after=version('B'),issues=[cross])}
receipt=dict(before=snapshot(),scenes={})
assert receipt['before']['scenes']==['s34','s35','s36','s37']
for c,entry in entries.items():
 st=record(c);file=w/(c+'.json');write(file,entry)
 n0={'s34':3,'s35':1}[c]
 if len(st.rounds)==n0:
  sp.run([sys.executable,'tools/scene_review.py','append',d.name,e.name,c,str(file)],check=True)
 st=record(c);cur=st.rounds[-1];assert len(st.rounds)==n0+1 and cur['title']==entry['title']
 assert cur['after']['sha256']==read(p/entry['after']/'preview.json')['sha256'] and cur['storyboard']['sha256']==read(p/entry['storyboard']/'audio_preview.json')['sha256']
 archive=e/'_internal/scene_reviews'/c/f'{n0+1:04}.json'
 receipt['scenes'][c]=dict(url='http://127.0.0.1:8766'+st.url,archive=archive.as_posix(),sha=sha(archive),codes=[st.codes[j['id']]for j in entry['issues']])
receipt['after']=snapshot();assert receipt['before']==receipt['after']
write(w/'scene-links.json',receipt);print(receipt['scenes'],len(receipt['after']['pending']))
