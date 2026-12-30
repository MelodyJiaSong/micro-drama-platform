using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
public sealed partial class Spell {
    public readonly Transform source,weapon,path,core,film,atmosphere,guide;
    readonly Workshop w;
    readonly Score score;
    readonly Transform[] sparks=new Transform[33];
    readonly Blade sword;
    readonly Transform halo,strike,binding;
    readonly Transform[] glint=new Transform[4],whorl=new Transform[11];
    readonly Material[] sheen=new Material[4],veil=new Material[11];
    readonly Material glow,after,seal;
    public V Anchor,Tip,Hit;
    public float Charge;
    const string Blue="91DDFF";
    public Spell(Workshop art,Score s,Transform root) {
        w=art;score=s;
        source=Node(root,"02 • Release and origin");weapon=Node(root,"03 • Weapon");path=Node(root,"04 • Directed trails");
        core=Node(root,"05 • Primary effect");film=Node(root,"06 • Light and air");atmosphere=Node(root,"07 • Contact and environment");guide=Node(root,"09 • Measured guides");
        if(s.key!=1001){OtherInit();return;}
        sword=new Blade(w,weapon,"K1001 • One sword",.83f,true);
        seal=w.Glow("ABDFFF",3);
        binding=w.Quad(source,"Interrupted ring at wrists",seal,V.zero,.33f,.33f);
        glow=w.Glow(Blue,1);
        after=w.Glow("D3F6FF",1);
        halo=w.Quad(film,"Air around the turning edge",glow,V.zero,1.78f,1.78f);
        strike=w.Quad(film,"Impact scatter",after,V.zero,1.4f,1.4f);
        CutInit();
        for(int i=0;i<4;i++){
            sheen[i]=w.Glow(i<2?"C9E7FF":"FFF3D2",1);
            glint[i]=w.Quad(film,"Edge reflection "+i,sheen[i],V.zero,.04f,1.6f);
        }
        for(int j=0;j<11;j++){
            veil[j]=w.Glow(j%3==0?"B9EFFA":"829FB1",2);
            whorl[j]=w.Quad(film,"Sweep "+j,veil[j],V.zero,.013f,.45f);
        }
        float[] widths={.012f,.016f,.021f};
        for(int j=0;j<sparks.Length;j++)
            sparks[j]=w.Quad(atmosphere,"Ice dust "+j,w.Glow(j%4==0?"FFF2D1":"ACE1F7",5,.6f+.1f*(j%6)),V.zero,widths[j%3],.03f+(j%6)*.008f);
        var guideMat=w.Glow("F4C279",0,.8f);
        w.Tube(guide,"Release to crossing • not a projectile from hand",guideMat,.004f,.004f,s.mark+s.emergence,s.mark+s.crossing,s.mark+s.crossing*2-s.emergence);
        w.Ball(guide,"First visible point",w.Dye("49E9D8",2,1),s.mark+s.emergence,V.one*.024f);
        w.Ball(guide,"Plane of overlap",w.Dye("F0BD62",2,1),s.mark+s.crossing,V.one*.024f);
    }
    static void Plane(Transform q,V p,V axis,Camera cam) {
        q.position=p;
        V to=cam.transform.position-p;
        V n=V.ProjectOnPlane(to,axis);
        if(n.sqrMagnitude<.0001f)n=cam.transform.right;
        q.rotation=Q.LookRotation(n,axis);
    }
    void Light(V a,float one,V b,float two,string hue,bool composite){
        var k=composite?score.flare:0;
        Shader.SetGlobalVector("_C1Glow",new Vector4(a.x,a.y,a.z,one*k));
        Shader.SetGlobalVector("_C1Glint",new Vector4(b.x,b.y,b.z,two*k));
        Shader.SetGlobalVector("_C1Tint",Hex(hue));
    }
    public void Act(float f,Cues cues,Performer actor,Camera cam,Studio stage){
        bool show=stage.pass!=Version.Body,plus=stage.pass==Version.Composite;
        Toggle(source,show&&stage.showOrigin);Toggle(weapon,stage.showWeapon&&(show||score.key>=2000));Toggle(core,show&&stage.showCore);
        Toggle(film,plus&&stage.showLight);Toggle(path,show&&stage.showPath);Toggle(guide,stage.guides&&stage.pass!=Version.White);
        Toggle(atmosphere,plus&&stage.showResponse);
        Light(V.zero,0,V.zero,0,"FFFFFF",false);
        if(score.key!=1001){OtherAct(f,cues,actor,cam,stage);return;}
        // F127–F136: one full clockwise turn and 45 degrees more. 3/20 s arrest, then oblique blades.
        V a=Anchor=score.mark+score.emergence;
        V b=Hit=score.mark+score.crossing;
        V axis=(b-a).normalized;
        float start=score.release, shift=score.impact-5f;
        Flight(f,cam,a,b,axis,out V centre,out V dir,out float u);
        float n=Clamp((f-start)/2.5f,0,9);
        float circle=Gate(score.ready-1,score.ready+3,start-6,start,f);
        binding.position=actor.Wrist[1]+U*.076f-actor.root.right*.065f;
        binding.rotation=cam.transform.rotation;binding.localScale=V.one*(.32f-.075f*Ease(score.ready,start,f));
        Intensity(seal,"A6CADA",.32f*circle);
        var pulse=Gate(start-.5f,start+1,shift-2,shift+4,f);
        var flash=Gate(score.impact-3,score.impact+1,score.impact+5,score.settle,f)*(.64f+.28f*Cos(.95f*(f-score.impact)));
        Charge=flash;
        halo.position=a;halo.rotation=cam.transform.rotation;Intensity(glow,Blue,pulse*.34f*score.flare);
        strike.position=b-V.forward*.185f;strike.rotation=cam.transform.rotation;Intensity(after,"D2F4FF",flash*.31f*score.flare);
        for(int j=0;j<sparks.Length;j++){
            float time=(f-125-(j%9)*.46f)/50;
            float life=.192f+(j%4)*.058f;
            var spark=sparks[j];Toggle(spark,time>0&&time<life);
            if(time<=0||time>=life)continue;
            float a1=j*2.398f;V velocity=new V(-1.13f+Cos(a1)*1.48f,1.7f*Abs(Sin(a1)),.78f*Sin(5.6f*a1));
            V pos=b+velocity*time-U*4.905f*time*time;
            Plane(spark,pos,(velocity-U*9.81f*time).normalized,cam);
            spark.localScale=new V(.016f,.026f+.006f*(j%5),1)*Sin(PI*time/life);
        }
        float onset=Gate(start-1,start+3,start+6,start+11,f);
        float shock=Gate(score.impact-4,score.impact-.3f,score.impact+1,score.impact+8,f);
        float shine=onset*score.flare;
        for(int j=0;j<4;j++){
            bool on=j<2;var pos=on?centre-dir*.255f:b-F*.29f;
            glint[j].position=pos;glint[j].rotation=cam.transform.rotation*Q.Euler(0,0,j%2*90f+17f);
            glint[j].localScale=new V(j%2==0?.077f:.04f,(j%2==0?.63f:1.62f)*(.57f+.43f*shine),1);
            Intensity(sheen[j],on?"9CD0F6":"FFEAC9",(on?shine*.47f:shock*1.09f)*score.flare);
        }
        for(int j=0;j<whorl.Length;j++){
            float x=Clamp((f-start-.69f*j)/2.5f,0,9);
            V aim=Q.AngleAxis(-45*x,F)*-U;
            var line=whorl[j];
            var pos=a+aim*(.365f+.101f*Cos(j*.57f))+F*(.036f*j);
            Plane(line,pos,V.Cross(aim,F).normalized,cam);
            float dissolve=Gate(start+3,start+7,shift-10,shift+1,f)*(1-j/12f);
            Intensity(veil[j],"B4DAFF",dissolve*.35f*score.flare);
        }
        Light(centre,.64f*pulse+.17f*shine,b,.19f*flash+.09f*shock+.73f*Gate(124,126,127,132,f),Blue,plus&&stage.showLight);
    }
    partial void OtherInit();
    partial void OtherAct(float f,Cues cues,Performer actor,Camera cam,Studio stage);
}
}