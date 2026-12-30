from choreo import *
from itertools import groupby
def periods(a,threshold,hz=120,count=16):
    p=[]
    for k,items in groupby(np.where(a>threshold)[0].tolist(),lambda x:None):
        idx=list(items)
        sections=np.split(idx,np.where(np.diff(idx)>1)[0]+1)
        for s in sections:
            top=s[np.argmax(a[s])]
            p.append((round(int(s[0])/hz,3),round(int(s[-1])/hz,3),round(float(a[top]),3),round(int(top)/hz,3)))
    return sorted(p,key=lambda x:-x[2])[:count]
def motion(rate=120):
    b=Bones();vs=[];md=[]
    names=['waist','head','elbow-1','palm-1','elbow1','palm1','knee-1','knee1','foot-1','foot1']
    for tt in np.arange(0,END,1/rate):
        p=pose(tt)
        blade=rig(b,p)
        pts=[pt(b[n]) for n in names]+[pt(blade,[0,TIP,0])]
        vs.append(pts)
        body=[(pt(b['head'],[0,.112,.0]),.127),(pt(b['back'],[0,.31,.0]),.143),(pts[0],.114),(pts[4],.061),(pts[5],.043),(pts[6],.078),(pts[7],.078)]
        sharp=np.linspace(pts[3],pts[-1],30)[5:]
        dst=[r-min(np.linalg.norm(sharp-c,axis=1)) for c,r in body]
        hdist=length(pt(blade,[0,-.122,.014])-pt(b['palm1'],[0,.025,0]))
        leg=max(np.linalg.norm(b['knee'+q][:3,1])*.447 for q in ('1','-1'))
        bot=min(pts[8][1],pts[9][1])
        md.append([-pts[-1][1],max(dst),np.argmax(dst),hdist if p.pull>.96 else 0.,leg,bot,-pts[0][1],root(tt)[1]-p.pelvis[1]])
    v=np.asarray(vs)
    m=np.asarray(md)
    speed=np.linalg.norm(np.diff(v,axis=0),axis=-1)*rate
    for i,n in enumerate(names+['tip']):
        x=speed[:,i]
        limit=[5.,8.,13.,14.,13.,12.,10.,10.,10.,10.,39.][i]
        r=periods(x,limit,rate,count=7)
        print(n,round(float(max(x)),2),r)
    for i,n,k in [(0,'tip ground',-.026),(1,'blade inside body',0),(3,'grip gap',.062),(4,'shin length',.469),(5,'air',.04),(7,'pelvis reclaimed',.052)]:
        r=periods(m[:,i],k,rate,20)
        print(n,round(float(m[:,i].max()),3),r)
        if i==1:print('body part indices',[int(m[round(t*rate),2]) for _,_,_,t in r])
if __name__=='__main__':motion(120)

