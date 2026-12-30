"""Check supporting treads, forward sole clearance and table plane against actual Unity positions."""
from measure_limbs import *
def verify(n,tag,final=False):
    d=stage(n)
    o=bundle(n,tag)if final else home/'renders'/tag/f'k{n}'
    bones=np.loadtxt(o/'limbs.tsv',skiprows=1)[:,1:].reshape(-1,2,6,3)
    sample=np.loadtxt(o/'contacts.tsv',skiprows=1)
    if n in (2013,2014):
        forward=np.array([3.02,0,-1.34]if n==2013 else [-2.95,0,1.22]);forward/=np.linalg.norm(forward)
        sole=bones[:,:,5,1]-.092
        along=bones[:,:,5]@forward
        centre=np.clip(np.floor(along/.389+2),0,3)
        high=np.clip(np.floor((along+(-.08 if n==2013 else .207))/.389+2),0,3)
        h=np.abs(high-(3 if n==2013 else 0))*.142
        gap=sole-h
        print(n,'clearance',gap.min(),gap.min(axis=1).max(),'penetration',np.where(gap.min(axis=1)<-.002)[0])
        row=[['U','左踝沿程 m','右踝沿程 m','左鞋底高度 m','右鞋底高度 m','左脚最高踏面 m','右脚最高踏面 m','左脚净距 m','右脚净距 m']]
        row.extend([[i,*np.round(np.r_[along[i],sole[i],h[i],gap[i]],5)] for i in range(len(sole))])
        text=['两脚的踝下 92 毫米取平底。下楼取踝后 80 毫米，上楼取踝前 207 毫米来查脚下最高踏面。三级高度差各 142 毫米，踏进 389 毫米，两端加长。每一帧从实际足部位置投影，沿程以行进方向为正。','',f'全段 {len(gap)} 帧。脚底最小余量 {gap.min()*1000:.2f} 毫米，逐帧取较低的一脚到其支点，最大 {gap.min(axis=1).max()*1000:.2f} 毫米。']
    else:
        row=[['U']]
        row.extend([[i] for i in range(len(bones))])
        text=[]
    if n in (2014,2015):
        a,b,base=sample[:,10:13],sample[:,13:16],sample[:,16:19]
        l=np.linalg.norm(a-bones[:,0,2],axis=1);r=np.linalg.norm(b-bones[:,1,2],axis=1)
        droop=np.abs(a[:,1]-b[:,1])
        print(n,'level',droop.max(),'bottom',base[:,1].min(),'stable',np.ptp(base[63:],axis=0),'handle',l[:64].min(),l[:64].max(),r[:64].max())
        row[0].extend(['盘底高度 m','左右耳高差 m','左腕至耳底 m','右腕至耳底 m'])
        for i,v in enumerate(row[1:]):v.extend(np.round([base[i,1],droop[i],l[i],r[i]],5))
        k=len(l)if n==2014 else 64
        text+=['','接触表 otherGrip 与 otherTip 是左、右提耳下表面中点，target 为盘底中心。手腕在提耳后下方，距离包含手掌的长度。两侧提耳是同一托盘的固定子物件。','',
              f'左右提耳高度差最大 {droop.max()*1000:.2f} 毫米。承托期两腕到同侧提耳下表面中点的距离为 {min(l[:k].min(),r[:k].min())*1000:.2f} 至 {max(l[:k].max(),r[:k].max())*1000:.2f} 毫米。该值用于识别提前放手和滑动，指腹是否贴合须对照手部视角。']
        if n==2015:text+=['',f'桌面 0.799 m。U63 后盘底相对桌面最大垂直差 {abs(base[63:,1]-.799).max()*1000:.2f} 毫米。盘底中心沿各轴最大位移 {np.ptp(base[63:],axis=0).max()*1000:.2f} 毫米。U101 两手腕距离提耳 {l[-1]:.3f} 和 {r[-1]:.3f} 米。']
    if final:
        dest=d/'_internal/检查'/tag/'支点与托盘.tsv'
        dest.parent.mkdir(exist_ok=True,parents=True)
        table(dest,row)
        doc(d/'支撑核查.md','\n'.join(['# '+d.name.split('_',1)[1]+' · 支点与持物','',
            '　'.join([link(d,o/'limbs.tsv','双侧骨架'),link(d,o/'contacts.tsv','接触表'),link(d,dest,'逐帧实测'),link(d,home/'stair_audit.py','计算方法')]),'',*text,'','关节 SHA256　'+sha(o/'limbs.tsv'),'','接触 SHA256　'+sha(o/'contacts.tsv'),'','实测 SHA256　'+sha(dest)]))
if __name__=='__main__':
    for n in (2013,2014,2015):verify(n,sys.argv[1])
