"""复核退走、起立与连续两句对白。只读已归包的求解结果。"""
from measure_limbs import inspect
from floor import works,stage,home,sha,table,doc,link,bundle
import numpy as np
from pathlib import Path
import shutil,sys
def motion(root):
    return np.loadtxt(root/'motion.tsv',skiprows=1)
def touch(root):
    return np.loadtxt(root/'ground.tsv',skiprows=1)
def mm(v):return f'{v*1000:.2f}'
def delta(a,k):
    return np.linalg.norm(np.diff(a[:,k:k+3],axis=0),axis=1)
def total(a,k,start,end):
    return np.linalg.norm(np.diff(a[start:end+1,[k,k+2]],axis=0),axis=1).sum()
def groundshift(a,h,k):
    y=h[:,7+k]
    on=(y[:-1]<=.0001)&(y[1:]<=.0001)
    dz=np.linalg.norm(np.diff(a[:,[23+3*k,25+3*k]],axis=0),axis=1)
    return dz[on].sum()
def history(n,d,v,last):
    base=d/'版本记录.md'
    backup=d/'_internal/检查'/last
    backup.mkdir(exist_ok=True,parents=True)
    title=works[n]['name']
    if base.exists() and v in base.read_text('utf8').splitlines()[2]:return
    prev=''
    if base.exists():
        archived=backup/'早期版本.md.txt'
        if not archived.exists():shutil.copyfile(base,archived)
        prev=archived.read_text('utf-8-sig').split('\n',1)[-1].replace(' · 当前修订',' · 早期修订').replace(' · 本次修订',' · 早期修订')
    note={2006:'上一版的左臂支撑已通过复验。回看撤步，发现右脚还压在地上就先横移。新排练让鞋底起离和腿收回同时发生，并让前脚先站牢。保留同一原作中跌跪、撑地和返回起站的先后。',2008:'前次坐起后两脚在地上滑回。现在先收膝，将脚跟带近，鞋底在骨盆前送前落定。支撑手抬起以后双脚仍保持位置。',2009:'抱臂转到亮相时，左肘曾在一帧内翻到肩后。让腕先从胸前解开，再沿身前绕到外侧，肘弯方向随臂展开。',2010:'两次肘部翻折均改成绕开面颊的弧线。一拍先缩肩，随后两手护住头。原片 F810 举起器物，F811 落下闪白，F814 护头。'}[n]
    ls=['# '+title+' · 修订记录','','## '+v+' · 新排练','',note,'',link(d,d/'支撑核查.md','接触与关节测量')+'　'+link(d,d/'ref/修订后复玩.md','修订后重新进入原作'),'']
    if n==2006:
        ls+=['上次复玩　'+link(d,d/'ref/flee128_c.mp4','第三次原速工作片')+'　'+link(d,d/'_internal/capture/flee128_c_复跑.tsv','第三次对照')+'　'+link(d,home/'takes/flee128_c/capture.json','采集来源')+'　'+link(d,backup/'试验前支撑核查.txt','前版测量'),'']
    for rev in [v,last]:
        o=bundle(n,rev);z=o/f'k{n}_{rev}_Unity.zip'
        ls+=['### '+rev+(' · 本轮' if rev==v else ' · 比较用'),'']
        ls+=['　'.join(link(d,x,label) for x,label in [(o/'说明.md','操作说明'),(z,'可编辑工程'),(o/f'k{n}_Wide_Composite.mp4','彩色'),(o/f'k{n}_Wide_White.mp4','白模'),(o/'motion.tsv','动作'),(o/'ground.tsv','接触'),(o/'limbs.tsv','关节'),(o/'SHA256SUMS','清单')] if x.is_file()),'','工程 SHA256　'+sha(z),'','清单 SHA256　'+sha(o/'SHA256SUMS'),'']
    if prev:ls+=['## 早期版本记录','',prev]
    doc(base,'\n'.join(ls))
