"""Compare, without modifying, the 082 frames, the failed 084 and 085 staging."""
from pathlib import Path
import hashlib
import json

import av
import cv2
import numpy as np

B=Path(__file__).resolve().parent.relative_to(Path.cwd())
E=B.parents[2]
Q=Path('.audit/scene_shots/ep01_085')
Q.mkdir(parents=True,exist_ok=True)
def read(p):
    return json.loads(Path(p).read_bytes())
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,img):
    assert cv2.imwrite(str(Q/(p+'.jpg')),img,[cv2.IMWRITE_JPEG_QUALITY,94])
def tiles(p,frames,cols,w,bounds=(0,0,1280,720),tag=''):
    x,y,r,b=bounds
    h=round(w*(b-y)/(r-x))
    result=np.zeros(((h+19)*((len(frames)+cols-1)//cols),w*cols,3),np.uint8)
    for i,(n,img) in enumerate(frames.items()):
        top=(i//cols)*(h+19)
        left=(i%cols)*w
        result[top+19:top+19+h,left:left+w]=cv2.resize(img[y:b,x:r],(w,h),interpolation=cv2.INTER_AREA)
        cv2.putText(result,f'{tag} {n}',(left+4,top+14),cv2.FONT_HERSHEY_SIMPLEX,.48,(255,255,255),1,cv2.LINE_AA)
    put(p,result)
def decoded(path,first,last):
    with av.open(str(path)) as m:
        v=m.streams.video[0]
        assert v.average_rate==24
        m.seek(int((first-2)/24/v.time_base),stream=v)
        expected=first
        for f in m.decode(video=0):
            n=round(f.pts*f.time_base*24)
            if n<first:continue
            assert n==expected
            yield n,f.to_ndarray(format='bgr24')
            expected+=1
            if expected>=last:break
        assert expected==last

P=E/'previews'
original=read(P/'ep01_hall082_cut/preview.json')
v82=original['video']
source=read(B/'sources.json')
staged=read(B/'rehearsal.json')
assert sha(v82)==source['unchanged']==original['sha256']
assert sha(B.parent/'hall084/edit/trial.mp4')==source['earlier']
assert sha(B.parent/'hall077/blocking.blend')==staged['sha256']
assert source['at24fps']==[3855,4283]==staged['range']
first,cut=staged['range']
doc=read(source['destination'])
full=read(P/'ep01_hall085_story/audio_preview.json')
group,=doc['seedance']['groups']
assert group['seconds']==18 and cut-first==428 and staged['frames']==432
assert sha(source['destination'])==source['manifest']
assert sha(B/'east.blend')==group['space']['sha256']
assert sha(group['promptPath'])==source['prompt']==group['promptSha256']
assert sha(doc['audio'])==doc['sha256']==source['audio']
assert sha(full['audio'])==full['sha256']==source['source']['sha256']
assert full['kind']==doc['kind']=='storyboard'
assert len(doc['items'])==6 and len(group['shots'])==6 and len(group['inputs'])==15
for ref in group['inputs']:
    origin=source['inputs'][ref['tag']]
    assert ref['sha256']==sha(ref['path'])==origin['sha256']==sha(origin['path'])
assert len(set(r['sha256'] for r in group['inputs']))==15
assert [r['shot'] for r in doc['items']]==[f'st{n}' for n in range(12,18)]
assert [int(round(r['t']*24)) for item in doc['items'] for r in item['frames']]==staged['story']
for video in [doc,full]:
    for item in video['items']:
        assert item['t']<item['end'] and Path(item['image']).is_file()
        for frame in item.get('frames',[]):
            assert Path(frame['image']).is_file() and item['t']<=frame['t']<item['end']
    for cue in video['cues']:
        assert 0<=cue['t']<cue['end']<=video['duration']+.01
src=read(E/'_internal/scene_shots/c7192064a751/s2.json')['takes']
for key,signed in source['originals'].items():
    assert sha(src[key]['video'])==signed==src[key]['videoSha']

# Compare landmarks against the two attendants, in original pixel coordinates.
earlier=dict(decoded(v82,3324,3408))
plate=cv2.imread(source['inputs']['@图片1']['path'])
matches=[]
for name,x,y,w,h in [('white vase',643,180,70,91),('inside lattice',780,215,35,77),('opening',872,244,72,69),('wooden post',974,40,36,49)]:
    res=cv2.matchTemplate(earlier[3382],plate[y:y+h,x:x+w],cv2.TM_CCOEFF_NORMED)
    _,r,_,(tx,ty)=cv2.minMaxLoc(res)
    assert r>.8 and -51<tx-x<-24
    matches.append(dict(name=name,plate=[x,y,w,h],old=[tx,ty,w,h],correlation=round(r,4)))
tiles('firstEntry',{n:earlier[n] for n in [3324,3330,3333,3336,3339,3342,3346,3351,3355,3359,3363,3367,3371,3381,3393,3407]},4,407,(569,0,1140,602),'082')
tiles('fullEntrance',earlier,9,182,(686,60,997,596),'')
landmarks={f'082 f{n}':earlier[n] for n in [3336,3356,3382,3407]}
landmarks['plate 1']=plate
landmarks['085 f390']=cv2.imread(str(B/'story/390.png'))
tiles('sameRoom',landmarks,2,733,(558,0,1278,619))

# Index and examine every old frame, including each cut on both sides.
selected={}
prev=None
changes=[]
blocks={}
sheets=[]
for n,im in decoded(v82,first-1,cut+13):
    if n in [3854,3855,3899,3950,3997,3998,4067,4083,4084,4108,4133,4134,4196,4197,4222,4242,4260,4282,4283,4284,4289,4295]:
        selected[n]=im
    if first<=n<cut:
        blocks[n]=im
        if len(blocks)==72 or n==cut-1:
            filename=f'uncut{len(sheets)}'
            tiles(filename,blocks,8,208)
            sheets.append(dict(file=filename,first=min(blocks),last=max(blocks)))
            blocks={}
    gray=cv2.resize(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(320,180),interpolation=cv2.INTER_AREA)[:155]
    if prev is not None:
        change=cv2.absdiff(gray,prev)
        changes.append([n,round(float(np.mean(change)),3),round(float(np.mean(change>33)),4)])
    prev=gray
boundaries=[n for n,mean,_ in changes if mean>30]
assert boundaries==[3855,3998,4084,4134,4197,4283],boundaries
tiles('oldCuts',{n:selected[n] for cut_at in boundaries for n in [cut_at-1,cut_at]},2,525,tag='082')
tiles('hands',{n:selected[n] for n in [4283,4284,4289,4295]},2,477,(455,310,1005,720),'082')
for n in [3854,4283]:
    still=cv2.imread(str(B/'source'/f'frame{n}.png'))
    assert np.mean(cv2.absdiff(still,selected[n]))<1.2

frames={n:cv2.imread(str(B/'story'/f'{n:03}.png')) for n in staged['story']}
# Only compare an unoccluded strip and fixed landmarks, never the moving limbs.
def motion(x,y,r,b):
    ref=frames[0][y:b,x:r]
    values=[]
    for img in frames.values():
        score=cv2.matchTemplate(img[y-3:b+3,max(x-3,0):r+3],ref,cv2.TM_CCOEFF_NORMED)
        _,rmax,_,(dx,dy)=cv2.minMaxLoc(score)
        delta=cv2.absdiff(ref,img[y:b,x:r])
        values.append((int(delta.max()),float(delta.mean()),rmax,max(abs(dx-min(x,3)),abs(dy-3))))
    return dict(region=[x,y,r,b],maximum=max(v[0] for v in values),meanMax=round(max(v[1] for v in values),5),
                correlationMin=round(min(v[2] for v in values),6),pixelShift=max(v[3] for v in values))
static=dict(nearest=motion(1100,100,1260,600),balcony=motion(0,161,131,563),vase=motion(643,193,676,244))
for k in ('nearest','balcony','vase'):
    # A fixed edge can differ by a few anti-aliasing levels. Reject displacement or contrast changes.
    assert static[k]['pixelShift']==0 and static[k]['meanMax']<.5 and static[k]['correlationMin']>.999,(k,static[k])
for k in [0,1]:
    keys=([0,96,135,158,209,235,245,266,289,303,312,336] if k==0 else [352,363,375,384,390,396,402,408,414,417,423,426])
    tiles(f'revised{k}',{n:frames[n] for n in keys},3,510,tag='085')
tiles('steps',{n:cv2.imread(str(B/'checks'/f'door{n}.png')) for n in [362,375,381,388,392,396,401,405,409,413]},5,318,(431,8,1172,715),'085')
data={v['frame']:v for v in staged['path']}
assert all(v['porter']==data[0]['porter'] for v in data.values())
assert all(v['guest']==data[0]['guest'] for k,v in data.items() if k<=307)
assert all(v['leaf']==0 for k,v in data.items() if k<=362 or k>=413)
assert all(v['leaf']==1 for k,v in data.items() if 375<=k<=404)
assert data[426]['opening']==1 and data[413]['opening']==0
inside=[]
for side in (0,1):
    contact=next(k for k,v in data.items() if v['footprints'][side][0]>1.202+.15 and v['footprints'][side][2]<=.270)
    assert 4.07+.15<data[contact]['footprints'][side][1]<5.67-.15
    assert contact<404
    inside.append(contact)
out=dict(shoot='HallReturn01',scope='排练及原试剪，未生成新条，无回片验收',inputs=source,
         script=sha(Path(__file__)),landmarkComparison=matches,comparedFrame=3382,observedCuts=boundaries,
         continuity=[row for row in changes if row[0] in boundaries],
         scannedFrames=[3854,4295],originalSheets=sheets,storyCount=len(frames),cut=[first,cut],
         staticRegions=static,footPlacement=inside,closing=[404,413],openPurse=426,
         estimate=dict(quoted=False,perSecondExample=src['5c37f3c8']['credits']/src['5c37f3c8']['generatedSeconds'],seconds=18))
(B/'comparison.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('cuts',boundaries,'static',static,'steps',inside,'references',len(group['inputs']),'story',len(frames))
