using System;
using System.IO;
using System.Globalization;
using UnityEngine;
using C6;
using static C6.Math3;
using static C6.Performance;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace TempleProduction {
 public sealed partial class TempleRig {
    Transform[] insects;
    Transform[,] wings;
    Transform wood;
    void Place(V a,V b,float lens,V movement,float portion) {
        var travel=movement*portion;
        var eye=Local(a+travel);Aim=Local(b+travel);
        Lens.transform.SetPositionAndRotation(eye,Q.LookRotation(Aim-eye,Y));
        Lens.fieldOfView=2*Mathf.Atan(36f*9f/16f/(2*lens))*Mathf.Rad2Deg;
    }
    void Stand(V p,float turn,V look,float bend,float tense,float fold,float v,float back=0) {
        float breath=.0054f*S(v*2.4f+.91f);
        V pelvis=P(-.035f*tense,.907f+breath-.089f*tense-.077f*fold,.036f-.104f*back+.07f*fold);
        xiao.Body(p,Q.Euler(0,turn,0),pelvis,P(bend+.78f*S(2.22f*v),-13*tense,3*tense),P(1,0,0),look,.89f,.21f*S(v*3.81f),Arc(v,.95f,1.064f)+Arc(v,4.14f,4.297f),.163f+.094f*S(3*v));
        for(int j=0;j<2;j++){
           int side=2*j-1;
           xiao.Foot(j,P(side*(.141f+.025f*tense),0,.072f*side-(1-j)*.287f*back),side*13,0,j==0&&back>0?.093f*Arc(v,.194f,.747f):0);
           var shadow=xiao.ankles[j].Find("Contact");
           shadow.position+=P(0,p.y,0);
           V wrist=pelvis+P(.281f*side,.025f,.191f);
           wrist=V.Lerp(wrist,pelvis+P(.064f*side,.305f,.395f),fold);
           wrist=V.Lerp(wrist,pelvis+P(side*(j==1?.079f:.177f),j==1?.255f:.199f,.392f),tense);
           xiao.Hand(j,wrist,P(-.38f*fold*side,-1+.81f*fold+.79f*tense,.252f+.32f*fold+.449f*tense),P(-side,0,.34f*fold),P(side*.67f,-.864f,-.44f),.26f+.43f*tense,0,.32f);
        }
        xiao.Drape(.108f*S(v*2.11f),0,.44f*tense);
        art.root.Find("Student contact").position=p+P(0,.005f,0);
    }
    void Swarm(float t) {
        if(insects==null){
            insects=new Transform[4];wings=new Transform[4,2];var body=art.Dye("373331",1);
            var abdomen=art.Dye("BD752B",1);var wing=art.Dye("C2D9D3",2);
            for(int i=0;i<4;i++){
                var a=insects[i]=C1.Workshop.Node(art.root,"Guard "+i);
                art.Ball(a,"Head",body,P(0,.014f,.115f),P(.085f,.079f,.082f));
                art.Ball(a,"Back",body,P(),P(.111f,.098f,.124f));
                art.Ball(a,"Abdomen",abdomen,P(0,-.023f,-.148f),P(.096f,.08f,.134f));
                for(int k=0;k<3;k++)art.Ball(a,"Stripe",body,P(0,-.023f,-.092f-.057f*k),P(.096f,.082f,.018f));
                art.Tube(a,"Tip",body,.032f,.001f,P(0,-.03f,-.223f),P(0,-.09f,-.35f));
                for(int j=0;j<2;j++){
                    int s=j*2-1;
                    var w=wings[i,j]=C1.Workshop.Node(a,"Pivot",P(s*.073f,.083f,.01f));
                    art.Ball(w,"Wing",wing,P(s*.141f,0,-.015f),P(.184f,.009f,.073f));
                    art.Ball(w,"Hindwing",wing,P(s*.11f,-.008f,-.114f),P(.118f,.008f,.055f));
                    art.Ball(a,"Eye",abdomen,P(s*.055f,.029f,.171f),P(.034f,.039f,.019f));
                    for(int k=0;k<3;k++)art.Tube(a,"Leg",body,.011f,.004f,P(s*.057f,-.035f,.079f-.048f*k),P(s*.121f,-.098f,.063f-.06f*k),P(s*.138f,-.142f,.051f-.089f*k));
                }
            }
        }
        for(int j=0;j<4;j++){
            var world=ToUnity(45.643f+.501f*j,-22.77f+.169f*S(j*2.3f),2.802f+.33f*S(3.6f*j+.471f));
            float u=E(t,.19f*j,.19f*j+1.39f);
            V delta=P((j<2?-1:1)*(.331f*(1-u)+.068f*S(t*4+j)),.117f*S(t*6+2*j)+.124f*(1-u),.193f*C(t*3.1f+j));
            if(j==1)delta-=Z*.424f*Arc(t,1.63f,2.85f);
            var b=insects[j];
            b.position=Local(world)+delta;
            b.rotation=Q.Euler(7*S(t*6+j),155-10*j+S(t*2.1f+j)*9,12*S(t*4+j));
            for(int s=0;s<2;s++)wings[j,s].localRotation=Q.Euler(12,5,(s*2-1)*(17+44*S(t*48+j)));
        }
    }
    void Guard(float t){
        float brace=E(t,.423f,1.852f);
        Stand(V.zero,-62,Local(ToUnity(46.17f,-22.56f,2.89f)),11*brace,brace,0,t,E(t,.194f,.747f));
        if(!wood){
          var m=art.Dye("805F3D",1);wood=C1.Workshop.Node(art.root,"p2");
          art.Shape(wood,"Blade",m,C1.Workshop.S(.065f,.037f,.012f),C1.Workshop.S(.81f,.024f,.009f),C1.Workshop.S(.905f,.001f,.001f));
          art.Tube(wood,"Guard",m,.027f,.021f,P(-.135f,.072f),P(.135f,.072f));
          art.Tube(wood,"Pommel",m,.018f,.022f,P(0,.062f),P(0,-.159f));
        }
        V blade=Path(t,(0,P(-.34f,-.441f,.85f)),(.44f,P(-.41f,-.364f,.835f)),(1.27f,P(-.66f,.72f,.411f)),(1.93f,P(-.911f,.352f,.441f)),(2.75f,P(-.925f,.282f,.393f)),(4,P(-.903f,.162f,.468f)));
        wood.SetPositionAndRotation(xiao.Wrist[1],Q.FromToRotation(Y,blade.normalized));
    }
    void Backstep(float t) {
        // The student backs clear of the teacher and keeps the entrance on his right.
        V at=Local(ToUnity(-.721f,-3.601f,-.189f)),to=P(-3.424f,-.156f,.281f);
        float u=U(t,3.99f,7.48f),walk=E(t,3.99f,4.34f)-E(t,7.04f,7.48f);
        V track(float x){x=Mathf.Clamp01(x);return V.Lerp(at,to,x)+P(0,.003f,-.166f)*Arc(x,0,1)+Z*(1.181f*Arc(x,0,1));}
        V root=track(u);
        Stand(root,104-5*walk,P(2,1.57f,-.3f),2.88f*walk,0,.57f*(1-E(t,2.74f,4.4f)),t+1);
        for(int j=0;j<2;j++){
           float tick=u*8;
           int active=Mathf.Min(7,Mathf.FloorToInt(tick));
           bool moving=active%2==j;
           float last=moving?Mathf.Max(0,active-1):active;
           float v=moving?Mathf.Lerp(last,Mathf.Min(8,active+1),E(tick,active,active+1)):active;
           if(j==0&&active>=6)v=Mathf.Lerp(v,8,E(tick,6,7));
           V spot=track(v/8);V rel=xiao.root.InverseTransformPoint(spot);
           xiao.Foot(j,rel+P((2*j-1)*.144f,0,.041f*(2*j-1)),j*22-11,0,moving?.087f*Arc(tick,active,active+1):0);
           var sh=xiao.ankles[j].Find("Contact");sh.position+=Y*spot.y;
        }
        xiao.Drape(.076f+.24f*walk);
    }
    public void Support(int k) {
        float t=time=k/24f;
        bool step=shot=="ep05_s6_st4";
        if(!step) {
           stage.opt.body=false;stage.opt.props=false;
           stage.SetPose(ActionId.Lesson,-5,Angle.Master,stage.opt);
        }
        if(shot=="ep05_s2_st1"){
           xiao.root.gameObject.SetActive(false);art.root.Find("Student contact").gameObject.SetActive(false);
           Swarm(t);Place(ToUnity(46.392f,-24.711f,1.84207f),ToUnity(46.408f,-22.851f,2.73853f),27,V.zero,0);
        } else if(shot=="ep05_s2_st2"){
           Guard(t);
           Place(ToUnity(47.744f,-19.339f,2.44076f),ToUnity(47.632f,-23.138f,2.39428f),34,ToUnity(-.178f,-.29f,.081f),E(t,0,3.6f));
        } else if(step) {
           stage.SetPose(ActionId.Lesson,(t-12.6666667f)*30,Angle.Master,stage.opt);
           Backstep(t);
           Place(ToUnity(-.434f,-5.595f,1.193f),ToUnity(.913f,-.649f,.993f),48,ToUnity(.076f,.475f,.111f),E(t,.48f,7.18f));
        } else if(shot=="ep05_s7_st2"){
           float shift=E(t,.3f,4.4f),react=E(t,6.12f,7.32f);
           V p=Local(ToUnity(-1.198f,-3.651f,-.191f));
           Stand(p,105+37*shift,P(3.9f,1.8f+2.18f*shift-1.932f*react,-.304f-4.9f*shift),-1-3*shift+6*react,0,.29f*(1-E(t,.26f,3.16f)),t);
           Place(ToUnity(-.567f,-9.732f,1.394f),ToUnity(.428f,.308f,1.611f),26,V.zero,0);
        }else throw new ArgumentException(shot);
    }
 }
}
