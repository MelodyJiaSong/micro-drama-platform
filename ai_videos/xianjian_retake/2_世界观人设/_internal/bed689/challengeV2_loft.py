"""Codex 独立会话作出输入，PAL98 执行原始按键。只接受移动数字，绝不执行其他输出。"""
import os,sys,re,datetime as dt,hashlib,json,tempfile,subprocess as sp,shutil
from pathlib import Path
from walk import run,w,g,p
root=Path.cwd().resolve()
sys.path.insert(0,str(root))
from tools import review_runtime
d=w.parents[2]
def load(q):return json.loads(q.read_bytes())
def sha(q):
 with q.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def log(q,data):q.write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
rev=sys.argv[1]
assert re.fullmatch(r'[a-z0-9_]{3,40}',rev)
source=w/rev
store=rev.startswith('store')
from pole import source as lower_save
ckpt=lower_save if store else g/'1.rpg'
location='yuhang.store' if store else 'yuhang.bed'
guest=next((n for n in ('sickbed','middle','west','kitchen','hall','loft','inn','lower','annex') if rev.startswith(n+'final')),None)
warmup=[];room_map=2
if guest:
 from scout690 import baseline
 adjacent={'inn':'apron','lower':'kitchen','annex':'hall'}.get(guest,guest)
 survey=load(w/'game'/('walkable_'+adjacent+'.json'))
 location='yuhang.'+guest;ckpt=(w.parents[2]/survey['checkpoint'] if guest=='inn' else baseline)
 assert sha(ckpt)==survey['sha']
 warmup,room_map=survey['warmup'],survey['map']
 roomnames=dict(sickbed='李大娘的卧房',middle='中客房',west='西客房',kitchen='厨房',hall='一楼大堂',loft='二楼回廊',inn='客栈门前与院子',lower='一层西端补景客房和相邻厨房',annex='一层梯后补景客房和相邻大堂')
review=root/'.audit/adhoc_agents'/dt.date.today().isoformat()/'room689/spawns'/rev
resuming='--continue' in sys.argv
dispatch=source/'delivery.json'
# Keep a completed or interrupted review on its original delivery protocol.
if not resuming and '--batch-images'in sys.argv:
 assert not dispatch.exists() and not review.exists()
 log(dispatch,dict(images=30,maxBytes=18600000,probeWithFinalViews=True,protocol=sha(Path(__file__)),nativeSession='--session-pipe' in sys.argv))
delivery=load(dispatch) if dispatch.is_file() else dict(images=7,maxBytes=5200000,probeWithFinalViews=False)
if dispatch.is_file() and delivery['protocol']!=sha(Path(__file__)):
 assert resuming and delivery['protocol']==sha(w/'challengeV2_700.py')
 binding=source/'clarification.json'
 change=dict(original=delivery['protocol'],continued=sha(Path(__file__)),reason='回廊和楼下大堂属于同一地图。允许先完成三扇门实操，然后按原三处异图位置条件判定。保留已有回答及按键，同一人继续。')
 if not binding.exists():log(binding,change)
 assert load(binding)==change
if resuming:
 review=next((root/'.audit/adhoc_agents').glob('*/room689/spawns/'+rev))
 assert not (review/'output.md').is_file()
