"""Measure the exported, solved joint positions, without reimplementing IK."""
import numpy as np,sys
from floor import home,stage,table,doc,link,bundle,sha
def separation(a,b,c,d):
    # Closest pair interior to both finite segments, or one point at an end.
    def point(x,l,r):
        e=r-l
        u=np.clip(np.dot(x-l,e)/np.dot(e,e),0,1)
        return float(np.linalg.norm(l+e*u-x))
    dist=min(point(a,c,d),point(b,c,d),point(c,a,b),point(d,a,b))
    x,y=np.linalg.lstsq(np.column_stack([b-a,c-d]),c-a,rcond=None)[0]
    if 0<=x<=1 and 0<=y<=1:dist=min(dist,float(np.linalg.norm(a+x*(b-a)-c-y*(d-c))))
    return dist
def inspect(n,tag,final=False):
    o=bundle(n,tag)if final else home/'renders'/tag/f'k{n}'
    j=np.loadtxt(o/'limbs.tsv',skiprows=1)
    m=np.loadtxt(o/'motion.tsv',skiprows=1)
    h=np.loadtxt(o/'ground.tsv',skiprows=1)
    assert np.all(j[:,0]==m[:,0])
    pts=j[:,1:].reshape(len(j),2,6,3)
    keys=['上臂对大腿','上臂对小腿','前臂对大腿','前臂对小腿']
    fields=['U']+[side+t for side in ['左','右']for t in keys]
    values=[]
    for joint in pts:
        row=[]
        for side in joint:
            for i in (0,1):
                for z in (3,4):row.append(round(separation(side[i],side[i+1],side[z],side[z+1]),5))
        values.append(row)
    mm=np.array(values)
    low=np.argmin(mm[:,:4],axis=1)
    mind=np.min(mm[:,:4],axis=1)
    print(n,tag,'arms',m[:,17].max(),'leg',m[:,18].max(),'hem',m[:,19].min(),'min left',mind.min(),np.argmin(mind),'min right',mm[:,4:].min(),'ground max',h[:,1:].min(axis=1).max())
    if n==2006:
        for ix in [36,39,42,45,48,51,54,55,57]:
            print(ix,mind[ix],keys[low[ix]],h[ix,1],m[ix,17],m[ix,19])
        if final:
            d=stage(n);path=d/'_internal/检查'/tag/'轴距实测.tsv'
            path.parent.mkdir(exist_ok=True,parents=True)
            table(path,[fields]+[[k,*row]for k,row in enumerate(values)])
            doc(d/'支撑核查.md','\n'.join(['# 退走未成 · 支撑核查','',
                link(d,o/'limbs.tsv','重开工程的双侧关节坐标')+'　'+link(d,path,'逐帧轴距')+'　'+link(d,o/'ground.tsv','网格最低点')+'　'+link(d,home/'measure_limbs.py','计算方法'),'',
                '每一帧用 Unity 实算的肩、肘、腕、髋、膝、踝世界坐标。把上臂、前臂、大腿、小腿分别当作有限线段。取同侧的四种配对，在两端和段内公垂线间选最小值。该数不是皮肤间隙，袖、裤与衣襟还要回到画面核对。','',
                f'{tag} 全段左臂与左腿轴线最短距离 {mind.min()*1000:.1f} 毫米，位于 U{mind.argmin()}。U38–55 失败姿最小 {mind[38:56].min()*1000:.1f} 毫米。U45–51 左手最低点离地 {1000*h[45:52,1].min():.2f} 至 {1000*h[45:52,1].max():.2f} 毫米。','',
                f'双脚中至少一只与地面相隔不超过 {1000*h[:,7:9].min(axis=1).max():.2f} 毫米。臂限位修正最大 {m[:,17].max()*1000:.2f} 毫米，腿部伸长最大 {m[:,18].max()*1000:.2f} 毫米。','',
                '关节表 SHA256　'+sha(o/'limbs.tsv'),'','轴距表 SHA256　'+sha(path),'']))
    return mm
if __name__=='__main__':
    for n in sys.argv[2:]:inspect(int(n),sys.argv[1])
