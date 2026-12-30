"""Prepare the local action study in the episode player; do not publish or upload it."""
from pathlib import Path
from geo import HERE,OUT,ROOT
from fight import CUTS,FPS,DURATION
import json,hashlib,shutil,sys,cv2,subprocess as sp
P=HERE.parent
W=P.with_name(P.name+'_wide')
def relative(p):return p.relative_to(ROOT).as_posix()
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(p,d):
    tmp=p.with_suffix('.part')
    tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    tmp.replace(p)
def href(folder,version):
    return '/episode-preview?path='+relative(folder)+'&v='+version
def video_data(path):
    v=json.loads(sp.check_output(['ffprobe','-loglevel','error','-show_streams','-show_format','-of','json',str(path)]))
    stream=v['streams'][0]
    assert abs(float(stream['duration'])-DURATION)<.01 and int(stream['nb_frames'])==round(DURATION*FPS)
    return stream['width'],stream['height'],len(v['streams'])
items=[
    (0.,.481,'红叶过眉','一片红叶从眼前飘过，少年听见右手边的灌木响了。'),
    (CUTS[1],2.208,'青魈现身','一只披着青叶的小妖蹿上石阶，压低身子，盯住剑客。'),
    (CUTS[2],3.18,'架剑','青魈扑面，少年竖剑接住，后腿屈膝卸力。'),
    (3.567,4.148,'藏身剑下','身后的赤魈离地，少年压低重心，让它从头顶扑空。'),
    (4.433,4.683,'挑开','少年顺势送肩起剑，将迎面转身的赤魈挑开。'),
    (5.377,5.91,'斩落','青魈从高处掠过。少年追一步劈下，赤魈化成一阵红叶。'),
    (6.389,7.15,'回身再挡','青魈从另一边折返，少年转身接住第二扑。'),
    (7.364,7.752,'蹬退','少年收剑提膝，趁青魈再次上前，一脚蹬开。'),
    (8.28,8.578,'收势','青魈弹落在地。少年踏稳，重新将剑尖指向它。'),
    (CUTS[3],10.284,'对峙','剑锋挑起，少年没有追。'),
    (CUTS[4],11.178,'借风','青魈伏身蓄力，四散的树叶在它身边回旋。'),
    (CUTS[5],12.091,'低头让刃','两道风刃横过林道。少年俯身避开，借势蹬地。'),
    (CUTS[6],13.211,'腾空','手腕翻转，剑锋在头顶蓄势。'),
    (CUTS[7],13.948,'破风','青魈第二次跃起，正迎上从半空劈落的剑。'),
    (14.169,14.45,'落地','青叶散开，少年以前脚制动，后脚跟上。'),
    (CUTS[8],17.697,'接叶','少年缓缓起身，翻平剑脊，接住飘下的红叶。')]
def pack(source,folder,wide=False,quick=False,link=None):
    width,height,n=video_data(source)
    assert n==(1 if quick else 2)
    key=sha(source)
    rev=key[:12]
    dst=folder/'_internal'/rev
    dst.mkdir(exist_ok=True,parents=True)
    video=(dst if quick else folder)/(('wide_' if wide else 'grove_')+rev+'.mp4')
    if not video.exists():
        tmp=video.with_suffix('.partial')
        shutil.copyfile(source,tmp)
        tmp.replace(video)
    assert sha(video)==key
    cv=cv2.VideoCapture(str(video))
    out=[]
    for i,(t,when,name,note) in enumerate(items):
        cut=1+sum(t>=c-1e-6 for c in CUTS[1:-1])
        frame=dst/f'frame_{i+1:02d}.jpg'
        cv.set(cv2.CAP_PROP_POS_FRAMES,round(when*FPS))
        ok,f=cv.read()
        assert ok
        if i==5:
            cv2.imencode('.jpg',f,[cv2.IMWRITE_JPEG_QUALITY,95])[1].tofile(str(dst/'cover.jpg'))
        img=cv2.resize(f,(720,324),interpolation=cv2.INTER_AREA)
        cv2.imencode('.jpg',img,[cv2.IMWRITE_JPEG_QUALITY,91])[1].tofile(str(frame))
        out.append(dict(chapter='s32' if i<9 else ('s33' if i<15 else 's34'),shot='st'+str(i+1),title=f'{i+1:02} · {name}',note=note,detail=note,t=t,end=items[i+1][0] if i+1<len(items) else DURATION,subtitle='',referenceUse='review-only',badge='固定全景' if wide else f'镜头 {cut:02} · 三维动画',image=relative(frame)))
    cv.release()
    label='无声动作小样' if quick else ('固定全景' if wide else '电影机位')
    title='一叶惊锋 · '+label
    data=dict(version=3,part='ep03',title=title,tagline=f'林间遭遇战　/　原创剑客　/　程序三维动画　/　{width} × {height}　60 fps　18 秒',lang='zh',items=out,
       chapters=[dict(id='s32',t=0.,title='夹击'),dict(id='s33',t=CUTS[3],title='风刃'),dict(id='s34',t=CUTS[8],title='接叶')],
       video=relative(video),duration=DURATION,sha256=key,editVersion=rev,navigation=[] if not link else [link],
       notes=[dict(title='动作试片',items=['全程一个固定机位，便于慢放观察脚步、剑路和两只小妖的位置。' if wide else '从 2.50 秒到 9.43 秒保持同一机位连续跟拍，可以从头看到两只小妖如何夹击。','画面由三维模型和骨骼动画逐帧渲染。' + ('此版只看动作，未混音。' if quick else '音效从项目已有的同期声中剪辑，未加配乐。')])])
    save(folder/'preview.json',data)
    print('http://127.0.0.1:8766'+href(folder,rev),relative(video),flush=True)
    return rev
if __name__=='__main__':
    if 'quick' in sys.argv:
        pack(OUT/(OUT/'quick.txt').read_text()/'motion.mp4',P,quick=True)
    else:
        m=OUT/'master.mp4';w=OUT/'wide.mp4'
        pack(w,W,True,link=dict(label='看电影机位',href=href(P,sha(m)[:12])))
        pack(m,P,link=dict(label='看固定全景',href=href(W,sha(w)[:12])))