else:review.mkdir(exist_ok=False,parents=True)
print(review,flush=True)
thread=None
channel=None
def turn(idx,text,imgs):
 global thread,channel
 here=review/str(idx)
 if resuming and (here/'output.md').exists():
  if load(here/'request.json').get('transport')=='codex-stdio':
   import innReviewer698
   sid,msgs=innReviewer698.verify(here,root)
   assert (here/'output.md').read_text('utf8').strip()==msgs[-1]
  else:
   ev=[json.loads(x) for x in (here/'events.jsonl').read_text('utf8').splitlines() if x.startswith('{')]
   assert any(x['type']=='turn.completed' for x in ev)
   sid=next(x['thread_id'] for x in ev if x['type']=='thread.started')
  assert not thread or thread==sid
  thread=sid
  assert all(sha(root/i['path'])==i['sha256'] for i in load(here/'request.json')['images'])
  return (here/'output.md').read_text('utf8').strip()
 here.mkdir()
 cmd=[review_runtime.executable('codex'),'--no-daemon','exec','--ignore-user-config','--skip-git-repo-check','--sandbox','read-only','--json','-C',str(t)]
 if thread:cmd.extend(['resume',thread])
 cmd.extend(['-o',str(here/'output.md')])
 for q in imgs:cmd.extend(['-i',str(q.resolve())])
 cmd.append('-')
 (here/'prompt.md').write_text(text,'utf8')
 with (review/'prompt.md').open('a',encoding='utf8') as f:f.write(f'\n## turn {idx}\n'+text+'\n')
 rec=dict(runtime='codex',thread=thread,created=dt.datetime.now().isoformat(),images=[dict(path=str(q.resolve().relative_to(root)),sha256=sha(q))for q in imgs],command=cmd)
 if (delivery.get('nativeSession')or (resuming and '--session-pipe'in sys.argv))and not '--exec-resume' in sys.argv:
  import innReviewer698
  if channel is None:channel=innReviewer698.Channel(cmd[0],t,review,thread)
  answer=channel.turn(here,rec,text,imgs,root)
  thread=channel.thread
  assert all(sha(root/i['path'])==i['sha256'] for i in rec['images'])
  print(idx,thread,answer[:136],flush=True)
  return answer
 log(here/'request.json',rec)
 with (here/'events.jsonl').open('wb') as out,(here/'stderr.txt').open('wb')as err:
  r=sp.run(cmd,input=text.encode('utf8'),cwd=t,stdout=out,stderr=err,timeout=2300)
 if r.returncode:raise RuntimeError((r.returncode,(here/'stderr.txt').read_text('utf8',errors='replace')[-500:]))
 ev=[json.loads(x) for x in (here/'events.jsonl').read_text('utf8').splitlines() if x.startswith('{')]
 sid=next(x['thread_id'] for x in ev if x['type']=='thread.started')
 assert not thread or thread==sid
 thread=sid
 assert any(x['type']=='turn.completed' for x in ev)
 assert all(sha(root/i['path'])==i['sha256'] for i in rec['images'])
 res=(here/'output.md').read_text('utf8').strip()
 print(idx,thread,res[:280],flush=True)
 return res
def play(index,raw):
 for attempt in range(7):
  a=re.search(r'^KEYS ([0123x ]+)$',raw,re.M)
  actions=a.group(1).split() if a else []
  if 4<=len(actions)<=12 and all(1<=len(z)<=10 for z in actions):break
  if attempt==6:raise ValueError('无法识别方向序列')
  if str(index).startswith('4') and attempt>=3:
   raw=turn(f'{index}_clarify_{attempt}','澄清本次验收范围。此前室内限制只适用前三轮，现已解除。本轮开始明确允许并需要从这个房间走到其他房间或室外，也可以从大堂通过通往后厨、客房等的内门。请在另一地图到达至少三个不同位置。由你自己选择路线，每组1到9步，给出单独一行 KEYS 及空格分隔的6至10组按键。',[]);continue
  raw=turn(f'{index}_keys_{attempt}','输入未执行。有些按键组不在规定格式或过长。每轮只有一次起点，组间连续走位并停下来取图，下一组从上一组所在位置接着走。例如 KEYS 222 222 333 111 00 2，表示先向右上 3 步，再向右上 3 步，再右下 3 步，再左上 3 步，再左下 2 步，最后右上 1 步。请按你的判断重写本轮 KEYS，空格分隔 6~10 组，每组 1 至 9 键。',[])
 path='blind_'+rev+'_'+str(index);folder=w/'game'/path
 if not(resuming and (folder/'walk.json').is_file()):
  assert not folder.exists()
  run(path,actions,checkpoint=ckpt,maps=(2,3,4,5) if str(index).startswith('4') else (room_map,),warmup=warmup)
 states=load(folder/'walk.json')
 if len(set((v['x'],v['y']) for v in states))<3:
  if len(str(index))>4:raise ValueError('未取得三处不同位置')
  comeback=turn(str(index)+'_back','这一路线连续遇阻，未到三个可辨别的新位置。请从起点换路，按 KEYS 约定输出。',[folder/q['frame']for q in states[:3]])
  return play(str(index)+'r',comeback)
 return '本轮实际返回按先后附图，编号/输入/所在地图/终点坐标为 '+str([(x['frame'][:2],x['seq'].strip('RG.\n'),x['map'],x['u'],x['v'])for x in states]),[folder/x['frame']for x in states]
