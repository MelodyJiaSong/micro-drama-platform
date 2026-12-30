"""Attach the final measured trajectory and the previous signed version to role notes."""
from floor import works,stage,home,link,doc,table,sha,bundle
from sleeve_distance import check
from measure_limbs import inspect
import numpy as np
import sys
def history(t,v,parts):
    target=t/'版本记录.md'
    text=target.read_text('utf-8-sig') if target.exists()else ''
    if '## '+v+' ·' in text:return
    title,_,old=text.partition('\n')
    title=title or '# '+t.name[6:]+' · 版本记录'
    if old:
        old=old.replace(' · 新排练',' · 旧排练').replace(' · 当前修订',' · 旧修订').replace('## 新排练','## 旧排练')
        old='## 此前排法与审查经过\n\n下列描述保留当时的判断。当前表演按本页开头的说明。\n\n'+old.strip()
    doc(target,'\n'.join([title,'','## '+v+' · 本次修订','',*parts,'',old]))
def saved(t,file,version):
    a=t/file
    b=t/'_internal/检查'/version/'审查时文件'/(file+'.txt')
    if a.is_file()and not b.exists():
        b.parent.mkdir(exist_ok=True,parents=True)
        with b.open('xb')as stream:stream.write(a.read_bytes())
    return b
def artifact(t,v):
    o=t/'Unity'/v
    zip=o/f'{t.name[:5]}_{v}_Unity.zip'
    return ['', '　'.join(link(t,x,label)for x,label in [(o/'说明.md','开包方法'),(zip,'独立工程'),(o/(t.name[:5]+'_Wide_Composite.mp4'),'彩色排练'),(o/(t.name[:5]+'_Wide_White.mp4'),'白模排练'),(o/'SHA256SUMS','封包清单')]),'','工程 SHA-256　'+sha(zip),'','清单 SHA-256　'+sha(o/'SHA256SUMS')]
def inputs(n,v):
    t=stage(n);o=bundle(n,v)
    body=np.loadtxt(o/'limbs.tsv',skiprows=1)[:,1:].reshape(-1,2,6,3)
    h=np.loadtxt(o/'ground.tsv',skiprows=1)
    assert len(body)==len(h)
    return t,o,body,h
def turning(n):
    from turn_log import story
    t=stage(n);version='turn05'
    old=saved(t,'版本记录.md','lesson04')
    assert old.exists()
    story(n)
    q=t/'版本记录.md';text=q.read_text('utf8')
    z='\n\n## 最早的排练与退回意见\n\n'+link(t,old,'上一轮改排记录原文')+'　'+link(t,t/'Unity/counter03/说明.md','首版资料')+'　'+link(t,t/'独立复审.md','原版审查')+'\n'
    doc(q,text.rstrip()+z)
