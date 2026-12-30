from shots114 import *
import subprocess as sp
from collections import Counter
def copy(f,p):
 if not p.exists():
  p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,p)
 assert sha(f)==sha(p)
 return rel(p)
assets=W/'second';assets.mkdir(exist_ok=True)
groups=[];items=[];chaps=[];used=set()
alts={6:'林外见水',43:'收好莲子',49:'换一片叶',59:'第二尊，石屑飞起',62:'南面的折堤',64:'第三尊，腰甲裂开',83:'第四尊藏在柱后',87:'碎石的回声',101:'木裂声',102:'只剩最后一尊了',120:'空手折返',126:'那朵空莲蓬',127:'第一次看见的石台',128:'没亮的十字缝'}
for part in parts:
 k=part['id'];g=deepcopy(bykey[k]);g['title']=part['title']
 if k=='S35-G02':
  g['prefix']=g['prefix'].split('走位依次为')[0]+'地点先为东折堤，后为南折堤。两次锤击隔着一段路，用水花连起不同地点。第二尊已倒在东面石台，第三尊腰甲在转角处被击中，两者绝不同框。'
 if k=='S36-G03':
  g['prefix']=g['prefix'].replace('雾挡住第五尊，只看见第四尊。','第四尊完全崩碎后，才从另一角度看见隔水的第五尊。')
 if k=='S36-G04':
  g['inputs'].append(deepcopy(bykey['S34-G01']['inputs'][-1]))
  g['prefix']+='\n@音频1 只参考青年的音色，只有末镜一句台词。其余只听呼吸与水声。'
  g['suffix']=bykey['S34-G01']['suffix']
 if k in ('S38-G01','S37-G04','S34-G01'):
  name={'S38-G01':'止血草','S37-G04':'雪莲子','S34-G01':'铜褐荷叶 · 移动'}[k]
  ref=next(r for r in g['inputs']if r['name']==name)
  tag=ref['tag'];g['prefix']=g['prefix'].replace('，'+tag+' '+name,'').replace('止血草留在原地。','')
  g['inputs'].remove(ref)
  if k=='S38-G01':g['suffix']='仅以@音频1的声线念一次石面地名。保留脚步和林中水声，无配乐、字幕、水印。'
 if k=='S34-G06':g['prefix']+='白柱的同一条裂隙中从头至尾嵌着一瓣粉色。锤收在包里。'
 if k=='S34-G03':g['prefix']+='同一片铜褐叶一直滑到第一条折堤才停。'
 if k in ('S36-G03','S36-G04','S37-G01','S35-G02'):g['prefix']+='行程可跳切，不要从一处瞬移到另一处。切开前后动作，以水花、柱子或视线连接。'
 g['seconds']=part['seconds'];g['shots']=[]
 folder=assets/'seedance'/k;folder.mkdir(exist_ok=True,parents=True)
 for r in g['inputs']:r['path']=copy(r['path'],folder/'upload'/Path(r['path']).name)
 for z in part['shots']:
  i=z['original'];row=deepcopy(rows[i-1]);t=desc.get(i,row['detail'])
  a=(z['t']-part['t'])*g['seconds']/(part['end']-part['t']);b=(z['end']-part['t'])*g['seconds']/(part['end']-part['t'])
  g['shots'].append(dict(item=z['n'],text=f"镜头 {z['n']}（组内 {a:.2f}–{b:.2f} 秒）"+t))
  if row['chapter'] not in used:
   used.add(row['chapter']);chaps.append(dict(next(s for s in base['chapters']if s['id']==row['chapter']),t=z['t']))
  title=alts.get(i)
  if i==99:title='最后一块石甲落地'
  if title:row['title']=' · '.join(row['title'].split(' · ')[:2]+[title])
  row.update(detail=t,note=t,t=z['t'],end=z['end'],badge=f"{z['frames']/24:.2f} 秒",subtitle='',image=copy(rows[flash.get(i,i)-1]['image'],assets/'images'/('%03d.jpg'%z['n'])))
  items.append(row)
 p=folder/'prompt.txt';p.write_bytes(joined(g).encode())
 g.update(promptPath=rel(p),promptSha256=sha(p))
 assert set(re.findall(r'@(?:图片|音频|视频)\d+',joined(g)))==set(v['tag'] for v in g['inputs']),k
 groups.append(g)
sc=deepcopy(base['spatialPlan'])
assert len(sc['steps'])==24
for n,s in enumerate(sc['steps'],1):
 seg=[i for i in order if i['map']==n];assert seg,n
 s.update(first=seg[0]['n'],last=seg[-1]['n'],t=seg[0]['t'],end=seg[-1]['end'])
assert len({s['shot']+s['chapter'] for s in items})==len(items)
assert len({r['sha256']for g in groups for r in g['inputs'] if '石武士' in r['name']})==1
assert all('船'not in joined(g) and '舟' not in joined(g)for g in groups)
assert all(x not in ''.join(joined(g)for g in groups)for x in ['雷咒','赵灵儿','水月宫','沐浴','洗澡'])
lines={}
for i,c in zip([13,15,22,23,25,47],read(Q/'leafvoice/lines.json').values(),strict=True):lines[i]=c
lines[102]=read(W/'lastvoice/lines.json')['last']
for i,c in zip([31,79,115,142],read(L/'sound.json')['voice'],strict=True):lines[i]=c['text']
for i,c in lines.items():
 if '回忆' not in c:
  assert desc.get(i,rows[i-1]['detail']).count(c)==1,(i,c)
plan=W/'draft.json'
d=dict(groups=groups,items=items,parts=parts,order=order,chapters=chaps,lines=lines,spatialPlan=sc,flashes=flash,source=sha(src),duration=items[-1]['end'])
save(plan,d)
print('duration',d['duration'],len(items),len(groups),sum(len(g['inputs'])for g in groups))
if 'cold' in sys.argv:
 from audience114 import review
 pics=[]
 for s in range(0,len(items),48):
  subset=items[s:s+48]
  file=W/f'check{s}.jpg'
  temp=W/f'check{s}.ffconcat'
  temp.write_text('ffconcat version 1.0\n'+''.join("file '"+(Q/'video_ingest'/(sha(t['image'])+'.png')).resolve().as_posix()+"'\n"for t in subset),encoding='utf8')
  sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',temp,'-vf',f"scale=240:136,setsar=1,format=yuvj420p,drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='%{{eif\\:n+{s+1}\\:d}}':x=6:y=5:fontsize=16:box=1:boxcolor=black:fontcolor=white,tile=6x8",'-frames:v','1','-q:v','2',file],check=True)
  assert file.stat().st_size>200000
  pics.append(file)
 text='独立观众审短版图文剪辑稿，不用工具。图从左上逐行播放，时长209秒。目标是省去重复跑图，靠空莲蓬、锤击接剪、锤裂后自语和旧砖回闪，让初看的人理解六个阵眼与最后升桥。旧图供剪辑审看，实拍动作、台词以文字为准。第一个石人前叠临行嘱咐，病榻时加誓言，断锤后补通路自然会出现，具体为'+str(lines)+'。请核对动机、人物反应、动作连贯性，特别是压缩后是否会搞不清进度和折返原因。只列真正影响观众理解的问题。通过或退回开头，250字以内。\n'+'\n'.join(g['title']+'\n'+joined(g)for g in groups)
 review('second',plan,text,pics+[Path(sc['overview'])])