def operate(idx,info,final_header='',final_images=None):
 import probe697
 room=location.split('.')[-1]
 ref=load(source/'bundle.json')
 v=load(source/'scope.json')['version']
 site='yuhang_after'if 'finalafter' in rev else 'yuhang'
 d=w/v;project=sha(d/(site+'_689.blend'))
 assert project in info
 rec=probe697.catalog(d,site,room)
 menu='。'.join(k+' '+probe697.ranges(v,k)for k,v in rec.items())
 text="""你可以直接操作这一个送审版 Blender 进行几何质疑。下列 PROBE 指令将重新打开实际的 .blend 文件，使用原始网格（不搬动物件）和独立的三角面求交，实测你指定的任意几段排演路线上的每个指定静姿。选最怀疑会碰撞或不接续的区间。每段按首、尾帧编号定位，可整段也可子段。可重复选择同一房间的不同区间。含 load 和 pan 的是端盘（分别指楼廊和灶间），stairs 是持盘梯段，loop 表示中客房双向、转身和椅背路线，branch 指院外延伸的巷道。各房和路线按下列目录编号。不要自行补造任何路线或数值。只回复一行 PROBE code:起号-末号 code:起号-末号 ……，2 到 10 组，每组选择表里同一代码的两个不同数字，前者较小，必须含本房间 """+room+'。英文小写代码和半角数字、冒号、短横线，空格分隔。可用区间：'+menu
 out=turn(idx,final_header+text,final_images or [])
 queries=probe697.parse(out,rec,room)
 for j in range(3):
  if queries:break
  idx+=1
  out=turn(idx,'命令未识别或区间越界。'+text,[])
  queries=probe697.parse(out,rec,room)
 if not queries:raise ValueError("实地复测指令未执行")
 req=source/'check_request.json';path=source/'blender.json'
 prompt=review/str(idx)/'output.md'
 selection=dict(instance=site,room=room,session=thread,project=project,queries=queries,command=out,issuedAt=str(idx),response=sha(prompt))
 if req.is_file():assert resuming and load(req)==selection
 else:log(req,selection)
 if not path.is_file():
  exe=Path(os.environ['PROGRAMFILES'])/'Blender Foundation/Blender 5.2/blender.exe'
  assert exe.is_file()
  with (source/'probe.log').open('wb')as logger:
   work=sp.run([str(exe),'--background','--factory-startup','--disable-autoexec','--threads','8','--python-exit-code','1','--python',str(w/'probe697.py'),'--',v,site,room,rev],stdout=logger,stderr=sp.STDOUT,timeout=2200)
  if work.returncode!=0:raise RuntimeError(('Blender实测失败',work.returncode))
 proof=load(path);assert proof['session']==thread and proof['request']==sha(req) and proof['project']==project
 assert [[r['route'],r['start'],r['end']]for r in proof['results']]==queries
 preview=[]
 for r in proof['results']:
  near=r['nearest']
  preview.append(dict(指令=[r['route'],r['start'],r['end']],姿数=r['count'],相交数=len(r['intersections']),相交示例=r['intersections'][:3],缺支撑=len(r['unsupported']),脚底采点数=r['standing'],鞋底到最高支撑面距离毫米=[round(t*1000,2)for t in r['sole']],起中末位置与两脚支撑=r['firstMiddleLast'],局部采样最近间隙=[round(near[0]*1000,2),*near[1:4]]if near else '超过量程'))
 intro=f"独立实测回执 {sha(path)}。你选择的命令已在新开的 Blender {proof['execution']} 执行，本次实际工程 {project}，纳入局部三角面 {proof['triangles']} 个。"+json.dumps(preview,ensure_ascii=False)+"。每组按顺序返回实测离散姿势，除交叠检查外，局部间隙是离地约16厘米以上（梯段36厘米）、每5个顶点取1个至最近陈设三角面的采样最小值，单位毫米，后接序号、部位、物件名。脚底为两脚分别相对各自最高支撑面的差，跨槛时靴尖先抬避高差。回执的坐标和逐脚支撑为米。允许据此独立质疑间隙、膝袖、承托和连接。只判断本次操作可证的范围，不能当成实际真人走完或连续受力。"
 return idx+1,intro