def folds():
    n=2009;v='sleeve07'
    t,o,body,h=inputs(n,v)
    old=bundle(n,'reply06')
    last=saved(t,'支撑核查.md','reply06')
    orig=saved(t,'版本记录.md','reply06')
    distances=check(o,True)
    before=check(old)
    marker=t/'_internal/检查'/v/'双臂间距.tsv'
    marker.parent.mkdir(exist_ok=True,parents=True)
    table(marker,[['排练帧','左上臂到右上臂 m','左上臂到右前臂 m','左前臂到右上臂 m','左前臂到右前臂 m','上一版两前臂 m']]+[[k,*distances[k].round(6),round(before[k,-1],6)]for k in range(len(body))])
    compare=bundle(2010,'reply06')
    diff=[]
    for name,skip in [('motion.tsv',2),('limbs.tsv',1),('ground.tsv',1)]:
        vs=[np.loadtxt(x/name,skiprows=1) for x in [o,compare]]
        diff.append(float(abs(vs[0][-1,skip:]-vs[1][0,skip:]).max()))
    print('handover',diff)
    befored=before[27:51,-1].min()*1000
    afterd=distances[27:51,-1].min()*1000
    first='右手从下方收向左上臂，左前臂横在外面。得意够了，先把右腕从底下抽出，再向外跨步、空手比剑。'
    notes=[first,'',f'稳定抱臂的 U27–50，两条前臂的轴线最近相隔 {afterd:.1f} 毫米。上一轮只有 {befored:.1f} 毫米。轴距量的是骨架，袖子的厚度和手指搭得稳不稳还需看画面。','',f'“抱臂比剑”末帧与“挨敲护头”首帧逐列相减，跳过帧号和时钟。动作、双侧关节、着地表的最大差分别为 {diff[0]:.6f}、{diff[1]:.6f}、{diff[2]:.6f}。','',link(t,marker,'逐帧距离')+'　'+link(t,o/'limbs.tsv','关节原表')+'　'+link(t,compare/'limbs.tsv','下一段起手')+'　'+link(t,last,'旧版测量原文')]
    doc(t/'支撑核查.md','\n'.join(['# 抱臂比剑 · 双臂相让和下句接姿','',*notes]))
    history(t,v,[first,'',link(t,t/'支撑核查.md','交叉处和接姿测量')+'　'+link(t,t/'ref/修订后复玩.md','回到游戏复核')+'　'+link(t,t/'ref/右腕修订复玩.md','上轮复玩')+'　'+link(t,orig,'上轮记录原件'),*artifact(t,v)])
if __name__=='__main__':
    for a in sys.argv[1:]:
        if a=='2009':folds()
        elif a in ('2017','2018'):turning(int(a))
def toes():
    n=2006;v='toe10'
    t,o,body,h=inputs(n,v)
    old=bundle(n,'support09')
    oldnote=saved(t,'支撑核查.md','support09')
    orig=saved(t,'版本记录.md','support09')
    def leg(root):
        return np.loadtxt(root/'limbs.tsv',skiprows=1)[:,1:].reshape(-1,2,6,3)[:,1,4:6]
    cur,prev=leg(o),leg(old)
    diff=np.linalg.norm(np.diff(cur,axis=0),axis=-1)*1000
    olddiff=np.linalg.norm(np.diff(prev,axis=0),axis=-1)*1000
    contact=np.ptp(cur[45:58,1],axis=0)
    assert max(contact)<.0001 and np.max(abs(h[45:58,8]))<=.00001
    path=t/'_internal/检查'/v/'屈膝与脚尖.tsv'
    path.parent.mkdir(exist_ok=True,parents=True)
    table(path,[['U','右膝相邻帧距离 mm','右踝相邻帧距离 mm','上一版右膝 mm','上一版右踝 mm','右鞋最低点 m','左掌最低点 m']]+[[i,*diff[i-1].round(3),*olddiff[i-1].round(3),h[i,8],h[i,1]] for i in range(1,len(h))])
    inspect(n,v,True)
    first='试着往后逃时腿一软，左掌先撑住地。右膝保持弯曲，靴跟抬起，脚尖顶住地面。等手离地、身体起来才收后脚。'
    check=['## 靴底和右膝','',first,'',f'U45 至 U57 右靴最低点在地面，右踝三个坐标的极差均不超过 {1000*max(contact):.3f} 毫米。U54 到 U55 的右膝位移从 {olddiff[54,0]:.2f} 降为 {diff[54,0]:.2f} 毫米。右腿与鞋帮相接处另看侧面和白模。','',link(t,path,'每帧位移')+'　'+link(t,oldnote,'旧版支撑核查原文')]
    doc(t/'支撑核查.md',(t/'支撑核查.md').read_text('utf-8-sig').rstrip()+'\n\n'+'\n'.join(check))
    history(t,v,[first,'',link(t,t/'支撑核查.md','支点和右腿')+'　'+link(t,t/'ref/修订后复玩.md','本次复玩')+'　'+link(t,t/'ref/右踝复玩记录.md','前次复玩')+'　'+link(t,orig,'此前修订原文'),*artifact(t,v)])