def trial(n):
    d=stage(n);v={2006:'support09',2008:'wake06',2009:'reply06',2010:'reply06'}[n]
    last='support07' if n==2006 else 'inn05'
    o=bundle(n,v);prior=bundle(n,last)
    proof=d/'_internal/检查'/v/'重复测量.tsv'
    proof.parent.mkdir(exist_ok=True,parents=True)
    base=d/'支撑核查.md'
    title=works[n]['name']
    if n==2006:
        prev=proof.parent.parent/last/'试验前支撑核查.txt'
        if not prev.is_file():shutil.copyfile(base,prev)
    lengths=inspect(n,v,True)
    a=motion(o);h=touch(o);b=motion(prior);old=touch(prior)
    assert len(a)==len(b)==len(h)==len(old)
    rows=[['U','左臂腿最短轴距 m','右臂腿最短轴距 m','左鞋底 m','右鞋底 m','右掌 m','左肘位移 m','右肘位移 m','左踝位移 m','右踝位移 m']]
    seq=[np.r_[0,delta(a,k)]for k in [29,32,23,26]]
    for i in range(len(a)): rows.append([i,*[f'{z:.7f}' for z in [min(lengths[i,:4]),min(lengths[i,4:]),h[i,7],h[i,8],h[i,2],*[q[i] for q in seq]]]])
    table(proof,rows)
    ls=[base.read_text('utf8') if n==2006 else f'# {title} · 支点与关节核查','','## 保留的测量与比较','',f'新排练 {v}，对照 {last}。每帧间隔 20 毫秒。轴距用同侧肩肘、肘腕与髋膝、膝踝四对有限线段中最小值。衣料是否穿插仍以画面为准。踝横移只取水平两个坐标，鞋底高度用最低网格点。','',
    '　'.join(link(d,x,y)for x,y in [(o/'limbs.tsv','关节位置'),(o/'motion.tsv','当次运动'),(prior/'motion.tsv','前次运动'),(o/'ground.tsv','鞋底与手掌'),(prior/'ground.tsv','旧接触'),(proof,'逐帧计算'),(Path(__file__).resolve(),'计算脚本')]),'']
    if n==2006:
        ls+=[f'U54–57 右踝水平累计位移由 {mm(total(b,26,54,57))} 毫米降到 {mm(total(a,26,54,57))} 毫米。U58 右鞋已经离地 {mm(h[58,8])} 毫米。两端都在地面 0.1 毫米内的相邻帧，全段左、右踝累计水平位移分别为 {mm(groundshift(a,h,0))}、{mm(groundshift(a,h,1))} 毫米。','']
    if n==2008:
        ls+=[f'U47–65 起立时，两踝水平累计位移分别由 {mm(total(b,23,47,65))}、{mm(total(b,26,47,65))} 毫米变成 {mm(total(a,23,47,65))}、{mm(total(a,26,47,65))} 毫米。两脚鞋底最高 {mm(h[47:66,7:9].max())} 毫米。','',f'U43–46 仍在坐姿收脚。U47 右掌最低点 {mm(h[47,2])} 毫米，U49 为 {mm(h[49,2])} 毫米，随后离地。滚身和收脚阶段不按双脚固定站姿判断。','']
    ls+=['|相邻帧最大位移|前次毫米|本次毫米|本次帧|','|---|---:|---:|---:|']
    for k,label in [(29,'左肘'),(32,'右肘')]:
        dx=delta(a,k);ls+=[f'|{label}|{mm(delta(b,k).max())}|{mm(dx.max())}|U{dx.argmax()+1}|']
    ls+=['',f'全程手臂限位修正峰值 {mm(a[:,17].max())} 毫米，腿部超长峰值 {mm(a[:,18].max())} 毫米。','']
    if n in (2009,2010):
        x=motion(bundle(2009,v))[-1,2:];y=motion(bundle(2010,v))[0,2:]
        assert np.array_equal(x,y)
        ls+=['抱臂比剑 U103 和挨敲护头 U0 的 motion.tsv 除帧号与时钟，余下 '+str(len(x))+' 列相同。第一条接到第二条时没有重置站姿。','']
    ls+=['测量表 SHA256　'+sha(proof),'']
    doc(base,'\n'.join(ls))
    history(n,d,v,last)
if __name__=='__main__':
    for k in sys.argv[1:]:trial(int(k))
