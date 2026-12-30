using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
public sealed partial class Spell {
    Transform heavy,spineSteel,gripSteel;
    Material[] brightSteel;
    Color[] oldHues;
    Lumen oldGold,wideHalo,echoWake,sunBloom;
    Lumen[] farSweep,guardStar,steelHit;
    void HeavenInit(){
        // A substantial dark sword with a straight cross guard. Opaque bevels, not a scaled copy of the small luminous swords.
        heavy=Node(weapon,"348 • 天剑");
        bladeMats();
        var steel=brightSteel[0];var rim=brightSteel[1];var shade=brightSteel[2];var bronze=brightSteel[3];
        spineSteel=Node(heavy,"长脊与双刃");
        gripSteel=Node(heavy,"护格与手把");
        float[] y={-.94f,-.82f,.42f,1.15f,1.32f,1.65f},wid={.092f,.136f,.121f,.097f,.073f,.0001f};
        for(int j=0;j<4;j++){
            int sx=j%2==0?-1:1,sz=j<2?1:-1;
            var surface=w.Surface("Bevel",y.Length,2,(r,k)=>new V(wid[r]*sx*(k==0?0:k==1?.76f:1),y[r],sz*(k==0?.046f:k==1?.018f:.001f)*Min(1,wid[r]*33)),false);
            w.Put(spineSteel,"Steel",surface,j%3==0?steel:shade);
            var edge=w.Surface("Razor",y.Length,1,(r,k)=>new V(wid[r]*sx*(k==0?.91f:1.01f),y[r],sz*(k==0?.008f:.001f)*Min(1,wid[r]*33)),false);
            w.Put(spineSteel,"Edge",edge,rim);
            w.Tube(spineSteel,"Blood groove",shade,.006f,.003f,new V(.08f*sx,-.82f,sz*.027f),new V(.06f*sx,.43f,sz*.035f),new V(.042f*sx,1.22f,sz*.041f));
        }
        w.Shape(gripSteel,"Grip",shade,S(-1.62f,.046f),S(-1.53f,.052f),S(-1.06f,.049f),S(-.949f,.059f));
        w.Shape(gripSteel,"Pommel",steel,S(-1.661f,.018f),S(-1.627f,.085f),S(-1.568f,.088f),S(-1.533f,.05f));
        for(int j=0;j<10;j++){
            float g=-1.53f+.048f*j;
            w.Shape(gripSteel,"Wrapping "+j,j%2==0?shade:steel,S(g,.052f),S(g+.032f,.059f),S(g+.045f,.05f));
        }
        // In the game projection the cross guard reads nearly vertical.
        w.Tube(gripSteel,"Guard",steel,.065f,.065f,new V(-.273f,-.979f,0),new V(0,-.99f,0),new V(.273f,-.979f,0));
        w.Tube(gripSteel,"Silver edge",rim,.021f,.021f,new V(-.281f,-.95f,0),new V(0,-.945f,0),new V(.281f,-.95f,0));
        w.Shape(gripSteel,"Seal",bronze,S(-1.023f,.075f),S(-.985f,.125f),S(-.908f,.087f));
        oldGold=Paint(source,"Gold materialisation","FFCB5E",1);
        wideHalo=Paint(film,"Veil","FFF3CA",1);
        sunBloom=Paint(core,"Full length","FFE374",2);
        echoWake=Paint(path,"After pressure","A9CCE6",2);
        farSweep=Wash(film,12,"Air peel","BEDAF8",2);
        guardStar=Wash(film,2,"Edge reflection","FFECC7",1);
        steelHit=Wash(atmosphere,score.targetCount,"Response","9BC8EB",1);
        V d=new V(-1,.433013f,.25f).normalized;
        w.Tube(guide,"Top-left crossing",w.Glow("E7BE74",0,.61f),.004f,.004f,score.origin+score.emergence-d*1.63f,score.origin+score.emergence+d*6.4f);
    }
    void bladeMats(){
        oldHues=new[]{Hex("4D6974"),Hex("B6C5CE"),Hex("172933"),Hex("637A80")};
        brightSteel=new Material[oldHues.Length];
        for(int j=0;j<oldHues.Length;j++){
            var m=brightSteel[j]=w.Make("Studio","Tempered "+j);
            m.SetVector("_Pigment",oldHues[j]);m.SetFloat("_Finish",2);
        }
    }
    void HeavenAct(float f,Cues cues,Performer a,Camera cam,Studio stage){
        if(young==null)young=new Veil(a.root.parent);
        bool show=stage.pass!=Version.Body;
        young.Sample(show?cues.focus:1,stage.showActor);
        float glow=score.flare;
        var start=Anchor=score.origin+score.emergence+U*.181f*(1-Ease(119,141,f));
        // Retain the screen slope while introducing a slight depth separation from both target rows.
        var direction=new V(-1,.433013f,.25f).normalized;
        var p=start+score.MoveField*Ease(0,3.25f,cues.resolve)+new V(-.917f,.39707f,.22925f)*(cues.resolve*score.fieldScale);
        heavy.position=p;
        heavy.rotation=Q.LookRotation(V.ProjectOnPlane(new V(.03f,.019f,-1),direction),direction);
        heavy.localScale=score.bladeScale*V.one;
        Tip=heavy.TransformPoint(U*1.65f);
        Hit=score.mark+score.crossing;
        Toggle(heavy,f>=60&&f<165.8f);
        Color from=Color.Lerp(Hex("FFC52A"),Hex("FFFFEC"),Ease(68,86,f));
        for(int j=0;j<brightSteel.Length;j++){
            brightSteel[j].SetVector("_Pigment",Color.Lerp(oldHues[j],from,Clamp01(cues.bloom*1.19f)));
            brightSteel[j].SetFloat("_Radiance",cues.bloom*1.61f);
            brightSteel[j].SetFloat("_Pale",1-Ease(59.7f,73,f));
        }
        float warm=Gate(59,66,71,83,f);
        oldGold.Wake(p,direction,cam,.59f,4.32f,warm*1.87f);
        wideHalo.Wake(p,direction,cam,1.69f,5.51f,.56f*glow*cues.accent);
        sunBloom.Wake(p,direction,cam,.387f,4.21f,cues.bloom*.82f);
        V guard=heavy.TransformPoint(-U*.977f);
        float flare=Gate(121,128,131,142,f)+Gate(142,146,147,155,f);
        for(int j=0;j<2;j++)guardStar[j].Rim(guard-F*.107f,cam,.075f,j==0?.71f:1.31f,flare*glow*(j==0?1.22f:.64f),23+90*j);
        float rush=Gate(145,148,161,166,f);
        echoWake.Wake(p-direction*1.27f,direction,cam,.24f,4.8f,rush*.66f);
        for(int j=0;j<farSweep.Length;j++){
            float angle=j*2.4f;
            V q=p-direction*(.91f+.183f*(j%5))+new V(.45f,1,0)*(.26f*Cos(angle))+F*.32f*Sin(angle);
            farSweep[j].Wake(q,direction,cam,.017f,1.89f+.72f*Cos(angle),rush*.58f*glow);
        }
        float hit=Gate(165,167,170,175,f);
        for(int i=0;i<steelHit.Length;i++)steelHit[i].Rim(stage.targets[i].contact-F*.16f,cam,1.66f,2.06f,hit*.83f*glow);
        Light(p,cues.bloom*.75f+.16f*rush,Hit,hit*.32f,warm>.14f?"FFE491":"B1DBF9",stage.pass==Version.Composite&&stage.showLight);
        Charge=hit;
    }
}
}
