using UnityEngine;
using System.Collections.Generic;
using System.Globalization;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
using static C6.Math3;

namespace C6 {
// Kinematic probes are recomputed from the score. Their state never feeds back into a pose.
public sealed partial class Stage {
    readonly List<Collider> contacts=new List<Collider>();
    BoxCollider floor,threshold,table;
    SphereCollider spider;
    int used;
    T Probe<T>(string label) where T:Collider {
        var go=new GameObject(label){hideFlags=HideFlags.DontSave,layer=2};
        go.transform.SetParent(container.transform,false);
        T c=go.AddComponent<T>();c.isTrigger=true;contacts.Add(c);return c;
    }
    void ContactRig(){
        if(floor==null){
            floor=Probe<BoxCollider>("Ground   /   y=0");
            threshold=Probe<BoxCollider>("Inn sill   /   9.6 cm");
            table=Probe<BoxCollider>("Altar   /   gauge");
            spider=Probe<SphereCollider>("Rescue   /   target");
        }
        floor.enabled=!sky;floor.center=P(0,-.02f);floor.size=P(16,.04f,16);
        threshold.enabled=id==ActionId.Ask||id==ActionId.Drain||id==ActionId.Promise;
        threshold.center=P(-.349f,.048f,-.023f);threshold.size=P(.094f,.096f,1.29f);
        table.enabled=id==ActionId.Ritual||id==ActionId.Trance;
        table.center=P(-.283f,.788f,-.399f);table.size=P(.751f,.073f,.751f);
        spider.enabled=id==ActionId.Rescue&&t<5.87f;
        spider.center=P(-.66f,.327f,.012f);spider.radius=.296f;
        used=4;
        foreach(var blade in blades){
            V dir=blade.tip-blade.grip;
            var cap=contacts.Count<=used?Probe<CapsuleCollider>("Blade   /   "+(used-3)):(CapsuleCollider)contacts[used];
            cap.enabled=true;cap.direction=1;
            cap.transform.SetPositionAndRotation((blade.grip+blade.tip)*.5f,Q.FromToRotation(Y,Dir(dir,Y)));
            cap.radius=.018f*blade.size;cap.height=dir.magnitude+cap.radius*2;
            used++;
        }
        for(int j=used;j<contacts.Count;j++)contacts[j].enabled=false;
    }
    static float PointSeg(V p,V a,V d){
        V v=d-a;
        float u=V.Dot(p-a,v)/Mathf.Max(.0000001f,v.sqrMagnitude);
        return (p-V.Lerp(a,d,u)).magnitude;
    }
    // Closest pair on two finite segments. Shaft guard and hand contact tested separately.
    static float Between(V a,V b,V c,V d) {
        V h=b-a,k=d-c,w=a-c;
        float hh=V.Dot(h,h),kk=V.Dot(k,k),hk=V.Dot(h,k),hw=V.Dot(h,w),kw=V.Dot(k,w);
        float den=hh*kk-hk*hk;
        float u=den<.00000001f?0:Mathf.Clamp01((hk*kw-kk*hw)/den);
        float v=Mathf.Clamp01((hk*u+kw)/Mathf.Max(kk,.00000001f));
        u=Mathf.Clamp01((hk*v-hw)/Mathf.Max(hh,.00000001f));
        return (w+h*u-k*v).magnitude;
    }
    public const string ContactHeader="frame,visible,groundR,groundL,coreMargin,headMargin,rightGrip,oppositePalm,spiderMargin,tipY,tableGap,stepFootGap,volumes";
    public string ContactLine(int f){
        float core=99,head=99,grip=99,palm=99,target=99,tip=99,top=99,step=99;
        foreach(var g in blades){
            var start=g.grip+g.axis*(.127f*g.size);
            if(visible){
                core=Mathf.Min(core,Between(start,g.tip,b.hips,b.top)-.157f-.017f*g.size);
                head=Mathf.Min(head,PointSeg(b.head,start,g.tip)-.133f-.017f*g.size);
                grip=Mathf.Min(grip,(b.palmR-g.grip).magnitude);
                palm=Mathf.Min(palm,PointSeg(b.palmL,start,g.tip)-.049f-.017f*g.size);
            }
            if(spider.enabled)target=Mathf.Min(target,PointSeg(spider.center,start,g.tip)-spider.radius-.017f*g.size);
            if(table.enabled){
                for(int i=0;i<31;i++){
                    V pt=V.Lerp(start,g.tip,i/30f);
                    var p=pt-table.center;p.y=0;
                    if(p.magnitude<.493f)top=Mathf.Min(top,pt.y-.825f-.017f*g.size);
                }
            }
            tip=Mathf.Min(tip,g.tip.y);
        }
        if(threshold.enabled) {
            void Test(V pt){
                float dist=Mathf.Abs(pt.x-threshold.center.x);
                if(dist<.079f&&Mathf.Abs(pt.z)<.645f)step=Mathf.Min(step,pt.y-.079f-.096f);
            }
            foreach(var ankle in new[]{b.rf,b.lf}){
                Test(ankle);Test(ankle+b.yaw*P(0,0,-.146f));Test(ankle+b.yaw*P(0,0,.046f));
            }
        }
        string Sg(float v)=>v>98f?"":v.ToString("F6",CultureInfo.InvariantCulture);
        return f+","+(visible?1:0)+","+string.Join(",",System.Array.ConvertAll(new[]{b.rf.y-.079f,b.lf.y-.079f,core,head,grip,palm,target,tip,top,step},Sg))+","+used;
    }
}
}
