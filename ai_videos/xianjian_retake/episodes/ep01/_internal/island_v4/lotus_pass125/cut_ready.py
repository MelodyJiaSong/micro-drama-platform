from core import *
import re
from validate import prompt
from tools import shot_take
md=read(U/'preview.json');gs=md['seedance']['groups'];its=md['items']
timeline=read(H.parent/'lotus_take115/edit35/timeline.json')
old=H.parent/'lotus_take115/edit35/cut.mp4'
previous=read(U.with_name('ep03_lotus_take115')/'preview.json')['items']
compare=read(H/'composite.json')
assert compare['manifest']==sha(H/'metadata.json')
assert gs==read(H/'metadata.json')['seedance']['groups']
assert not prompt(gs)
cal=read(F/'calibration.json')
assert cal['layoutSha256']==track['layout']
assert len(gs)==len(its)==len(shots)==len(cal['shots'])==80
for i,(g,it,r,c)in enumerate(zip(gs,its,shots,cal['shots']),1):
 v=r['samples'][r['mid']-r['a']]
 assert v==r['sample']==c['view'] and v['eye']==c['eye'] and v['lens']==c['lens']and v['target']==c['target']
 assert g['space']['master']['layoutSha256']==track['layout']
 assert c['camera']==r['camera']==g['shots'][0]['staging']['camera']
 assert str(v['lens'])+'mm' in it['note']
 assert g['inputs'][0]['sha256']==c['imageSha256']==sha(pp(r['mid'],True))
 assert round(it['t']*24)==r['a']-1 and round(it['end']*24)==r['b'] and g['seconds']*24>=r['b']-r['a']+1
 assert sha(Path(g['promptPath']))==g['promptSha256']
assert not any(f['kind']=='video'for g in gs for f in g['inputs'])
assert abs(its[-1]['end']-4147/24)<.00001
assert all(x['observations']==[{'before':False,'after':True}]*2 for x in read(H/'pairs.json').values())
assert all(o['composite']['status']=='pass'for v in compare['results'].values()for o in v)
assert '必修问题为零' in Path('.audit/adhoc_agents/2026-12-25/lotus125cold/recheck.txt').read_text('utf8')
reasons={}
def patch(ids,text):
 for n in ids:
  assert n not in reasons
  reasons[n]=text
patch([3,4,5],'重建断堤到第一片青叶的距离，远景避免露出破阵后的通道。')
patch([7],'补齐第二只脚离岸，第一只脚保持在前镜同一片青叶上。')
patch([10,11],'见叶子托住重心再迈步，把惊喜台词移到走稳之后。')
patch([12,13,14],'首次登台只见四块暗砖，台外无路，建立与破阵后的对照。')
patch([15,16,17,18,20],'首次漂离必须由同一片铜褐叶承重，避免从青叶直接漂走，接上靴底插镜。')
patch([21,22,23,24],'按柱阵水道落脚第一石台，保留听见破阵嘱托的反应时间。')
patch([25,26,27],'消除握锤悬空，膝甲接触后石身与基座一起碎。')
patch([28,29,30,31],'交代莲蓬取出的是雪莲子，辨认、念及婶婶、右胯收起是同一颗。')
patch([32,33,34],'改正两片褐叶之间直接跳切，换叶时保留中间青叶支持。')
patch([35,36,37,38,39],'第二、三尊与折堤按同一水阵重建，沿途已碎的底座不得复原。')
patch([40,41,42,43,44],'去掉旧铭文和献物，认清白玉观音及时收锤并出声。')
patch([45,46,47,48,49],'先看清第四尊碎落，再见水面阻断直线，转身换道。')
patch([52,53],'通过两片青叶换到另一侧褐叶，绕到第五尊所在石台。')
patch([54,55,56,57],'第五击让铁锤出现细纹，保持锤首仍完整，交代最后一尊尚未击碎。')
patch([58,59,60],'从矮柱木箱内取出五张朱砂符，收进腰包，纠正符纸来源。')
patch([61,62,63,64,65,66],'第六尊倒下时铁锤、铜箍、木柄一起粉碎，随后手中不留断柄。')
patch([67,68,69,70,71],'水中没有通道，西北单砖闪白，经青叶登台，踩实该砖后褐叶消隐。')
patch([72,73,74,75,76],'第一根立柱露出后其余依序升起，保留石柱间水面，再走向桃林。')
patch([77,78,79,80],'桃林石碑四字竖排，默读、出声、水响后停步，不进入下一场。')
keep={1:'枯藤已静、喘息成立',2:'林中起身收刀，接出林',6:'靴尖试探第一片青叶',8:'咦，没沉的原声反应',9:'原地试压',19:'铜褐叶上双脚的位置与后退水纹',50:'左侧褐叶到首片固定青叶，右胯包和左腰佩刀可接',51:'继续向右，落第二片青叶，下一片褐叶在右侧'}
assert not reasons.keys()&keep.keys() and sorted([*reasons,*keep])==list(range(1,81))
edit=[]
for i,(it,g,r) in enumerate(zip(its,gs,shots),1):
 a,b=r['a']-1,r['b']
 segment=dict(id=g['id'],key=it['key'],inFrame=a,outExclusive=b,prompt=g['promptSha256'],match=it['detail'])
 if i in keep:
  prev=next(z for z in previous if z['chapter']+'_'+z['shot']==it['key'])
  a0,b0=[round(prev[t]*24)for t in ('t','end')]
  sr=next(x for x in timeline if x['t0']<=a0<b0<=x['t1'])
  assert sr['t0']<=a0<b0<=sr['t1'] and sha(Path(sr['source']))==sr['sha']
  assert prev['chapter']+'_'+prev['shot']==it['key']
  start,end=[round(prev[t]*24) for t in ('t','end')]
  assert b-a==end-start
  segment.update(action='retain_pending_join_check',reason=keep[i],source=old.as_posix(),sourceStart=start,sourceEndExclusive=end,original=sr['source'],job=sr['sid'])
 else:
  segment.update(action='planned_only',reason=reasons[i],seconds=g['seconds'])
 edit.append(segment)
pending=[x for x in edit if x['action']=='planned_only']
sec=sum(x['seconds']for x in pending)
assert sec==289 and len(pending)==72
out=H/'conform';out.mkdir(exist_ok=True)
write(out/'plan.json',dict(source=sha(U/'preview.json'),fps=24,previous=sha(old),previousComparison=[sha(H/f)for f in ('oldvsnew.jpg','confirm.jpg','double.jpg')],submitted=False,clipCount=len(pending),seconds=sec,estimatedCredits=sec*20,edit=edit))
with (out/'staging.csv').open('w',encoding='utf-8-sig',newline='')as f:
 w=csv.writer(f);w.writerow(['镜组','镜号','起帧','止帧（不含）','建议','原因','接点','生成秒数'])
 for x in edit:w.writerow([x['id'],x['key'],x['inFrame'],x['outExclusive'],'候选保留' if x['id']in [f'M{k:03}'for k in keep] else '待拍',x['reason'],x['match'],x.get('seconds',0)])
state=read(D/'production_checklist.json')
print('timing positions calibration verified; scoped checklist:',(U/'preview.json').as_posix()in state['inputs'])
print('editorial time 4147 frames',len(keep),'existing',len(pending),'required',sec,'s',sec*20,'estimate')
