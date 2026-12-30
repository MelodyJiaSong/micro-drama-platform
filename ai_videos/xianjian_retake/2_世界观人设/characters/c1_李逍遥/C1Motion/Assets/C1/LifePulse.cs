using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
public sealed partial class Spell {
    // A healing effect is born at the recipient. The front hand is an acting cue,
    // never the origin of a beam. A few solid curved traces survive in the white take.
    // Compress the buried part of the source sprite onto the damp ground. A ring is
    // a vertical loop, not a hole through the floor. Its two ends meet in front of the feet.
    static V FoldGround(V p,V normal){
        const float lift=.326f;
        if(p.y>=lift)return p;
        float d=lift-p.y;
        p.y=.049f+(lift-.049f)*Exp(-d/(lift-.049f));
        return p+normal*.38f*Max(0,d-.07f);
    }
    Transform[] inlay;
    Lumen[] dew,softEdge;
    Lumen warmth,reflected;
    Renderer[] skinResponse;
    MaterialPropertyBlock lift;
    const float Tau=PI*2;
    static float Seed(int n)=>Repeat(n*.61803398875f+.379103f,1);
    void BreathInit(){
        bool qi=score.key==1004;
        int count=qi?54:120;
        inlay=new Transform[count];
        var pale=w.Dye("FFF2CB",2,.85f);var amber=w.Dye("D0955B",2,.72f);var pearl=w.Dye("F4C078",2,.96f);
        var nav=Node(path,qi?"Converging spokes":"Discontinuous perimeter");
        for(int i=0;i<count;i++){
            inlay[i]=w.Ball(i%3==1?nav:core,"Measured arc "+i,i%7==0?amber:i%5==0?pale:pearl,V.zero,V.one);
            inlay[i].GetComponent<Renderer>().shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
        }
        dew=Wash(film,qi?128:300,"Dry sparks","F0BD77",5);
        softEdge=Wash(film,qi?18:56,"Transient edge","FFCF80");
        warmth=Paint(film,"Local luminance","FFE2B0");
        reflected=Paint(atmosphere,"Floor bounce","E1A567");
        lift=new MaterialPropertyBlock();
    }
    void LightFigure(Performer hero,float value){
        if(skinResponse==null){
            var lit=new System.Collections.Generic.List<Renderer>();
            foreach(var r in hero.root.GetComponentsInChildren<Renderer>(true))
                if(r.sharedMaterial.HasProperty("_Answer"))lit.Add(r);
            skinResponse=lit.ToArray();
        }
        lift.SetFloat("_Answer",value);
        foreach(var r in skinResponse)r.SetPropertyBlock(lift);
    }
    void BreathAct(float f,Cues cues,Performer caster,Camera cam,Studio stage){
        bool qi=score.key==1004,other=score.targetCount>0;
        var patient=other?stage.targets[0].rig:caster;
        float liftAt=qi?110:118;
        float wave=Gate(liftAt-10,liftAt+1,liftAt+1,liftAt+14,f);
        bool active=stage.pass!=Version.Body&&stage.showCore;
        LightFigure(patient,active?wave*.43f:0);
        var baseAt=patient.pelvis.position;
        V front=score.CastFace;
        V normal=V.Cross(front,U).normalized;
        V aim=other?score.mark:baseAt;
        V centre=new V(aim.x,score.variant=="low"||score.key==1010&&score.variant=="main"?.935f:.944f,aim.z);
        centre+=front*(other?.142f:.027f);
        Anchor=centre;Hit=centre+normal*.18f;Tip=centre;
        float time=f-score.release;
        float charging=Gate(-.25f,1.92f,31,qi?40:48,time);
        Charge=charging+wave*.4f;
        Light(centre+normal*.20f,.036f*Charge,centre-normal*.18f,.028f*Charge,"FFD494",
            stage.pass==Version.Composite&&stage.showLight&&stage.showCore);
        warmth.Rim(centre+normal*.21f,cam,1.12f,1.32f,(.11f*charging+.083f*wave)*score.flare);
        reflected.Ground(new V(centre.x,.009f,centre.z),1.76f,1.56f,.205f*Charge);
        // The first perimeter resolves through U86. A second larger, porous one begins at U76.
        // The smaller first spell instead has three short radial waves, no hoop.
        int groups=qi?3:2;
        for(int group=0;group<groups;group++){
            bool outer=group==1;
            float start=qi?(group==0?0:group==1?7.5f:18):(outer?15.9f:0);
            float age=time-start;
            float length=qi?(group==2?21:16.5f):(outer?31.4f:27.2f);
            float t=Clamp01(age/length);
            float r=qi?Lerp(.906f,.057f,Pow(t,.9f)):outer?Lerp(1.205f,.143f,Mathf.Pow(t,1.25f)):
                Lerp(.829f,.183f,Pow(t,1.34f));
            float a=Gate(-.47f,.24f,length-5,length,age);
            if(outer&&!qi)r+=.035f*Sin(7*t);
            float bend=(qi?.042f:.125f)*Sin(t*PI);
            float theta0=group*1.98f+(qi?.026f:.08f)*t*(outer?1:-1);
            int count=inlay.Length/groups;
            for(int j=0;j<count;j++){
                int idx=group*count+j;var item=inlay[idx];
                Toggle(item,a>.008f);if(a<=.008f)continue;
                float seed=Seed(idx);float b=theta0+Tau*j/count;
                float slope=qi?(.508f+seed*.59f):1;
                V radial=front*Cos(b)+U*Sin(b)*slope;
                V tangent=-front*Sin(b)+U*Cos(b);
                float rise=qi?.113f:outer?.098f:.018f;
                var corePos=centre+radial*(r*(qi?.89f+seed*.21f:1)+rise*(seed-.5f))*score.fieldScale+
                    normal*(.209f+Sin(2*b+group)*bend+r*(seed-.5f)*(qi?.528f:rise))*score.depthScale;
                corePos=FoldGround(corePos,normal);
                if(group==0&&j==0)Tip=corePos;
                float thick=qi?.009f+.005f*seed:outer?.009f+.009f*seed:.0095f+.014f*Sin(t*PI);
                float span=qi?.012f+.047f*t:outer?.012f+r*.020f:r*.061f;
                V along=qi?radial:tangent;
                item.SetPositionAndRotation(corePos,Q.LookRotation(normal,along));
                item.localScale=new V(thick*a,span*a,thick*a);
            }
        }
        for(int i=0;i<dew.Length;i++){
            int g=i%groups;float k=Seed(i+16),j=Seed(i*97+7),d=Seed(i*723+5);
            float offset=qi?(g==0?0:g==1?7.5f:18):(g==1?15.9f:0);
            float span=qi?(g==2?21:16.5f):(g==1?31.6f:27.2f);
            float v=time-offset-k*1.72f, t=Clamp01(v/span);
            float a=Gate(-.1f,1,span-6,span,v)*charging;
            if(a<.001f){dew[i].Off();if(i<softEdge.Length)softEdge[i].Off();continue;}
            float b=Tau*j+.050f*Sin(t*5);
            V outward=front*Cos(b)+U*Sin(b)*(qi?.67f:1);
            float r=(qi?Lerp(.89f,.03f,t):Lerp(g==1?1.201f:.829f,.143f,Pow(t,1.29f)));
            var p=centre+outward*((r+(k-.5f)*(.042f+.176f*t))*score.fieldScale)+
                normal*(.06f+(d-.42f)*.61f+.058f*Cos(b*3+t*5))*score.depthScale;
            p=FoldGround(p,normal);
            float width=.012f+.019f*d;
            dew[i].Wake(p,outward,cam,width,width+(qi?.049f:.012f)*k,a*(.42f+.64f*d)*score.flare);
            if(i<softEdge.Length)softEdge[i].Rim(p,cam,.13f,.13f,a*.17f*score.flare);
        }
    }
}
}