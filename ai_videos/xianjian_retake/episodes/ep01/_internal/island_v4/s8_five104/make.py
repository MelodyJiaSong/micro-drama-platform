from pathlib import Path
import sys,json,base64,hashlib,subprocess as sp,copy
w=Path(__file__).resolve().parent.relative_to(Path.cwd());d=w.parents[2];a=d/'_internal/input_completion';q=d/'previews/local_ep03_s8_five104';old=d/'previews/local_ep03_s8'
sys.path.insert(0,str(Path.cwd()))
def read(f):return json.loads(f.read_bytes())
def save(f,data):f.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(f):return hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()
q.mkdir(exist_ok=True)
z=read(old/'audio_preview.json')
assert sha(old/'audio_preview.json')=='b691ee82e95d77754c9e0dae6e00af6ff83ab65f5670078cdb04623fae35fc26'
from tools import seedance_schema as sc
from tools.asset_registry import CATALOG
dr=d.parents[1];reg=read(dr/CATALOG);db={x['id']:x for x in reg['assets']}
plan=z['seedance'];groups=plan['groups'];items=z['items']
for x in [groups,items]:x.insert(2,copy.deepcopy(x[2]))
rows=read(w/'layouts/ep03_s8/projection.json')
items[2].update(title='伸手试路',detail=rows[2]['detail'])
src=Path(z['audio']);assert sha(src)==z['sha256']
aud=q/'s8.wav'
sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',src,'-af','atrim=end=5.083333333,apad=pad_dur=3.5','-ar','48000',w/'head.wav'],check=True)
sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',w/'head.wav','-i',src,'-filter_complex','[1:a]atrim=start=5.083333333,asetpts=PTS-STARTPTS[tail];[0:a][tail]concat=n=2:v=0:a=1','-ar','48000',aud],check=True)
z.update(audio=aud.as_posix(),sha256=sha(aud),duration=z['duration']+3.5)
plan['cutSha256']=sha(aud)
layout=w/'layouts/ep03_s8/layout.blend';h=sha(layout)
def fields(f):return dict(path=f.as_posix(),sha256=sha(f))
def link(x):return {k:x[k] for k in ('id','sha256','version')}
geo=dict(db['s38_layout'],id='ep03_s8_five104_layout',subject='ep03_s8_five104',**fields(layout))
bg=db['asset_6e7665ae811119e0'];assert sha(bg['path'])==bg['sha256']
assets=[geo];use={};views={r['id']:sha(w/r['id']/'plate.jpg')for r in rows}
locks=['b3012cdcc072 5db8d12f9136 ce499f011e90','393dd86af0e9 dd9b431ff922 4c336091bdfd','c543ac378c22 3d811c98f73b 9dd0b8d04791','1577a27b125a b5aa0e527470 dd61287b0a5e','0ffc6d8e7134 53591afce82b 913a9240b758']
actions=[
['沿岸边石径收步，转身回望刚走过的水路。','余光瞥见路边苔石上的一列朱字，转头朝向画右的刻字面。','目光停在首字，身体微微前倾。'],
['在左边俯身，手和肩都避开字列。','从上而下辨认四个字，轻声念「仙灵洞天？」尾音微扬。','合唇抬眼，望向通往林中的石径。'],
['朝画左的石径探身，右手掌心向前。','手掌在空中突然受阻，指腹轻压，肘部弯曲，重心被推回后脚。掌前掠过一圈极淡的水纹。','手掌收回胸前，带着疑惑稳住身体。'],
['右手从胸前慢慢放下，视线仍落在方才触到的空处。','林中传来一声水响。他突然止步，侧耳分辨方向。','屏息半拍，先把视线移向画右。'],
['循着水声，眼睛先往画右看。','头与肩依次转向水声，透过桃枝寻找动静。','停在他凝神望向水面的眼神上，暂不揭示水声来源。']]
for j,(g,it,r) in enumerate(zip(groups,items,rows),1):
 st=r['id'];key=r['key'];gid='ep03_'+key;folder=w/st
 if j>=4:it['t']+=3.5;it['end']+=3.5
 if j==3:it['end']=it['t']+3.5
 it.update(key=key,shot=st,image=(folder/'blocking.jpg').as_posix())
 g.update(id=gid,title=it['title']);spec=g['promptSpec'];spec.update(id=gid);body=spec['shots'][0];shot=g['shots'][0];shot['item']=j
 space=g['space'];space.update(layout=layout.as_posix(),sha256=h,place='EP03_S8_桃林石径')
 space['master'].update(view=st,views=views,anchors=r['anchors'],layoutSha256=h)
 a0=r['actors'][0];face=a0['face'];dist=r['dist']+a0['y']
 pos=f"李逍遥（蓝圆）站在岸边石径上，距画左{a0['feet'][0]/12.8:.0f}%，离机位{dist:.2f}米，面向{face}，桃树在左，树桩在右后方。"
 shot['staging'].update(key=key,camera=st.upper(),positions=pos,contacts={'李逍遥':'桃林石径'})
 first=['踏上实地，右侧有一块天然青石。','正俯身看石上的朱字。','望向前路，右手刚离开腰侧。','右手收在胸前。','刚刚听到水响，眼神转向画右。'][j-1]
 body.update(key=key,scene='仙灵洞天，雨后桃林的岸边石径。',frameZero=pos+first,positions=pos,camera=f"镜心高{r['eye']:.2f}米，等效{r['lens']:.1f}毫米，焦距落在{dist:.2f}米处。"+['中景轻跟，石沿和人脸同框。','左肩后近景，刻字面迎向来人，竖排阴刻朱字「仙灵洞天」自上而下四字同时清晰入画，手指不遮挡。','侧面中景，手掌前留出试探的空间。','稳定中景，停在听见水声的反应上。','近景缓推至眼神。'][j-1],endFrame=actions[j-1][-1])
 body['actors'][0]['performance']='读出疑问，声音轻，尾音略扬。' if j==2 else '闭口，用眼神、呼吸和重心转移表现反应。'
 body['sound']=['鞋底落在湿石上，林间有风。','近处仅青年声音，远处风过树梢。','袖口擦响，受阻一刻短促低鸣，不说话。','约第1秒画右林后传来一次清楚的拨水声，随后安静。','水声余韵消退，近处只剩呼吸。'][j-1]
 if j==2:body['dialogue'][0].update(startMs=850,endMs=2820)
 body['beats']=[dict(startMs=lo,endMs=hi,action=act,movement=m) for lo,hi,act,m in zip([0,800,3100],[800,3100,4000],actions[j-1],[pos,['沿石径收步转身','保持在字列左侧','前脚承重，受阻后退回后脚','脚下不动，侧耳转头','视线先行，肩颈跟随'][j-1],'身体重心落稳，保持下一镜视线。'])]
 refs={}
 for ref in g['inputs']:
  slot=ref['slot']
  if slot in ['plate','overhead','blocking']:
   f=folder/(slot+('.png' if slot=='overhead' else '.jpg'))
   assert sha(f).startswith(locks[j-1].split()[['plate','blocking','overhead'].index(slot)])
   entry=copy.deepcopy(db[ref['asset']]);entry.update(id=gid+'_r104_'+slot,subject='v104_'+gid,title=gid+' '+it['title']+' · '+ref['role'],sources=list(map(link, [bg,geo] if slot=='plate' else [geo] if slot=='overhead' else [refs['plate'],refs['overhead']])),**fields(f))
   if 'shot' in entry:entry.update(shot=key)
   assets.append(entry);refs[slot]=entry
   ref.update(asset=entry['id'],bytes=f.stat().st_size,**fields(f))
   shot['inputViews'][dict(plate='plate',overhead='camera',blocking='figures')[slot]]=sha(f)
  if ref['kind']=='image':use[ref['path']]=dict(kind='image',sha256=ref['sha256'],referenceUse='generation-reference',purpose=ref['purpose'])
 f=folder/'audit.png';shot['overhead'].update(bytes=f.stat().st_size,**fields(f));use[f.as_posix()]=dict(kind='image',sha256=sha(f),referenceUse='preview-only',purpose='board')
 prefix,lines,suffix=sc.render(sc.Prompt.model_validate(spec),sc.Uploads.model_validate(dict(inputs=g['inputs'])))
 shot['text']=lines[0];f=q/(gid+'.txt');f.write_bytes('\n'.join([prefix,*lines,suffix]).encode())
 g.update(prefix=prefix,suffix=suffix,promptPath=f.as_posix(),promptSha256=sha(f))
plan['visualUsage']=use
sc.require_compiled(plan)
save(q/'audio_preview.json',z);save(w/'newrefs.json',assets)
print('OK',z['duration'])
