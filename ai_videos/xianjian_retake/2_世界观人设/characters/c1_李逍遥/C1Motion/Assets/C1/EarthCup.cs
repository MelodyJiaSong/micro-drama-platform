using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
public sealed partial class Spell {
    WineGuest wine;
    Lumen[] rings,embers,grains,fan,stains,ringShadow;
    // The annular wave fronts are part of the performance. Only the diffuse halo is a light.
    readonly Transform[] waveFronts=new Transform[2];
    Lumen bowlReflect,brewing,underPot,burst,clayArc;
    Veil jugLayer,foeBodies;
    public float GuestRange=>wine==null?0:wine.armReach;
    public float GripError=>wine==null?0:wine.gripError;
    public V GuestA=>wine==null?V.zero:wine.WristA;
    public V GuestB=>wine==null?V.zero:wine.WristB;
    void WineInit(){
        wine=new WineGuest(w,core,weapon);
        figure=new Veil(wine.root,true);jugLayer=new Veil(wine.jug,true);
        rings=Wash(path,2,"Rippling rim","DCC39D",3);
        ringShadow=Wash(path,2,"Dust of the outer edge","756452",4);
        embers=Wash(atmosphere,score.targetCount,"Delayed recoil","E8CBA4");
        var clayDust=w.Dye("DFC8A6",1,.31f);
        for(int i=0;i<waveFronts.Length;i++){
            var rim=w.Surface("Pressure front",7,160,(j,k)=>{
                float theta=k*PI/80f,alpha=j*PI/3f;
                // UV radius .87 on a unit quad. A ridge rather than a painted emissive quad
                // ensures that the same sampled object casts a hard outline on a grey floor.
                return Horizon(theta)*(.435f+.0036f*Cos(alpha))+U*(.0026f*Sin(alpha));
            });
            waveFronts[i]=w.Put(path,"Pressure front "+(i+1),rim,clayDust,V.zero,false);
        }
        fan=Wash(film,12,"Motion flecks","D9A071",2);
        stains=Wash(film,18,"Silt","B09270");
        grains=Wash(atmosphere,48,"Ochre particles","DEBD8B",5);
        brewing=Paint(source,"Jade floor","76ABAF");
        underPot=Paint(film,"Low reflection","E8AC71");
        burst=Paint(film,"Shattered glaze","E8D3AB",3);
        bowlReflect=Paint(film,"Halo of the apparition","E4D3AF");
        clayArc=Paint(path,"Cup in flight","CFA475",2);
        var m=w.Glow("47D6BC",0,.63f);
        V root=score.origin+score.emergence;
        V expected=root+Q.Euler(0,-114,0)*score.crossing*(2.037f*score.spiritScale);
        w.Tube(guide,"Point on floor",m,.005f,.005f,expected+R*.21f,expected-R*.21f);
        w.Tube(guide,"Point on floor",m,.005f,.005f,expected+F*.21f,expected-F*.21f);
    }
    void WineAct(float f,Cues c,Performer actor,Camera cam,Studio stage){
        V seat=score.origin+score.emergence;
        wine.Pose(f,c.accent,c.resolve,c.close*score.clothMotion,seat,score.spiritScale*2.037f);
        Cross(f,c,actor,cam,stage,wine.root);
        jugLayer.Sample(c.bloom,stage.showWeapon);
        if(foeBodies==null)foeBodies=new Veil(stage.targets[0].root.parent);
        bool paint=stage.pass!=Version.Body;
        foeBodies.Sample(paint?1-Ease(181,238,f):1,stage.showTarget);
        float strength=score.flare;
        V a=Anchor=wine.Palm,b=Hit=wine.Ground;
        Tip=f<125.8f?wine.Pot:b;
        float shatter=Gate(124.5f,126,127.1f,132.7f,f);
        float veil=4*c.bloom*(1-c.bloom),weight=Gate(122.8f,124.5f,125.6f,126,f);
        float hit=Gate(164.3f,166,167.8f,172,f);
        Charge=hit;
        brewing.Ground(seat+U*.013f,3.61f,2.44f,.48f*c.bloom);
        bowlReflect.Rim(seat+U*2.1f+F*.82f,cam,4.06f,6.81f,strength*(.086f*c.bloom+.4f*veil));
        underPot.Ground(b-U*.014f,3.9f,3.91f,strength*shatter*.86f);
        burst.Ground(b+U*.053f,1.09f+1.95f*Ease(125,132,f),1.09f+1.9f*Ease(125,132,f),.72f*shatter);
        clayArc.Wake(Tip+U*.39f,new V(.13f,-1,0),cam,1.021f,2.45f,weight*.56f);
        for(int j=0;j<2;j++){
            float age=(f-127.62f-10.5f*j);
            float t=Clamp01(age/33.2f);
            float ripple=Gate(0,.26f,17.7f,25.1f,age);
            float d=score.fieldScale*(3.65f+17.48f*t);
            var p=b+U*.011f;
            rings[j].Ground(p,d,d*.972f,.572f*ripple);
            var edge=waveFronts[j];
            edge.position=p+U*.009f;
            edge.localScale=new V(d,Min(7f,d)*ripple,d*.972f);
            Toggle(edge,ripple>.05f);
            ringShadow[j].Ground(p-U*.024f,d*.85f,d*.87f,.40f*ripple);
        }
        for(int j=0;j<embers.Length;j++){
            embers[j].Rim(stage.targets[j].contact-F*.13f,cam,1.46f,1.66f,.44f*hit*strength);
        }
        for(int j=0;j<grains.Length;j++){
            float theta=j*2.39996f;
            float t=Max(0,(f-125.76f-(j%6)*.411f)/50);
            var dir=Horizon(theta);
            float speed=2.51f+.72f*(j%7);
            float vy=.76f+.25f*(j%8);
            V p=b+dir*(.17f+speed*t)+U*(vy*t-4.905f*t*t);
            grains[j].Rim(p,cam,.022f+(j%4)*.014f,.044f+(j%3)*.013f,t>.002f&&p.y>.05f?strength*.74f:0,theta*41);
            if(j<fan.Length)fan[j].Wake(Tip+U*.48f+dir*.421f,-U+dir*.36f,cam,.14f,2.2f+.4f*(j%3),weight*.32f*strength);
            if(j<stains.Length)stains[j].Rim(b+dir*(.126f+t*3.17f)+U*(.013f+.12f*t),cam,1.3f+t,.83f+t*.86f,strength*Gate(.01f,.11f,.22f,.53f,t)*.31f);
        }
        Light(Tip,.16f*veil+.32f*shatter,b+U*.31f,.92f*shatter+.22f*hit,"EBC18E",stage.pass==Version.Composite&&stage.showLight);
    }
}
}
