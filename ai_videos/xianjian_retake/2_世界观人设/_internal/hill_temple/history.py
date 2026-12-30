"""原版支路核验与试剪逐镜证据。只读原实机和已存在的剪辑，不合成影片。"""
from explore import *
from PIL import ImageDraw
import cv2
from fractions import Fraction
def link(p):
    return {'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)}
def artifact():
    for card,(checkpoint_id,_,_) in SEEDS.items():
        f=checkpoint(checkpoint_id)
        c=W/'game/checkpoints'/f.name
        c.parent.mkdir(parents=True,exist_ok=True)
        if not c.exists():shutil.copyfile(f,c)
        assert sha(c)==sha(f)
    # 近察枯木、矮几与白瓶，进两处岔路，分别向井、几、瓶、香炉搜寻
    for name,card,coords in [('spur','temple',[(58,10),'2x',(60,9),'1x',(64,34),(86,44),(113,63),(135,65),'3x',(136,66),'0x','3x',(137,67),'2x',(138,66),'1x',(138,65),'1x',(132,77)]),
        ('props','shrine_hall',[(47,11),'1x',(40,10),'2x',(39,6),'0x',(38,13),'0x',(44,0),'2x',(45,-2),'2x',(50,-3),'2x',(52,-4),'1x',(54,14)]),
        ('sign','hill',[(18,0),(14,0),'1x',(17,0),(19,1),(19,5),(19,7)])]:
        dest=W/'game'/name
        if dest.exists():continue
        seen=set(map(tuple,read(W/'game/sweep'/card/'grid.json')['seen']))
        cmd=[]
        with Game(SEEDS[card][0])as g:
            pos=co(g.call('R\nG....'))
            for point in coords:
                steps=point if isinstance(point,str) else go(pos,min(seen,key=lambda p:((p[0]-point[0])**2+(p[1]-point[1])**2,p)),seen)
                if steps:
                    cmd.append(steps)
                    r=g.call('G'+steps+'....')
                    pos=co(r)
                    assert r['map']==SEEDS[card][1]
        play(dest,SEEDS[card][0],cmd)
def boards():
    p=D/'episodes/ep01/previews/ep05_sword_v8/preview.json'
    index=read(p)
    movie=ROOT/index['video']
    assert index['sha256']==sha(movie)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,nb_frames,r_frame_rate,duration','-of','json',movie]))['streams'][0]
    rate=Fraction(probe['r_frame_rate'])
    folder=W/'evidence/v8';folder.mkdir(parents=True,exist_ok=True)
    cap=cv2.VideoCapture(str(movie));cap.set(cv2.CAP_PROP_N_THREADS,2)
    batch={}
    for i,(item,unit) in enumerate(zip(index['items'],read(W/'evidence/v0/units.json'))):
        shot=unit['key'];n=int(shot[6])
        assert 's'+str(n+52)+'_'+shot.split('_')[-1]==item['key']
        # 严格沿原视频帧裁取，不取缩略图、不伪造帧号
        frame=round((item['t']+item['end'])*.5*float(rate))
        assert item['t']<=frame/float(rate)<item['end']
        cap.set(cv2.CAP_PROP_POS_FRAMES,frame)
        ok,bgr=cap.read()
        assert ok and int(cap.get(cv2.CAP_PROP_POS_FRAMES))==frame+1
        rgb=cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB)
        Image.fromarray(rgb).save(folder/(shot+'.png'))
        sample=cv2.resize(rgb,(480,270),interpolation=cv2.INTER_AREA)
        batch[shot]=(sample,dict(frame=frame,sec=float(frame/rate),shot=shot,sourceShot=item['key'],span=[item['t'],item['end']],original=link(ROOT/item['original']),previewOnly=item['referenceUse']=='preview-only',frameFile=link(folder/(shot+'.png')),note=item['detail']))
    cap.release()
    for name,keys,cols in [('all',list(batch),4),('hill',list(batch)[:8],2),('temple',list(batch)[8:],3),('shrine_hall',list(batch)[9:18],3)]:
        im=Image.new('RGB',(480*cols,270*((len(keys)+cols-1)//cols)))
        img=folder/(name+'.png')
        for i,key in enumerate(keys):
            im.paste(Image.fromarray(batch[key][0]),((i%cols)*480,(i//cols)*270))
        im.save(img)
        im=Image.open(img)
        matches=[]
        for i,key in enumerate(keys):
            x,y=(i%cols)*480,(i//cols)*270
            err=np.abs(np.array(im.crop((x,y,x+480,y+270)),float)-batch[key][0]).mean()
            matches.append(dict(tile=i+1,mae=float(err),**batch[key][1]))
        write(img.with_suffix('.json'),dict(source=link(movie),image=link(img),probe=probe,matches=matches,timing=link(p),selection='各镜中点最近完整帧；误差为缩至480×270的解码帧与PNG格逐通道MAE。',scope='第5集 v8 有声分镜试剪；不是区域内实拍成片。殿内只借同一场戏的外景色温与人物交接，不作殿内实拍证据。'))
        if name=='all':im.resize((1280,900)).save(folder/'review.jpg',quality=93)
    print('v8',probe,len(batch))
if __name__=='__main__':
    artifact()
    boards()
