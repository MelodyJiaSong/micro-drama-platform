"""Index the same 43 seconds in both local players. No upload or production writeback."""
from geo import HERE,OUT,ROOT
from choreo import FPS,END
import json,hashlib,shutil,sys,cv2,subprocess as sp
P=HERE.parent
W=P.with_name(P.name+'_top')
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
    assert abs(float(stream['duration'])-END)<.001 and int(stream['nb_frames'])==round(END*FPS)
    assert len(v['streams'])==1 and stream['r_frame_rate']==str(FPS)+'/1'
    return stream['width'],stream['height']
# Mark the anticipation before each event. Thumbnails instead show the contact or the evasion.
items=[
 (0.,1.43,'林道遇袭','一圆一尖，两只小怪从林道两侧靠过来。'),
 (1.60,2.09,'撞胸','圆怪斜扑到胸前。白模被撞得向后连退，剑还没抬起来。'),
 (2.92,3.52,'接第二扑','尖怪紧跟着跃起。白模沉肩，竖剑挡住，再向外卸开。'),
 (4.32,4.89,'错身闪开','圆怪再次前扑。白模向画面前方换步，让它从背后扑空。'),
 (5.42,6.27,'追斩落空','尖怪向后跳开。白模追得太深，剑尖落在空处。'),
 (6.64,7.72,'两面受敌','白模收回持剑臂，转身时两只小怪已经一前一后。'),
 (7.88,8.22,'架剑外推','尖怪抢先扑脸。白模撑住剑身，将它推开。'),
 (8.58,9.07,'低头让扑','另一只从背后起跳。白模压低重心，圆怪越过头顶。'),
 (9.33,9.70,'转腕上挑','白模蹬地起身，剑锋向上挑起圆怪。'),
 (10.10,10.96,'追步劈落','白模向前补一步，趁圆怪落下时将它劈倒。'),
 (11.37,12.07,'回身格挡','尖怪从左侧追到，白模转髋架住这一扑。'),
 (12.38,12.76,'提膝蹬开','白模先收腿，再蹬出一脚，迫使尖怪后退。'),
 (13.70,15.28,'扫空','白模逼近后横扫，尖怪跳过剑锋，落到白模另一侧。'),
 (15.70,16.71,'转身迎击','白模回头换脚，迎上尖怪的下一扑。'),
 (16.90,17.12,'向上卸力','剑锋向上送，尖怪离开地面。'),
 (17.47,17.87,'弓步短刺','趁尖怪落下，白模压低身体，向前递出一剑。'),
 (18.82,19.78,'大怪入场','两只小怪先后倒下。披甲大怪从右边树后跃入林道。'),
 (20.03,20.28,'落地震退','大怪落地，白模退一步稳住身体。'),
 (20.65,21.31,'硬接头一鞭','长藤绷直，白模用剑身接住，肩和脚一起向后退。'),
 (22.05,22.74,'俯身躲横抽','大怪把藤甩到头颈高度。白模屈髋低头，让藤擦过。'),
 (23.23,23.81,'跃过低扫','长藤贴地反扫。白模双脚离地，收膝越过。'),
 (24.26,24.98,'侧闪纵劈','藤从上方砸下。白模侧身跨出原来的落点。'),
 (25.39,26.66,'抢进劈甲','趁长藤还来不及收回，白模追到近处，一剑劈在甲片上。'),
 (27.28,27.94,'顶住冲撞','大怪前冲，白模立剑撑住，双腿弯下卸力。'),
 (28.72,29.38,'推开反击','白模推开大怪，往前追了一剑。'),
 (30.80,31.94,'起风','大怪张开甲片，地面碎屑开始打旋。'),
 (32.39,32.94,'双手挡风','白模改用双手撑剑，迎着风压弯下前腿。'),
 (33.83,34.91,'被迫后滑','第二阵风压过来，双脚向后滑，在地面留下两道痕迹。'),
 (35.70,36.68,'逆风抢步','风势转弱。白模先压身，再连续蹬地加速。'),
 (37.05,37.52,'起跳破甲','白模起跳，剑举过头顶，在下落时劈开正面甲片。'),
 (37.83,38.05,'落地卸力','前脚先着地，膝盖弯下，剑随惯性下沉。'),
 (38.47,39.03,'避开回抽','大怪抽回长藤。白模蹬地撤身，甲片下的白色核心露出来。'),
 (39.53,40.18,'横斩核心','白模跨回攻击范围，转腰横切暴露的核心。'),
 (40.33,41.96,'收剑','大怪失去支撑，甲片塌下。白模等长藤落地才垂下剑尖。')]
chapters=[(0,'双怪突袭'),(7.88,'前后夹击'),(13.70,'换位反扑'),(18.82,'大怪入场'),(20.65,'连躲三鞭'),(25.39,'近身撞甲'),(30.80,'风压后滑'),(35.70,'跳劈破甲')]
def pack(source,folder,other,peer,high=False):
    width,height=video_data(source)
    key=sha(source)
    rev=key[:12]
    dst=folder/'_internal'/rev
    dst.mkdir(exist_ok=True,parents=True)
    video=folder/(('overhead_' if high else 'duel_')+rev+'.mp4')
    if not video.exists():
        tmp=video.with_suffix('.partial')
        shutil.copyfile(source,tmp)
        tmp.replace(video)
    assert sha(video)==key
    cv=cv2.VideoCapture(str(video))
    out=[]
    for i,(t,when,name,note) in enumerate(items):
        chapter=sum(t>=c for c,_ in chapters)+31
        frame=dst/f'frame_{i+1:02d}.jpg'
        cv.set(cv2.CAP_PROP_POS_FRAMES,round(when*FPS))
        ok,f=cv.read()
        assert ok
        if i==29: cv2.imencode('.jpg',f,[cv2.IMWRITE_JPEG_QUALITY,95])[1].tofile(str(dst/'cover.jpg'))
        img=cv2.resize(f,(640,320),interpolation=cv2.INTER_AREA)
        cv2.imencode('.jpg',img,[cv2.IMWRITE_JPEG_QUALITY,91])[1].tofile(str(frame))
        out.append(dict(chapter=f's{chapter:02}',shot='st'+str(i+1),title=f'{i+1:02} · {name}',note=note,detail=note,t=t,end=items[i+1][0] if i+1<len(items) else END,subtitle='',referenceUse='review-only',badge='俯看走位' if high else '连续跟拍',image=relative(frame)))
    cv.release()
    label='俯看走位' if high else '侧面跟拍'
    title='林道遇袭 · '+label
    data=dict(version=3,part='ep03',title=title,tagline=f'白模动作试片　／　全程一个长镜头　／　43 秒　60 fps　／　无声',lang='zh',items=out,
       chapters=[dict(id=f's{i+32}',t=t,title=title) for i,(t,title) in enumerate(chapters)],
       video=relative(video),duration=END,sha256=key,editVersion=rev,navigation=[dict(label='看侧面跟拍' if high else '俯看走位',href=href(other,sha(peer)[:12]))],
       notes=[dict(title='动作复看',items=['试片用白色关节人和几何怪物对打。全程无声，两个机位共用一套动作。','选下方的动作节点，可以从出招前开始看。第 19 秒大怪登场，第 37 秒起跳。'])])
    save(folder/'preview.json',data)
    print('http://127.0.0.1:8766'+href(folder,rev),relative(video),flush=True)
    return rev
if __name__=='__main__':
    m=OUT/'motion.mp4';w=OUT/'overhead.mp4'
    pack(m,P,W,w)
    pack(w,W,P,m,True)