def bundle():
 return [(s,root/q)for s,q in load(source/'bundle.json')]
def audit():
 start='blind_'+rev+'_boot'
 if resuming and (w/'game'/start/'walk.json').exists():pass
 elif guest:run(start,warmup,checkpoint=ckpt,maps=(2,3,4,5))
 elif store:run(start,['22','2','222'],checkpoint=ckpt)
 else:
  inp=(g/'inputs.txt').read_text().splitlines()
  run(start,['\n'.join(inp[:26]),*inp[26:-2]],0)
 intro=w/'game'/start
 if not(resuming and (w/'game'/('blind_'+rev+'_start')/'walk.json').exists()):run('blind_'+rev+'_start',[],checkpoint=ckpt,warmup=warmup)
 door=w/'game'/('blind_'+rev+'_start')/'00.png'
 controls="""这是独立 Codex 视觉审查，你是本轮唯一的验收员。请在不读取创作者思路或上轮审查的条件下，主动证伪余杭客栈李逍遥卧室的场景还原。先由你自己玩 PAL98 游戏，建立独立判断，再揭示候选。只通过本会话图片和方向键接口操作。勿用 shell、其他工具或其他代理。你输入按键，由本机无界面的原游戏进程执行，下一条返回真实状态和截图。每一轮从同一个门口存档开始，数字 0 左下 (v+)、1 左上 (u-)、2 右上 (v-)、3 右下 (u+)。每一轮只有一次起点，组与组连续走，后一组从前一组落点接着走。每个字符串按各数字逐格走，末尾抓帧；被阻挡会停下或沿其他轴继续。仅在前三轮探索房内，第四轮起解除该范围限制，请根据届时指引验证不同房间之间的关系。请单独一行输出 KEYS 加空格后跟 6 至 10 组以空格隔开的方向数字，每组 1 至 9 个按键。不要加代码围栏。附一两句说明你要验证的疑点。"""
 if store:
  controls=controls.replace('余杭客栈李逍遥卧室','余杭客栈 G065 一楼柴房').replace('数字 0','入口坐标 (66,32)，地图 2，数字 0')
  controls+='第三轮会专门测试离房方式，前两轮分别验证左右两侧。第一轮请先探一侧。'
 if guest:controls=controls.replace('李逍遥卧室',roomnames[guest])+'第一轮请选择一个方向探访，然后根据落点规划其余方向。屋内人物只用于标示比例，不作为陈设。'
 if guest in ('lower','annex'):
  controls+='注意，这间客房为整楼补景，尚无独立实机入口证据。实机起点是'+('厨房' if guest=='lower' else '大堂')+'，只按实操核对相邻实景。不要把实机的空间当成补景客房，也不要以缺少虚构空间的游戏截图判定通过或退回。请独立核对补景的内外通行、五视图与工程、陈设与尺度、是否与已知的实机相邻区域抵触。'
 if rev.startswith('bedfinal04'):
  controls+='起点(60,-14)，你可以自由规划三次走动。请至少一次实测房间北侧和一段墙边物件，另一次核对南侧被遮挡的物件。请区分游戏中可见的器物与额外设计。'
 if guest=='inn':controls=controls.replace('屋内','庭院').replace('房间','院子')+'此处在户外，第四轮跨地图探查请选择返回客栈内。'
 a=turn(0,controls+'以下是从存档与进入房间的实机画面，最后一张为当前起点。给出第一轮按键。',[intro/f'{i:02}.png'for i in (list(range(len(warmup))) if guest else [0,1,2,3] if store else [0,7,16,24])]+[door])
 text,frames=play(1,a)
 b=turn(1,text+'。结合你实际看到的证据规划不同的第二条路线，验证另一侧、视线盲区或阻挡，不可复用第一条。按相同 KEYS 约定输出。',frames)
 text,frames=play(2,b)
 prompt='。再设计一次验证，专门寻找前两轮可能误解的物件、方位或比例，按相同 KEYS 约定输出。'
 if store:
  prompt='。第三轮从原起点出发，请自行设计分段按键，必须实测左侧物件的攀爬与出口。地图事件触发格 (65,20)，可从 (66,20) 向左上踏入，传送发生后最后一组单独输入小写 x 进行交互。遵守 KEYS 格式，x 只能是最后一组。'
 c=turn(2,text+prompt,frames)
 text,frames=play(3,c)
 if store:
  states=load(w/'game'/('blind_'+rev+'_3')/'walk.json')
  if not any(v['u']==59 and v['v']==18 for v in states) or not any(v['u']==60 and v['v']==-24 for v in states):
   more=turn('2x',text+'。实测未完成进房。请检验走法并重新分段直抵交互点。提示，存档 (66,32) 出发，在 u=66 沿 v 减方向连续走 12 步，抵达 v=20，再向 1 走一步，末尾独立一组 x。按 KEYS 格式。',frames)
   text,frames=play('3b',more)
 departure=('从起点自行找出房门位置，离开房间到外面，再自行探索出口周围，至少在新地图走到三个不同位置' if guest and guest!='inn' else '自行找到客栈正门，进客栈以后至少到达三个不同的位置，注意不要走到其他商店。' if guest=='inn' else '首组按一个 0，接着你自己安排 6 至 10 组方向键，检查切换地图后的周边、走位、障碍')
 outside=turn('2y',text+'。加测第四轮。首三轮内景阶段已结束，从本轮起明确解除前三轮的室内限定。请从存档走到另一间室内或外景，验证与相邻空间的关系。'+departure+'。不能混用交互键。请按同样 KEYS 格式。',frames)
 text,frames=play(4,outside)
 def outdoors():
  return {(x['map'],x['x'],x['y'])for walk in (w/'game').glob('blind_'+rev+'_4*/walk.json') for x in load(walk) if x['map']!=room_map}
 for step,letter in enumerate(('b','c','d','e')):
  if len(outdoors())>=3:break
  more=turn('2z'+('' if not step else letter),text+'。目前累计只到其他地图的 '+str(len(outdoors()))+' 处。请实际走出门口，在切换地图以后去三个不同位置。请重试，'+('可以从门槛往外走，换图后逐键移动且不要马上回屋。自行选择路线' if guest else '第一组仅输入 0，之后自行设计至少五组按键')+'，同样 KEYS 格式。',frames)
  text,frames=play('4'+letter,more)
 if guest!='loft' and len(outdoors())<3:raise ValueError('外部走动未覆盖至少三处')
 if guest=='loft':
  # The reviewer, not this script, supplies every key. A map change by itself
  # cannot prove which of the three doors was crossed. Only use returned frames.
  def seen():
   import itertools
   done=set()
   for walk in (w/'game').glob('blind_'+rev+'_4*/walk.json'):
    a=load(walk)
    if len(set((s['map'],s['x'],s['y']) for s in a))<3:continue
    for x,y in itertools.pairwise(a):
     if (x['map'],x['u'],x['v'],y['map'],y['u'],y['v'])==(4,121,49,4,131,52):done.add('下楼')
     if (x['map'],x['u'],x['v'],y['map'],y['u'],y['v'])==(4,131,52,4,121,49):done.add('回楼')
    for name,center in [('西门',38),('中门',108),('东门',60)]:
     if len(set((s['u'],s['v'])for s in a if s['map']==2 and abs(s['u']-center)<=8))>=3:done.add(name)
   return done
  for idx,(name,desc) in enumerate([
    ('下楼','从梯头出发，请亲自按键下楼，第一步单独一组，验证是否有中间落点，观察到达的楼层。随后试着从梯脚按相反的方向返回梯顶，注意前后两端的视野。'),
    ('回楼','亲测从梯脚回到梯顶，寻找下楼后回程的方向键。要在第一步和第二步分别留帧捕捉两个端点，另探至少一处不同位置。'),
    ('西门','找到北廊西端最近梯顶的一间房，亲自穿过门，原地观察后至少再去两个室内位置。'),
    ('中门','沿北廊寻找正中的门，亲自穿过去，在门内换三个位置。'),
    ('东门','去北廊远端的东门，亲自走进去并在里面换三个位置。')]):
   for retry in range(3):
    if name in seen():break
    hint=('' if not retry else ['请从起点先单按一次向右下的按键，再单按一次向左上，之后自行走查。','请亲自往东下梯，在落点立刻往西上梯，每个方向独立一组，之后自行走查。','试试从梯头沿 v 减到 45，在 u=123 附近向右上入门，门内自行探查。','试试先到 v=45，在 u=133 附近向右上入门。门内自行探查。','试试先走到 v=45，再横走到 u=143 附近，向右上进房。门内自行探查。'][idx])
    code='4'+chr(102+idx)+str(retry)
    more=turn('2_'+code,text+'。附加走查以核实楼层、转向及三道门的去向。新一轮仍然从最初的梯顶存档 (121,49) 开始，请自行设计和操作，不能复用相同路线。'+desc+hint+' 请按 KEYS 约定输出，注意每组不超过九键。',frames)
    text,frames=play(code,more)
  if len(outdoors())<3:raise ValueError('三门补测后外部伸展仍不足')
  text+='。请逐项记录亲自穿越的门及楼梯两端，以实际落点为据，若存在自动过渡请和连续可走路径分别说明。'
 turn(3,text+'。请先用自己的帧号写出可证的布局、流线、物体数量和不确定处，之后才会看见送审品。无需再输入按键。',frames)
 candidates=[('同场 PAL98 游戏原始剧情帧 G001 开口',g.parent/'line24.png'),('原始剧情帧 G001 合板途中，仍有黑缝',g.parent/'shut.png')]+bundle()
 files=candidates
 if store:
  base=g.parents[2]
  files=[('PAL98 原始剧情触发前',base/'G065/r01/pole_3100.png'),('PAL98 同段',base/'G065/r01/take001.png'),('PAL98 楼上出口',base/'G067/r01/take002.png')]+bundle()
 if guest:files=bundle()
 evidence=source/'evidence.txt'
 info=evidence.read_text('utf-8-sig') if evidence.exists()else ''
 spec=load(source/'scope.json')
 keys=spec['assess']
 assert spec['site']==('yuhang_after'if 'finalafter' in rev else 'yuhang')and 'yuhang.'+spec['card']==location
 report=f"""本轮采用环境资产分项验收 v2。审查范围仅为 {spec['name']}，{spec['stage']}。只给下列编号逐一作结论 {keys}。这次一次性列齐有根据的问题。附件索引 {str([(i+1,q[0])for i,q in enumerate(files)])}。{info}
判据为 1 原著还原度，实际地标、路线、相对方位和推断标注。2 空间结构与尺度，楼层、相邻、净高、人体。3 家具和道具，数量、摆放、朝向、可达和状态。4 材质与光影，定装与同向工程的纹理比例、光线、曝光、色调、反射。5 电影美术质量，构图、空间层次、年代感、生活细节与近看是否可信。6 基础拍摄可用性，站转、门窗、楼梯、开合边界、落点、道具使用空间、遮挡和广中近反打。7 环境资产完整性，清单、五向高清图、原件、依赖、证据、参数和正式 schema。8 页面及工程可用性，当前官方页预览、实例下载和独立打开。
已核实的客观矛盾标未通过，缺少可证材料标证据不足，未提供的项目标待审。凡通过必须有你实际核验的图号、实机帧号或工程测量支撑。区分游戏可见、推断和补景，说明已证实和仍不可判的范围。补景只核实相邻实机关系，不虚构游戏内景。请逐个找缺陷，不能把有限取样写成验证了全部动作。原作格点不等于真实米数。独立判断哪些差异实质破坏还原度或美术质量。单纯审美偏好单列建议。不要把拍摄用写实图和勘景模型当成同一种介质，但须审其关键道具、光色与空间是否统一。不要把连续攀爬、复杂抓握、打斗、表演、Unity、已有影片、镜头关联列为环境缺项。未收到当前版本网页、下载和正式 schema 的实际验证回执时，7、8 不得声称通过。未列入范围的维度不重审。使用本次亲自看到的证据，不采信作者自评。
请直接给中文报告，开头输出严格 YAML。编号只填本次审查编号，一行一个，以下为格式，须用你自己的结论填写，不要逐字复制示例。verdict 仅代表本次范围，任何未通过为 FAIL，没有未通过但有证据不足或待审为 INCOMPLETE，所列项均通过才为 PASS。blockers 给具体阻塞原因字符串数组或 []。各项只用“通过”“未通过”“证据不足”“待审”。不使用代码围栏。
---
worker_id: {rev}
stage: 1
role: validator
level: environment
work_unit_id: {location}
status: complete
verdict: 自行填写
blockers: []
confidence: high 或 medium 或 low
dimensions:
{chr(10).join('  '+str(i)+': 状态' for i in keys)}
---
正文每个已审编号独立成行，以 1. 或 2. 等编号开头。写明证据、判据、问题和复测方法，并以自己的按键路线和复测回执为据。未解决项全部列出，最后单列非阻塞建议。不要调用其他工具。"""
 idx=4;off=0;reviewed=[]
 while off<len(files):
  import time
  begin=time.monotonic()
  while any(not f.is_file() or f.stat().st_size<20 for _,f in files[off:]):
   if time.monotonic()-begin>13500:raise FileNotFoundError([str(q)for _,q in files if not q.is_file()])
   time.sleep(4)
  from PIL import Image
  for _,asset in files[off:]:
   with Image.open(asset)as im:im.verify()
  nxt=off;total=0
  while nxt<len(files) and total+files[nxt][1].stat().st_size<delivery['maxBytes'] and nxt-off<delivery['images']:
   total+=files[nxt][1].stat().st_size;nxt+=1
  assert nxt>off
  names=str([(i+1,files[i][0]) for i in range(off,nxt)])
  header=f"本次附图的全局编号和名称依次为 {names}。共 {len(files)} 张。"+info
  task=header+'请逐一记录这些图和原始游戏可反查的疑点及帧号，暂不作结。材料发齐后将由你自行选择要在实际Blender工程复跑的区段。'
  images=[q[1] for q in files[off:nxt]]
  if nxt==len(files)and delivery['probeWithFinalViews']:
   origin=idx
   idx,reply=operate(idx,info,header+'这批是最后一组图。请逐张仔细比对实机与全部附件，结合疑点直接选择复测段落，等实测结果返回后再全面作结。',images)
   reviewed+=load(review/str(origin)/'request.json')['images']
   off=nxt
  else:
   turn(idx,task,images)
   reviewed+=load(review/str(idx)/'request.json')['images']
   idx+=1;off=nxt
 if not delivery['probeWithFinalViews']:idx,reply=operate(idx,info)
 assert [(r['path'].replace(chr(92),'/'),r['sha256'])for r in reviewed]==[(q.relative_to(root).as_posix(),sha(q))for _,q in files]
 turn(idx,reply+'所有材料已发完，按本轮与前几轮亲自操作和所见给结论。'+report,[])
 idx+=1
 shutil.copyfile(review/str(idx-1)/'output.md',review/'output.md')
 source.mkdir(exist_ok=True,parents=True)
 shutil.copyfile(review/'output.md',source/'independent.md')
 log(source/'audit.json',dict(thread=thread,identity=location,checkpoint=sha(ckpt),game=sha(p/'pal_rec.exe'),bundle=sha(source/'bundle.json')if (source/'bundle.json').exists()else None,evidence=sha(source/'evidence.txt')if (source/'evidence.txt').exists()else None,scope=sha(source/'scope.json'),protocol=sha(Path(__file__)),review=str(review.relative_to(root)),report=sha(review/'output.md'),retest=sha(source/'blender.json'),inputs=reviewed,walks=[sha(q)for q in sorted((w/'game').glob(f'blind_{rev}_[1234]*/walk.json'))if len({(e['map'],e['u'],e['v']) for e in load(q)})>=3]))
with tempfile.TemporaryDirectory(prefix='pal98_blind_review_')as temp:
 t=Path(temp)
 try:audit()
 finally:
  if channel is not None:channel.close()

