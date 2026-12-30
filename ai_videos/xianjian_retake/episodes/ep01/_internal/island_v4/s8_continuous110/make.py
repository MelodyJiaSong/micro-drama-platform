from pathlib import Path
import sys,json,base64,hashlib,subprocess as sp,copy
w=Path(__file__).resolve().parent.relative_to(Path.cwd());d=w.parents[2];a=d/'_internal/input_completion';q=d/'previews/local_ep03_s8_continuous110';old=d/'previews/local_ep03_s8_five104c'
sys.path.insert(0,str(Path.cwd()))
def read(f):return json.loads(f.read_bytes())
def save(f,data):f.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(f):return hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()
p=d/'previews/ep03_s8_board108';b=read(p/'preview.json');z=read(old/'audio_preview.json');reg=read(d.parents[1]/'_internal/asset_registry.json');db={x['id']:x for x in reg['assets']}
from tools import seedance_schema as sc
from tools.visual_usage import VisualUsage
plan=z['seedance'];groups=plan['groups']=[plan['groups'][i] for i in (1,2,3)]
rows=read(w/'layouts/ep03_s8/projection.json')
orig=b['items'];items=b['items']=[];video=q/'peach.mp4'
plan['cutSha256']=sha(video)
b.update(storyboardSchema='seedance-storyboard/v1',fps=24,video=video.as_posix(),sha256=sha(video),editVersion=sha(video)[:12],seedance=plan)
layout=w/'layouts/ep03_s8/layout.blend';h=sha(layout)
def fields(f):return dict(path=f.as_posix(),sha256=sha(f))
def link(x):return {k:x[k] for k in ('id','sha256','version')}
geo=dict(db['s38_layout'],id='ep03_s8_continuous110_layout',subject='ep03_s8_continuous110',**fields(layout))
bg=db['asset_6e7665ae811119e0'];assert sha(bg['path'])==bg['sha256']
assets=[geo];use={};views={r['id']:sha(w/r['id']/'plate.jpg')for r in rows}
locks=['0646b64cf8ca 564d7ad11ad3 aa5ef545e71e','0a35ccab871d f619a8296e62 66e019531a57','710be97b218e 4c38eba99756 44af9527324e']
actions=['扫过竖排朱字，低声念「仙灵洞天？」','顺手从低枝摘下一枚果子。','就势俯身采下石边一株止血草。','在双像前的桥口伸出右手试探。','掌心受阻，空气一颤，收手退回岸上。','林后水响，停住脚步转头侧耳。','蓝衫静搭在水边的老树桩上。','衣襟上一枚白花簪接住天光。','越过树桩边缘，水面漾开一圈涟漪。','木瓢从画外探入，细水倾落，停在水纹上。']
moves=['人和刻字面同框，镜头向右轻跟','手沿枝条带下，果子只取一枚','跟随手臂略微下摇，脚步不停','肩后平移，保持桥口两侧石像可见','身体重心后撤，机位同步退半步','视线先转，镜头向林间缓摇','缓慢横移，衣角在风里轻动','同向掠过，焦点自然落到白花','延续横移并向水面轻摇','镜头平稳停下，水流由细转断']
bounds=[0,50,68,96,139,173,216,260,286,307,360]
for j,(g,r) in enumerate(zip(groups,rows),1):
 st=r['id'];key=r['key'];gid='ep03_'+key;folder=w/st
 bg=db['asset_0d3a4dca6daf44f6' if j==2 else 'asset_6e7665ae811119e0'];assert sha(bg['path'])==bg['sha256']
 ids=[range(3),range(3,6),range(6,10)][j-1];t=[0,4,9][j-1];sec=j+3
 frames=[dict(title=orig[k]['title'],image=orig[k]['image'],sha256=sha(orig[k]['image']),startFrame=bounds[k],endFrame=bounds[k+1],referenceUse='preview-only') for k in ids]
 it=dict(t=t,end=t+sec,chapter='s8',key=key,shot=st,title=r['title'],detail=r['detail'],image=frames[0]['image'],subtitle=r['subtitle'],frames=frames,referenceUse='preview-only');items.append(it)
 g.update(id=gid,title=r['title'],seconds=sec);spec=g['promptSpec'];spec.update(id=gid,seconds=sec);body=spec['shots'][0];shot=g['shots'][0];shot.update(item=j,part='ep03')
 space=g['space'];space.update(layout=layout.as_posix(),sha256=h,place='EP03_S8_'+r['place'])
 space['master'].update(view=st,views={st:views[st]},anchors=r['anchors'],layoutSha256=h)
 pos=['李逍遥（蓝圆）站在画左的桃林石径，面向右侧刻石，低枝伸到身旁。','李逍遥（蓝圆）背向镜头，站在双像桥口中线偏左，面向石桥，双脚仍在近岸。','画面中央是临水老树桩，蓝衫搭在桩面，白花簪压在衣襟，水面在右后方，无人物入画。'][j-1]
 shot['staging'].update(key=key,camera=st.upper(),positions=pos,contacts={'李逍遥':r['place']} if j<3 else {})
 body.update(key=key,scene=r['place']+'，雨后柔光，青碧湖水。',frameZero=pos,positions=pos,camera=f"镜心高{r['eye']:.2f}米，等效{r['lens']:.1f}毫米。"+['保持侧面中景，随采摘轻跟下摇。','保持背侧中景，随退步轻移，再向水声方向缓摇。','平稳横移，从树桩连续摇向水面，最后停在木瓢倾水处。'][j-1],endFrame=actions[ids[-1]],sound=['低声读碑，随后是枝叶摩擦。','脚步顿住，袖口轻响，林后传来水声。','风吹衣角，细水落在湖面。'][j-1])
 if j==1:body['dialogue'][0].update(startMs=578,endMs=1730)
 if j==3:body['actors']=[];shot['characterPackages']={};g['inputs']=g['inputs'][:3]
 spec['requirements']='一镜到底，保持焦段，禁止切镜、跳景及插入特写。'+['竖排朱字仙灵洞天朝向来人，刻石与人物同框，果子只摘一枚。','仅在双像桥口受阻，不跨桥，不入宫。','只见衣物、白花簪、木瓢和水面，不出现人物或身体部位。'][j-1]
 body['beats']=[dict(startMs=round(bounds[k]*1000/24)-t*1000,endMs=round(bounds[k+1]*1000/24)-t*1000,action=actions[k],movement=moves[k]) for k in ids]
 refs={}
 for ref in g['inputs']:
  slot=ref['slot']
  if slot in ['plate','overhead','blocking']:
   ref['role']=ref['role'].split(' · ')[0]+' · '+r['place']
   ref['usage']={'plate':'锁定'+r['place']+'的环境、色温、空间透视及材质。','blocking':pos+'几何色块与定位框不得进入画面。','overhead':'锁定机位朝向、镜头视野及前后景相对位置，标记不入画。'}[slot]
   f=folder/(slot+('.png' if slot=='overhead' else '.jpg'))
   assert sha(f).startswith(locks[j-1].split()[['plate','blocking','overhead'].index(slot)])
   entry=copy.deepcopy(db[ref['asset']]);entry.update(id=gid+'_r110_'+slot,subject='v110_'+gid,title=gid+' '+it['title']+' · '+ref['role'],sources=list(map(link, [bg,geo] if slot=='plate' else [geo] if slot=='overhead' else [refs['plate'],refs['overhead']])),**fields(f))
   if 'shot' in entry:entry.update(shot=key)
   assets.append(entry);refs[slot]=entry
   ref.update(asset=entry['id'],bytes=f.stat().st_size,**fields(f))
   shot['inputViews'][dict(plate='plate',overhead='camera',blocking='figures')[slot]]=sha(f)
  if ref['kind']=='image':use[ref['path']]=dict(kind='image',sha256=ref['sha256'],referenceUse='generation-reference',purpose=ref['purpose'])
 f=folder/'audit.png';shot['overhead'].update(bytes=f.stat().st_size,**fields(f));use[f.as_posix()]=dict(kind='image',sha256=sha(f),referenceUse='preview-only',purpose='board')
 prefix,lines,suffix=sc.render(sc.Prompt.model_validate(spec),sc.Uploads.model_validate(dict(inputs=g['inputs'])))
 shot['text']=lines[0];f=q/(gid+'.txt');f.write_bytes('\n'.join([prefix,*lines,suffix]).encode())
 g.update(prefix=prefix,suffix=suffix,promptPath=f.as_posix(),promptSha256=sha(f))
vu=VisualUsage(Path.cwd(),(q/'preview.json').resolve(),b)
for path,x in use.items():vu.files[path]=x
plan['visualUsage']=vu.files
sc.require_compiled(plan);sc.require_storyboard(b)
save(q/'preview.json',b);save(w/'newrefs.json',assets)
print(sha(q/'preview.json'))

