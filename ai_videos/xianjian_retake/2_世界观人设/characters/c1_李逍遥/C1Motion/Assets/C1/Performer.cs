using System;
using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
public sealed partial class Performer {
    readonly Workshop w;
    readonly Material linen, thread, under, collar, boot, belt, seam, skin, shade, hair, hairEdge, ivory, trouser;
    public readonly Transform root,torso,pelvis,head,tail,cloth;
    public readonly Transform[] ankles=new Transform[2],upperLeg=new Transform[2],lowerLeg=new Transform[2],
        upperArm=new Transform[2],lowerArm=new Transform[2],palms=new Transform[2],ties=new Transform[2],beltEnds=new Transform[2];
    public readonly Transform[,] digits=new Transform[2,5],tips=new Transform[2,5];
    public V[] Shoulder=new V[2],Elbow=new V[2],Wrist=new V[2],Hip=new V[2],Knee=new V[2];
    public V Point,EyeLine;
    public float ReachError,LegError;
    public readonly Transform[] lids=new Transform[2],eyes=new Transform[2],brows=new Transform[2];
    public Transform jaw;
    public Performer(Workshop workshop,Transform parent,bool partner=false) {
        w=workshop;root=Node(parent,"C1 • X48B-01 • movement double");
        linen=w.Dye("C4A27F");thread=w.Dye("DAC39E");under=w.Dye("F1E0C6");collar=w.Dye("714637");
        belt=w.Dye("322728");boot=w.Dye("221E22");seam=w.Dye("564442");trouser=w.Dye("373239");ivory=w.Dye("F8EACE");
        skin=w.Dye("EAB690",0);shade=w.Dye("B77960",0);hair=w.Dye("1C171B",3);hairEdge=w.Dye("38292A",3);
        if(partner){
            root.name="Stunt support";
            linen=w.Dye("344B59");thread=w.Dye("828479");under=w.Dye("637478");collar=w.Dye("232F3B");
            trouser=w.Dye("29313A");belt=w.Dye("25262D");skin=w.Dye("B9876D",0);
        }
        torso=Node(root,"Ribcage");pelvis=Node(root,"Pelvis");head=Node(root,"Head • eyes");tail=Node(head,"High knot",new V(0,.128f,-.059f));
        cloth=Node(pelvis,"Split skirt");
        Torso();Face();
        head.localScale=new V(.94f,.947f,.95f);
        if(partner){
            Toggle(tail,false);
            w.Tunic(head,"Cloth wrap",collar,12,.018f,S(.013f,.093f,.112f,-.012f),S(.059f,.10f,.118f,-.012f),
                S(.109f,.096f,.105f,-.024f),S(.147f,.061f,.073f,-.029f),S(.158f,.003f,.004f,-.029f));
            w.Tunic(head,"Lower face cloth",linen,16,.012f,S(-.113f,.056f,.077f,.01f),S(-.077f,.081f,.099f,.01f),
                S(-.036f,.092f,.105f,.009f),S(-.018f,.092f,.107f,.009f));
        }
        for(int i=0;i<2;i++) {Leg(i,i*2-1);Arm(i,i*2-1);}
    }
    void Torso(){
        w.Tunic(torso,"Short robe • hemp",linen,10,.023f,S(-.05f,.132f,.111f),S(.045f,.147f,.115f),S(.146f,.167f,.124f),
            S(.265f,.186f,.127f),S(.323f,.193f,.116f),S(.36f,.169f,.098f),S(.392f,.097f,.083f),S(.393f,.063f));
        w.Shape(torso,"Neck",skin,S(.31f,.07f),S(.407f,.061f,.063f,-.012f),S(.48f,.054f,.062f,-.007f),S(.51f,.058f));
        w.Shape(torso,"Standing collar",linen,S(.339f,.123f,.10f),S(.377f,.101f,.081f),S(.41f,.076f,.073f,-.008f),S(.411f,.071f,.070f,-.009f));
        w.Band(torso,"Brown inner fold L",collar,.033f,new V(-.057f,.408f,.057f),new V(-.046f,.369f,.101f),new V(.004f,.284f,.136f),new V(.041f,.233f,.131f));
        w.Band(torso,"Brown inner fold R",collar,.033f,new V(.057f,.408f,.056f),new V(.047f,.37f,.102f),new V(.005f,.292f,.14f),new V(-.044f,.213f,.134f));
        w.Band(torso,"Lower lapel",linen,.066f,new V(-.092f,.403f,.046f),new V(-.083f,.37f,.096f),new V(-.046f,.313f,.124f),new V(.021f,.227f,.135f),new V(.085f,.14f,.108f));
        V[] lapel={new V(.089f,.405f,.046f),new V(.08f,.368f,.099f),new V(.062f,.326f,.124f),new V(.024f,.259f,.141f),new V(-.039f,.176f,.132f),new V(-.108f,.112f,.094f),new V(-.151f,.072f,.027f)};
        w.Band(torso,"Cross collar",thread,.071f,lapel);
        w.Band(torso,"Cross collar • bias",linen,.059f,Array.ConvertAll(lapel,v=>v+F*.002f));
        for(int j=0;j<2;j++){
            int s=j*2-1;
            w.Tube(torso,"Raw seam",thread,.0024f,.0016f,Array.ConvertAll(lapel,v=>v+new V(.024f*s,-.018f*s,.003f)));
        }
        w.Tunic(cloth,"Lower panels",linen,12,.041f,
            S(-.322f,.232f,.207f,.002f),S(-.292f,.235f,.203f,.002f),S(-.231f,.22f,.195f),S(-.18f,.214f,.177f),S(-.134f,.199f,.162f),
            S(-.088f,.187f,.149f,-.003f),S(-.042f,.183f,.145f),S(-.021f,.173f,.139f),S(-.009f,.167f,.133f),S(.018f,.157f,.121f),S(.084f,.145f,.109f));
        w.Tunic(cloth,"Selvedge",thread,12,.041f,S(-.326f,.231f,.208f),S(-.319f,.234f,.209f));
        
        w.Tunic(pelvis,"Wide obi",belt,7,.017f,S(-.018f,.19f,.164f),S(-.012f,.192f,.166f),S(.032f,.183f,.154f),S(.09f,.178f,.153f),S(.137f,.182f,.155f),S(.14f,.147f,.122f));
        for(int j=0;j<5;j++){
            float h=j*.03f;float a=.181f+Abs(j-2)*.004f;
            var l=w.Tunic(pelvis,"Wound cotton "+j,j==2?seam:belt,7,.013f,S(h,a,.156f),S(h+.008f,a+.0015f,.161f),S(h+.017f,a-.001f,.155f));
            l.localRotation=Q.Euler((j%2)*4-2,0,(j%2)*6-3);
        }
        w.Ball(pelvis,"Knot",belt,new V(.089f,.018f,.15f),new V(.039f,.027f,.027f));
        for(int j=0;j<2;j++){
            float end=j==0?-.284f:-.183f;
            var t=beltEnds[j]=Node(pelvis,"Sash tail "+j,new V(.088f,.022f,.15f));
            w.Band(t,"Weave",belt,.039f,V.zero,new V(j*.019f,-.039f,.018f),new V(.019f*j,-.09f,.021f),new V(.039f*j,end*.71f,.057f),new V(.043f*j,end,.076f));
        }
    }
    void Face(){
        Sculpture();
        w.Shape(head,"Hair cap",hair,S(-.079f,.064f,.055f,-.057f),S(-.014f,.088f,.077f,-.044f),
            S(.052f,.095f,.087f,-.023f),S(.085f,.09f,.093f,-.014f),S(.116f,.078f,.083f,-.022f),S(.142f,.045f,.054f,-.029f),S(.145f,.001f));
        for(int j=0;j<2;j++){
            int s=2*j-1;
            w.Ball(head,"Ear",skin,new V(.081f*s,-.017f,.001f),new V(.015f,.032f,.014f));
            w.Ball(head,"Ear inset",shade,new V(.089f*s,-.016f,.008f),new V(.007f,.02f,.008f));
            var eye=Node(head,"Socket",new V(s*.034f,-.004f,.0866f));
            eye.localRotation=Q.Euler(0,s*22,0);
            lids[j]=Node(eye,"Eyelids");
            w.Ball(lids[j],"Sclera",w.Dye("F4DCC1",0),new V(0,0,.001f),new V(.016f,.0041f,.0037f));
            eyes[j]=w.Ball(lids[j],"Iris",hair,new V(0,.0007f,.0049f),new V(.0052f,.0043f,.001f));
            w.Tube(lids[j],"Upper line",hair,.0011f,.0016f,new V(-s*.016f,-.001f,.003f),new V(-s*.006f,.004f,.005f),new V(s*.006f,.005f,.004f),new V(s*.02f,.003f,0));
            brows[j]=w.Band(eye,"Brow",hair,.006f,new V(-.018f*s,.014f,.004f),new V(-s*.01f,.016f,.005f),new V(s*.012f,.02f,.003f),new V(.025f*s,.015f,-.003f));
            for(int h=0;h<6;h++){
                float q=h*.0032f;
                Lock(head,"Swept fringe",h%3==0?hairEdge:hair,.011f,.001f,
                 new V(.006f*s,.084f+q,.082f-q),new V(.037f*s,.094f+q,.079f-q),
                 new V((.062f+q)*s,.074f+q,.073f-q),new V((.079f+q)*s,.041f,.053f-q),
                 new V((.077f+q)*s,-.008f,.049f-q),new V((.067f+q)*s,-.063f+q*1.9f,.051f-q));
                Lock(head,"Combed locks",h%2==0?hair:hairEdge,.004f,.005f,new V(s*(.078f+q),.036f,.04f-q),
                 new V(s*.092f,.048f+q,-.029f),new V(.073f*s,.073f+q,-.085f),new V(.014f*s,.144f,-.07f));
            }
            var t=ties[j]=Node(tail,"Natural cotton tie "+j,new V(.033f*s,.024f,-.02f));
            w.Band(t,"Unprinted linen",thread,.023f,V.zero,new V(.029f*s,-.068f,-.045f),new V(.042f*s,-.133f,-.063f),new V(.054f*s,-.245f,-.093f),new V(.071f*s,-.39f+.044f*j,-.095f));
        }
        w.Ball(tail,"Tie",thread,new V(0,.009f,-.005f),new V(.051f,.038f,.048f));
        for(int j=0;j<22;j++){
            float a=j*2.4f, x=Cos(a)*.038f,y=Sin(a)*.022f,z=Cos(a*1.52f)*.024f;
            Lock(tail,"Ponytail "+j,j%4==0?hairEdge:hair,.020f,.0032f,new V(x*.65f,.021f,-.017f),
                new V(x,.063f+y,-.06f),new V(x,.045f+y,-.106f),new V(x,-.041f,-.143f+z),
                new V(x,-.134f,-.144f+z),new V(x*1.26f,-.205f+y*1.77f,-.145f+z));
        }
    }
}
}