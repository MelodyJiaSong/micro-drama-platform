using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
public sealed partial class Spell {

    // Two activations have the same measured change mask in the recipient window.
    // Use moving points, not a particle texture. A full pass over this path is 0.96 s.
    // Six knots per point. Projected height in the source is approximately 56 pixels.
    // Depth is staging, not an inference of exact depth from the 2D capture.
    static readonly Vector2[] fallAt80={
        new(191,92),new(180,94),new(185,96),new(188,94),new(173,96),
        new(179,102),new(191,103),new(198,104),new(173,105),new(195,107),
        new(182,109),new(172,110),new(170,113),new(183,116),new(177,116),
        new(189,118),new(197,119),new(185,120)};
    static readonly float[] fallStart={5,0,0,0,3,0,1,0,0,0,0,7,9,12,0,0,11,0};
    static readonly float[] fallEnd={48,48,48,48,48,48,46,43,44,43,45,42,40,39,40,38,38,38};
    Transform[] falling,vertical,horizontal;
    Lumen[] fallSilver,fallGold,fallShed;
    Lumen fallSpill;
    void FallInit(){
        int n=fallAt80.Length;
        falling=new Transform[n];horizontal=new Transform[n];vertical=new Transform[n];
        var matte=w.Dye("E3E6DB",1,.48f);
        var warm=w.Dye("F4D6A1",1,.57f);
        for(int i=0;i<n;i++){
            var group=i%3==0?path:core;
            var point=Node(group,"Falling mote "+(i+1));falling[i]=point;
            var fill=i%3==0?warm:matte;
            w.Ball(point,"Centre",fill,V.zero,V.one*.010f);
            vertical[i]=w.Ball(point,"Refracted upright",fill,V.zero,V.one);
            horizontal[i]=w.Ball(point,"Refracted across",fill,V.zero,V.one);
            foreach(var r in point.GetComponentsInChildren<Renderer>())r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
        }
        fallSilver=Wash(film,n,"Blue fallSilver glint","D6F4FF",7);
        fallGold=Wash(film,n,"Ochre glint","FFC174",7);
        fallShed=Wash(film,n,"Local halo","FFDEAC");
        fallSpill=Paint(atmosphere,"Reflected on linen","FFE5C6");
        lift=new MaterialPropertyBlock();
    }
    static float ScatterSample(float t,float a,float b,float c,float d,float e,float f){
        float v=Clamp(t,0,5);
        int k=Min(4,FloorToInt(v));
        float p=k==0?a:k==1?b:k==2?c:k==3?d:e;
        float q=k==0?b:k==1?c:k==2?d:k==3?e:f;
        return Lerp(p,q,v-k);
    }
    void FallAct(float f,Performer caster,Camera cam,Studio stage){
        bool other=score.targetCount>0;
        var recipient=other?stage.targets[0].rig:caster;
        var root=other?score.mark:recipient.pelvis.position;
        V front=score.CastFace,normal=V.Cross(front,U).normalized;
        V centre=new V(root.x,0,root.z);centre+=front*(other?.115f:.03f);
        float a=f-score.release,phase=a*.1f;
        float strength=Gate(-.65f,.11f,45.8f,48,a);
        float wave=Gate(108,118.7f,119,132,f);
        LightFigure(recipient,stage.pass!=Version.Body&&stage.showCore?wave*.435f:0);
        float height=ScatterSample(phase,97,97,106,121,134,141);
        float separation=ScatterSample(phase,.44f,.73f,1,1.266f,1.41f,1.56f);
        float elongation=ScatterSample(phase,.21f,.61f,1,1.42f,1.60f,1.73f);
        // Across the head, over both shoulders, lowest motes die first. No sword or projectile.
        Anchor=centre+U*2.038f;
        Hit=centre+U*1.173f;
        Tip=centre+U*((161-height)*.0315f);
        Charge=strength*(.35f+.65f*Abs(Cos((a-8)*PI*.054f)))+.4f*wave;
        Light(Tip+normal*.214f,.061f*strength,Hit-normal*.12f,.043f*wave,"FAD9A0",
            stage.pass==Version.Composite&&stage.showCore&&stage.showLight);
        fallSpill.Rim(Tip+normal*.156f,cam,.71f,1.056f,.094f*Charge*score.flare);
        for(int i=0;i<falling.Length;i++){
            float u=Gate(fallStart[i]-.77f,fallStart[i]+.136f,fallEnd[i]-1.85f,fallEnd[i],a);
            if(u<.001f){Toggle(falling[i],false);fallSilver[i].Off();fallGold[i].Off();fallShed[i].Off();continue;}
            Toggle(falling[i],true);
            Vector2 k=fallAt80[i];float seed=Seed(41*i);
            float y=height+(k.y-106)*elongation;
            if(a>32&&i<6)y-=.80f*(a-32);
            y=Min(y,152);
            V p=centre+U*((161-y)*.0315f)+front*((183-k.x)*.0315f*separation*score.fieldScale)
                 +normal*((seed-.374f)*.76f*score.depthScale+.079f*Sin(a*.114f+seed*Tau));
            float blink=Pow(Clamp01(.5f+.5f*Cos((a-9.15f+5.87f*(seed-.5f))*PI*.1105f)),1.27f);
            float warm=Clamp01(.45f+.57f*Sin((a-9.38f+5.5f*(seed-.5f))*PI*.116f));
            falling[i].SetPositionAndRotation(p,Q.LookRotation(normal,U));
            falling[i].localScale=V.one*u*(.72f+.42f*blink);
            float length=.011f+.027f*blink;
            vertical[i].localScale=new V(.0061f,length,.0061f);
            horizontal[i].localScale=new V(length*.87f,.0061f,.0061f);
            float power=u*(.36f+1.48f*blink)*score.flare;
            float size=.105f+.15f*blink;
            fallSilver[i].Rim(p+normal*.012f,cam,size,size,(1-warm)*power);
            fallGold[i].Rim(p+normal*.012f,cam,size,size,warm*power);
            fallShed[i].Rim(p,cam,.192f,.192f,power*.073f);
        }
    }
}
}
