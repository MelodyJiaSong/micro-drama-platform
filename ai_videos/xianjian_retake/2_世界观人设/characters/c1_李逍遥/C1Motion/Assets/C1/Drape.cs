using UnityEngine;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
namespace C1 {
public sealed partial class Performer {
    sealed class SurfaceLink {
        public Transform tr;
        public Mesh mesh;
        public V[] rest,deformed;
        public int kind;
    }
    SurfaceLink[] drape;
    public float minSkirt;
    public float MinimumHemClearance=>minSkirt;
    void BindDrape(){
        var targets=new Transform[]{cloth.Find("Lower panels"),cloth.Find("Selvedge"),beltEnds[0].GetChild(0),beltEnds[1].GetChild(0)};
        drape=new SurfaceLink[targets.Length];
        for(int i=0;i<targets.Length;i++){
            var obj=targets[i];Mesh mesh=obj.GetComponent<MeshFilter>().sharedMesh;
            drape[i]=new SurfaceLink{tr=obj,mesh=mesh,rest=mesh.vertices,deformed=mesh.vertices,kind=i};
            mesh.MarkDynamic();
        }
    }
    // Drape around both thigh volumes. Interpolate along each femur, project into the moving
    // pelvis frame and join their projected capsules with continuous material between them.
    public void Drape(float wind,float seated=0,float lunge=0){
        if(drape==null)BindDrape();
        V a=pelvis.InverseTransformPoint(Hip[0]),b=pelvis.InverseTransformPoint(Hip[1]);
        V l=pelvis.InverseTransformPoint(Knee[0])-a,r=pelvis.InverseTransformPoint(Knee[1])-b;
        float lh=Clamp(-l.y,.17f,.44f),rh=Clamp(-r.y,.17f,.44f);
        minSkirt=100;
        foreach(var link in drape){
            var dst=link.deformed;
            var old=link.rest;
            bool cord=link.kind>1;
            for(int i=0;i<dst.Length;i++){
                V p=old[i];float h=p.y;
                float q=Clamp01((-h+.109f)/.424f);
                V c0=a+l*Clamp01(-h/lh),c1=b+r*Clamp01(-h/rh);
                // At the bed edge the hem turns with the thigh instead of forming
                // a standing tube. Use the same section for cloth, trim and tie ends.
                if(seated>0f||lunge>0f){
                    float at=Clamp01(-h/.423f);
                    V down=V.Slerp(-V.up,(l+r).normalized,seated);
                    V forward=V.Cross(down,V.right).normalized;
                    V bend0=a+V.Slerp(-V.up,l.normalized,seated)*(.423f*at);
                    V bend1=b+V.Slerp(-V.up,r.normalized,seated)*(.423f*at);
                    float sn=cord?.518f:Sin((i%56)/56f*2*PI);
                    float cs=cord?.95f:Cos((i%56)/56f*2*PI);
                    float edge=sn/Sqrt(sn*sn+Lerp(.064f,.018f,lunge));
                    V sideways=V.right;
                    if(lunge>0){
                        float along=.5f*(edge+1);
                        V axis=V.Slerp(l.normalized,r.normalized,along);
                        var orient=UnityEngine.Quaternion.FromToRotation(-V.up,axis);
                        forward=V.Slerp(V.forward,orient*V.forward,lunge);
                        sideways=V.Slerp(V.right,orient*V.right,lunge);
                        bend0=a+V.Slerp(-V.up,l.normalized,lunge)*(.404f*at);
                        bend1=b+V.Slerp(-V.up,r.normalized,lunge)*(.404f*at);
                    }
                    float w=.116f+.018f*q+.004f*Sin(i*PI*3/7+.6f*q);
                    V section=V.Lerp(bend0,bend1,.5f+.5f*edge);
                    V rad=sideways*sn+forward*cs;
                    V folded=section+rad*(w+(link.kind==1?.002f:0));
                    V rigid=pelvis.InverseTransformPoint(link.tr.TransformPoint(p));
                    if(cord){
                        folded=section+V.right*(rigid.x-section.x)+forward*(w+.029f);
                    }
                    V pos=V.Lerp(rigid,folded,Workshop.Ease(.004f,-.086f,h));
                    if(lunge>0&&!cord&&h<-.08f){
                        for(int pass=0;pass<4;pass++){
                            V from=pass%2==0?bend0:bend1;
                            V gap=pos-from;
                            float req=link.kind==1?.109f:.106f;
                            if(gap.magnitude<req)pos=from+gap.normalized*req;
                        }
                    }
                    dst[i]=link.tr.InverseTransformPoint(pelvis.TransformPoint(pos));
                    if(!cord&&h<-.081f)
                        minSkirt=Min(minSkirt,Min((pos-bend0).magnitude,(pos-bend1).magnitude)-.084f);
                    continue;
                }
                V d=(c1-c0)*.5f;d.y=0;
                V center=(c0+c1)*.5f;center.y=h;
                float scale=Max(.12f,d.magnitude);
                float c=cord?.4f:Sin((i%56)/56f*2*PI);
                float z=cord?.92f:Cos((i%56)/56f*2*PI);
                V n=new V(c,0,z);
                float side=V.Dot(n,d)/scale;
                float k=side/Sqrt(side*side+.079f);
                float dr=(cord?0:.004f*(Sin((i%56)*2*PI*12/56f+q*.7f)+.4f*Sin(i*2*PI*25/56f-q*.5f)));
                float bias=cord?0:.0057f*Sin(2*PI*9*i/56f-1.85f*q)+.0045f*Sin(2*PI*7*i/56f+1.35f*q);
                float radius=.107f+.021f*q+dr+bias*q;
                float extension=Max(0,.43f/Mathf.Lerp(lh,rh,.5f*k+.5f)-1);
                V panel=center+d*k+new V(n.x*radius,0,n.z*(radius+.014f+.069f*extension));
                float flow=wind*.019f*q*q;
                panel.z-=flow;panel.x+=.009f*wind*q; panel.y+=.006f*q*q*Sin(i*PI/7+wind*.62f);
                if(cord){
                    V pt=pelvis.InverseTransformPoint(link.tr.TransformPoint(p));
                    float t=InverseLerp(c0.x,c1.x,pt.x);
                    float near=Max(Lerp(c0.z,c1.z,t),c1.z*.89f+.11f*c0.z);
                    float coatZ=near+radius+.017f+.061f*extension-flow;
                    pt.z=Lerp(pt.z,Max(pt.z,coatZ),Workshop.Ease(.01f,-.095f,h));
                    dst[i]=link.tr.InverseTransformPoint(pelvis.TransformPoint(pt));
                }else{
                    V rest=pelvis.InverseTransformPoint(link.tr.TransformPoint(p));
                    V v=V.Lerp(rest,panel,Workshop.Ease(.001f,-.077f,h));
                    if(link.kind==1)v+=n*.0018f;
                    dst[i]=link.tr.InverseTransformPoint(pelvis.TransformPoint(v));
                    if(h<-.081f){
                        float rm=Min((v-c0).magnitude,(v-c1).magnitude);
                        minSkirt=Min(minSkirt,rm-.084f);
                    }
                }
            }
            link.mesh.vertices=dst;link.mesh.RecalculateNormals();link.mesh.RecalculateBounds();
        }
    }
}
}
