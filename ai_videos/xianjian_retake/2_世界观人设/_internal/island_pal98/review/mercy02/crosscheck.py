from pathlib import Path
import hashlib,json,sys,os
mine=Path(os.environ['REVIEW_DIR'])
root=mine.parent.parent
proj=root.parents[2]
rel=lambda p:Path(p).resolve().relative_to(Path.cwd()).as_posix()
read=lambda p:json.loads(Path(p).read_bytes())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
write=lambda name,obj:(mine/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x))+'\n',encoding='utf-8',newline='\n')
kitpath=root/'kits/v2'/f"{os.environ['KIT_NAME']}.json"
import numpy as np
from PIL import Image
from collections import Counter
sys.path.insert(0,str(Path.cwd()))
from tools import environment_review as er
k=read(kitpath)
routes=[read(mine/f'route{n}/walk.json')for n in (1,2)]
raw=[read(mine/f'route{n}/request.json')for n in (1,2)]
g=read(mine/'geometry.json');c=read(mine/'contact.json')
s=read(k['measurements']['survey']['path'])
sv=er.check_grid(s)
assert all(i['map']==s['map']==18 for r in routes for i in r)
selfuv={tuple(int(x)for x in a['uv']) for r in routes for a in r}
out={'uv':sorted(selfuv),'observed_unique':len(selfuv),'outer_check':{'seen':len(s['seen']),'blocked':len(s['blocked']),'trace':len(s['trace']),'check_grid':True,'own_absent':[cell for cell in selfuv if list(cell)not in s['seen']]}}
replay=[]
directions=((0,1),(-1,0),(0,-1),(1,0))
for i,r in enumerate(routes):
 v=raw[i]['keys']
 replay.append({'directions':sum(len(x.replace('x',''))for x in v),'examine':sum(x.count('x')for x in v),'frames':len(r),'stops':len(set(tuple(it['uv'])for it in r)),'images':len(set(a['sha256']for a in r)),'hash':sha(mine/f'route{i+1}/walk.json')})
out['routes']=replay
out['edges']={}
for name in ['all','endpoints_seen']:
 vv=[row for row in g['edges'] if name=='all' or row['ours']]
 out['edges'][name]={'n':len(vv),'sample_count':31*len(vv),'uncovered':sum(len(z['uncovered']) for z in vv),'max_height_change_m':max(z['max_step'] for z in vv)}
out['supports']=dict(Counter(q['ground'][0].split('.')[0] if q['ground'] else '空' for q in g['grid']if q['own']))
out['coords']={'at':[41,-11],'avatar_foot_px':[160,112],'per_du':[16,8],'per_dv':[-16,8],'basis':'320x200 画面按角色足部固定点近似取样，非游戏碰撞边界。'}
roi=[]
for n,i in [(1,0),(1,12),(1,13),(2,6),(2,7),(2,9),(2,10)]:
 file=mine/f'route{n}/{i:05}.png'
 im=np.asarray(Image.open(file).convert('RGB')).astype(int)
 u,v=routes[n-1][i]['uv']
 x=int(160+(40-u)*16-(-11-v)*16)
 y=int(112+(40-u)*8+(-11-v)*8)
 chip=im[y-6:y+6,x-8:x+8]
 valid=(chip[:,:,1]>chip[:,:,0]) & (chip[:,:,1]>chip[:,:,2])&(chip[:,:,1]>=32)
 roi.append({'frame':rel(file),'xy':[x,y],'rect':[x-8,y-6,x+8,y+6],'green_dominant':int(valid.sum()),'pixels':int(valid.size),'common_rgb':Counter(','.join(map(str,pix))for pix in chip.reshape(-1,3)).most_common(4)})
out['leaf_pixel']=roi
proof=read(proj/'_internal/environment_surveys.json')['mercy/mercy']['files'][0]
out['raw_match']={'survey':proof,'opening_file_same':sha(mine/'route1/00000.png')==proof['sha256'],'opening_rgb_same_as_5518':read(mine/'source_frames.json')['frames'][0]['rgb_sha256']==hashlib.sha256(Image.open(mine/'route1/00000.png').convert('RGB').tobytes()).hexdigest()}
out['opening_proof_matches']=[(i,idx) for i,r in enumerate(routes,1) for idx,s0 in enumerate(r) if s0['sha256']==proof['sha256']]
out['gap']={'n':len(c['gap_checks']),'angles':len({v[0]for v in c['gap_checks']}),'clear_radials':len({v[0]for v in c['gap_checks']if not v[4]}),'gap_sizes':sorted({round(v[3][1][2]-v[2][1][2],6)for v in c['gap_checks']})}
out['visibility']={label:dict(length=v['ink_samples'],visible=v['visible'],percent=round(100*v['visible']/v['ink_samples'],3))for label,v in c['visible_ink'].items()}
out['grid_handout']={str(a['cell']):[a['role'],a['name']]for a in read(k['measurements']['evaluation']['path'])['mercy']['水阵接驳表']['cells']if tuple(a['cell'])in selfuv}
write('crosscheck.json',out)
for key in ('routes','edges','supports','outer_check','gap','visibility','grid_handout','raw_match'):print(key,out[key])
print('leaf',[(row['xy'],row['green_dominant'],row['pixels'],row['common_rgb'][:2]) for row in roi])
print('downloads',[(p.name,p.stat().st_size)for p in mine.iterdir() if p.name in ('browser.json','poses.json') or len(p.name)==36 or p.suffix=='.crdownload'])

