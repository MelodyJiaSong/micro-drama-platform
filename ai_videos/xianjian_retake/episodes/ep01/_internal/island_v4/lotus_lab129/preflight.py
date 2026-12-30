from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.parent/'lotus_take128'))
from units import *
from tools import preview_handoff as hand
from tools.cut_continuity import compare_prompt,run_pair
import copy,re
L=I/'lotus_lab129';N=E/'previews/ep03_lotus_lab129';source=N/'preview.json'
d=read(source);g=d['seedance']['groups'];a=g[19];b,c=a['alternatives']
assert len(g)==len(d['items'])==80
assert len(read(L/'served.json'))==445
assert read(L/'served.json')==[f['sha256']for item in g for v in [item,*item.get('alternatives',[])] for f in v['inputs']]
assert read(L/'browser.json')['source']==read(L/'observer.json')['source']==sha(source)
assert read(L/'browser.json')['missing']==read(L/'browser.json')['errors']==[]
assert sha(N/'full.blend')==read(L/'reopen.json')['layout']
timeline=read(L/'continuity.json')
assert sha(L/'continuity.json')==read(N/'_internal/calibration.json')['continuity']
assert len(timeline)==len(read(L/'reopen.json')['cameras'])==80
for left,right in zip(timeline,timeline[1:]):
 assert left['end']==right['start'] and left['frames'][1]+1==right['frames'][0]
 assert compare_prompt('前镜落脚在'+left['end']['support']+'。后镜起步于'+right['start']['support']+'。','route-cut')
assert [x['end']['fallen'][-1]for x in timeline if x['end']['fallen']!=x['start']['fallen']]==list(range(1,7))
assert all(v['end']['bag']=='右胯'and v['end']['blade']=='左腰' for v in timeline)
assert timeline[58]['end']['charms']=='左手五张' and timeline[59]['end']['charms']=='右胯包内五张'
assert '只有挥空' in g[41]['shots'][0]['text'] and '没有砸下去' in g[41]['shots'][0]['text']
assert not any(f['name']=='破天锤'for group in g[64:]for f in group['inputs'])
def hashes(x):return [t['sha256']for t in x['inputs']]
assert hashes(a)==hashes(b)[:6]+hashes(b)[7:] and hashes(c)[1:]==hashes(a)[1:] and hashes(a)[0]!=hashes(c)[0]
assert hashes(a)[1:]==hashes(doc['seedance']['groups'][19])[2:7]+hashes(doc['seedance']['groups'][19])[-1:]
assert all(z['seconds']==4 and '这荷叶自己会动！'in z['shots'][0]['text'] and z['shots'][0]['staging']['camera']=='CAM.020'for z in (a,b,c))
assert not any('位置图' in f['role'] or '场景主图' in f['role'] for z in g for f in z['inputs'])
assert all(f['sha256']!=hashes(doc['seedance']['groups'][19])[1]for z in (a,b,c)for f in z['inputs'])
assert len(read(L/'pairs.json'))==42
tests={}
for key in ['grip-side','bag-side','relative-height','fixed-pair','debris-reset','path-insert','guide-spill','action-twice','route-cut','missing-transfer','foley-hit']:
 folder=Path('ai_videos/_internal/eval_cases')/key
 tests[key]=[run_pair(folder/side,key)for side in ('before','after')]
 assert tests[key]==[False,True]
negative=[]
for change in ['marker','leak','drop','view','duration','look','clock','lens','fixed']:
 test=copy.deepcopy(d);grp=test['seedance']['groups'][19];var=grp['alternatives'][0]
 local=Path
 try:
  if change=='marker':grp['space']['localReferences'][1]['sha256']='unexpected'
  if change=='leak':grp['inputs'][1]['sha256']=grp['space']['localReferences'][1]['sha256']
  if change=='drop':grp['space']['localReferences'].pop()
  if change=='view':var['shots'][0]['staging']['camera']='CAM.021'
  if change=='duration':var['seconds']=3
  if change=='look':grp['inputs'][0]['path']=var['inputs'][-2]['path']
  if change=='clock':var['shots'][0]['item']=23
  if change=='lens':var['space']['calibrationSha256']='other'
  if change=='fixed':grp['space']['master']['anchors']=['test']
  list(hand.trial_versions(test['seedance']['groups']))
  if change in ['marker','leak']:hand.spatial_files(grp,local)
  elif change=='drop':hand.check_spatial([grp],local)
  elif change=='look':hand.check_appearance(grp,read(N/'_internal/appearance.json')['s34_st17']['byGroup']['M020A'],local)
  elif change=='fixed':hand.check_scene_masters(test['seedance']['groups'],local)
  raise AssertionError(change)
 except ValueError as err:negative.append(dict(change=change,detected=str(err)))
performance=dict(keys=['M020A','M020B','M020C'],source=sha(source),camera='CAM.020 54mm 俯拍6.84°',place='西线褐叶',entry='M019 靴底与叶脉保持相对静止。方位从背后八角台退开。',action='第20镜先看脚，近柱掠过肩旁，惊喜抬眼开口，眼神接到前方水路。脚部由19镜承接，不能因中景强行拍全脚而构图变形。',exit='M021 转为俯视，仍在同一片褐叶上，向两柱之间驶入。',cutInFrames=[951,952],cutOutFrames=[1028,1029],risks='回片对比近柱遮挡、近景视线、手臂与包带、叶缘厚度、背景写实程度及水线运动。几何参考仅在B组。全部三组不允许出现原有螺旋柱空景。',verdict='三组单镜试拍前检查通过。没有实际试拍结果，没有整段成片放行。')
write(L/'pregeneration.json',dict(**performance,tests=tests,changes=negative,anchors=79,suite=len(read(L/'pairs.json')),handoff=hand.check(d,spatial=True)))
print('PASS',len(tests),len(negative))