using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
// The squat apparition, cup, open robe and debris are authored for 370 only.
// All pose anchors below are in local metres before the scale set on the guest.
public sealed class WineGuest {
    readonly Workshop w;
    public readonly Transform root,spine,head,bottle,jug,neck,shards,broken;
    readonly Transform[] knee=new Transform[2],leg=new Transform[2],shin=new Transform[2],boot=new Transform[2];
    readonly Transform[] shoulder=new Transform[2],elbow=new Transform[2],arm=new Transform[2],fore=new Transform[2],palm=new Transform[2];
    readonly Transform[,] fingers=new Transform[2,4];
    readonly Transform[] flap=new Transform[2],sleeve=new Transform[2];
    readonly Transform[] flake=new Transform[29];
    readonly Material copper,oxide,ivory,dew,plain,trouser,clay,night,cap;
    public V Palm=>palm[0].position;
    public V Mouth=>head.TransformPoint(new V(0,-.061f,.121f));
    public V Ground=>root.TransformPoint(new V(.009f,.014f,.68f));
    public V Pot=>bottle.TransformPoint(U*.611f);
    public float armReach,gripError;
    public V WristA=>palm[0].position;
    public V WristB=>palm[1].position;
    public WineGuest(Workshop kit,Transform core,Transform prop){
        w=kit;root=Node(core,"370 • 显形独立骨架");spine=Node(root,"躯干");head=Node(spine,"头",new V(0,.577f,.069f));
        jug=Node(prop,"酒器 • 完整和碎片");bottle=Node(jug,"落下之前");neck=Node(bottle,"口沿");
        shards=Node(jug,"酒器破开");broken=Node(jug,"落地半壳");
        copper=w.Dye("AA5843",0,.039f);oxide=w.Dye("7C3A29",0,.022f);
        ivory=w.Dye("F0EEE6",5,.12f);dew=w.Dye("D9DFE3",1,.029f);plain=w.Dye("A2A9AF",1,.048f);
        trouser=w.Dye("245362",5,.045f);night=w.Dye("312226",4);clay=w.Dye("A67648",4,.021f);
        cap=w.Dye("764325",4);
        w.Shape(spine,"圆腹",copper,S(-.088f,.156f,.133f),S(.044f,.274f,.235f,.025f),S(.133f,.299f,.247f,.031f),S(.223f,.283f,.225f,.022f),S(.34f,.308f,.195f),S(.405f,.281f,.171f),S(.45f,.198f,.136f),S(.493f,.108f,.105f,.012f));
        w.Ball(spine,"腹凹",oxide,new V(0,.091f,.273f),new V(.009f,.014f,.004f));
        w.Shape(spine,"颈",copper,S(.401f,.113f),S(.56f,.093f,.093f,.055f));
        w.Shape(head,"额顶",copper,S(-.129f,.038f,.041f,.051f),S(-.094f,.089f,.104f,.018f),S(-.051f,.112f,.108f,.016f),S(.009f,.121f,.128f),S(.064f,.114f,.124f),S(.106f,.088f,.1f),S(.136f,.047f,.055f),S(.147f,.001f));
        w.Tube(head,"鼻",copper,.014f,.024f,new V(0,.017f,.122f),new V(0,-.04f,.148f));
        w.Ball(head,"口",oxide,new V(0,-.067f,.118f),new V(.036f,.010f,.009f));
        w.Tube(head,"唇",night,.005f,.004f,new V(-.032f,-.066f,.114f),new V(.003f,-.063f,.127f),new V(.031f,-.066f,.114f));
        w.Tunic(root,"裤腰",trouser,9,.045f,S(-.117f,.221f,.153f),S(-.032f,.284f,.201f),S(.018f,.266f,.20f)).SetParent(spine,false);
        // Layered outer garment follows the torso. Both front panels have separate wind response.
        var rear=w.Surface("开衫后片",21,36,(r,i)=>{
            float a=1.133f+4.017f*i/36f,t=r/20f;
            float pleat=1+.035f*Sin(11*a-2*t);
            float radius=(.382f-.067f*t+.064f*Sin(PI*t))*pleat;
            return new V(Sin(a)*radius,-.052f+.518f*t,Cos(a)*(.312f-.129f*t)*pleat-.019f);
        },false);
        w.Put(spine,"背衣",rear,dew);
        for(int j=0;j<2;j++){
            float s=j*2-1;
            w.Ball(head,"耳",copper,new V(.12f*s,-.028f,.002f),new V(.026f,.044f,.021f));
            w.Ball(head,"耳窝",oxide,new V(.139f*s,-.022f,.01f),new V(.01f,.021f,.011f));
            w.Ball(head,"眼",ivory,new V(.046f*s,-.012f,.12f),new V(.016f,.0058f,.007f));
            w.Ball(head,"瞳",night,new V(.044f*s,-.012f,.126f),new V(.006f,.006f,.004f));
            w.Tube(head,"眉",night,.0093f,.002f,new V(.017f*s,.011f,.131f),new V(.061f*s,.024f,.114f),new V(.093f*s,.016f,.084f));
            w.Tube(head,"眼睑",oxide,.004f,.002f,new V(.024f*s,-.011f,.127f),new V(.046f*s,-.007f,.127f),new V(.083f*s,-.015f,.103f));
            w.Ball(spine,"肩胸",copper,new V(.135f*s,.305f,.133f),new V(.163f,.098f,.102f));
            flap[j]=Node(spine,"白衣侧片",new V(s*.158f,.428f,.015f));
            var cloth=w.Surface("前襟",19,21,(r,i)=>{
                float a=1.87f*i/21,t=1-r/18f;
                float d=t*(.066f+.011f*Sin(15*a+4*t));
                return new V(s*(.092f*Sin(a)+.029f*t+.121f*Sin(a)*t+d),.044f-.547f*t+.038f*Sin(PI*t)*Sin(a),
                    Cos(a)*(.139f+.168f*t)*(1+.027f*Sin(17*a+4*t))+.032f);
            },false);
            w.Put(flap[j],"风襟",cloth,ivory);
            V[] edge=new V[19];var vs=cloth.vertices;
            for(int r=0;r<19;r++)edge[r]=vs[r*22];
            w.Tube(flap[j],"衣缘",dew,.015f,.012f,edge);
            shoulder[j]=w.Ball(root,"肩",copper,V.zero,V.one*.105f);
            elbow[j]=w.Ball(root,"肘",copper,V.zero,V.one*.077f);
            arm[j]=w.Shape(root,"上臂",copper,S(-.049f,.083f),S(.18f,.105f),S(.46f,.093f),S(.72f,.088f),S(1,.073f));
            fore[j]=w.Shape(root,"前臂",copper,S(-.021f,.074f),S(.26f,.078f),S(.64f,.057f),S(1,.045f));
            sleeve[j]=w.Tunic(root,"脱肩袖",ivory,6,.097f,S(-.102f,.096f),S(.047f,.146f),S(.22f,.156f),S(.47f,.139f),S(.66f,.165f),S(.71f,.127f),S(.72f,.113f));
            palm[j]=Node(root,"手掌");
            w.Ball(palm[j],"掌底",copper,F*.032f,new V(.064f,.031f,.079f));
            for(int k=0;k<4;k++){
                float a=(k-1.5f)*.028f*s;
                fingers[j,k]=Node(palm[j],"指 "+k,new V(a,0,.076f));
                V p=new V(a*.167f,-.003f,.048f);
                w.Tube(fingers[j,k],"指腹",copper,.014f,.009f,V.zero,p,new V(a*.326f,-.008f,k==1?.097f:k==3?.068f:.086f));
            }
            w.Tube(palm[j],"拇指",copper,.021f,.013f,new V(-s*.043f,.007f,.022f),new V(-s*.078f,-.005f,.041f),new V(-s*.09f,-.024f,.079f));
            leg[j]=w.Tunic(root,"裤腿",trouser,9,.043f,S(-.1f,.123f),S(.11f,.172f),S(.56f,.156f),S(.96f,.135f),S(1.06f,.111f));
            knee[j]=w.Ball(root,"膝",trouser,V.zero,V.one*.129f);
            shin[j]=w.Tunic(root,"束口",dew,8,.041f,S(-.03f,.108f),S(.20f,.088f),S(.38f,.103f),S(.54f,.085f),S(.63f,.091f),S(.68f,.081f),S(.95f,.07f),S(1,.063f));
            w.Tunic(shin[j],"裤口",trouser,10,.047f,S(-.03f,.13f),S(.12f,.139f),S(.29f,.136f),S(.33f,.106f));
            w.Shape(shin[j],"缠带",plain,S(.63f,.092f),S(.68f,.083f));
            boot[j]=Node(root,"白靴",new V(.51f*s,0,s*.063f));
            boot[j].localRotation=Q.Euler(0,s*51,0);
            w.Shape(boot[j],"白靴",ivory,S(.018f,.085f,.188f,.066f),S(.042f,.091f,.188f,.066f),S(.093f,.078f,.144f,.035f),S(.147f,.055f,.083f));
            w.Shape(boot[j],"深底",night,S(0,.089f,.189f,.066f),S(.018f,.091f,.191f,.066f));
        }
        w.Shape(neck,"束口",cap,S(0,.042f),S(.022f,.043f),S(.029f,.033f),S(.074f,.042f));
        w.Shape(bottle,"小腹",cap,S(.068f,.036f),S(.119f,.122f),S(.214f,.166f),S(.291f,.149f),S(.357f,.091f),S(.389f,.106f));
        w.Shape(bottle,"腰",clay,S(.347f,.103f),S(.369f,.121f),S(.385f,.116f));
        w.Shape(bottle,"大腹",clay,S(.375f,.107f),S(.418f,.171f),S(.507f,.241f),S(.614f,.269f),S(.688f,.255f),S(.763f,.213f),S(.839f,.126f),S(.872f,.051f),S(.877f,.001f));
        w.Ball(bottle,"底斑",cap,new V(.072f,.852f,.051f),V.one*.028f);
        w.Shape(broken,"余壳",clay,S(.009f,.27f),S(.065f,.248f),S(.119f,.188f),S(.17f,.101f),S(.181f,.006f));
        for(int j=0;j<flake.Length;j++){
            int k=j;
            Mesh shard=w.Surface("碎陶面",4,5+(k%4),(r,i)=>{
                float a=2*PI*i/(5+k%4);
                float rugged=.8f+.16f*Sin(k+5*a)+.18f*Sin(2*a+.3f*k);
                float radius=(r==1||r==2)?rugged:.001f;
                return new V(.097f*Sin(a)*radius,(r<2?-.015f:.018f)+.019f*radius*Cos(a),.055f*Cos(a)*radius);
            });
            flake[j]=w.Put(shards,"碎片 "+j,shard,j%3==1?cap:clay);
        }
    }
    static void Bone(Transform p,V a,V b,V pole,float scale){
        Span(p,a,b,pole);
        p.localScale=new V(1,V.Distance(a,b)/scale,1);
    }
    public void Pose(float f,float lift,float drop,float spread,V point,float scale){
        float k=Clamp01(drop);
        float inhale=Cos(.111f*f)*.0033f;
        root.position=point;root.rotation=Q.Euler(0,-114,0);root.localScale=V.one*scale;
        jug.SetPositionAndRotation(point,root.rotation);jug.localScale=V.one*scale;
        spine.localPosition=new V(0,.68f+.028f*lift-.271f*k+inhale,-.043f-.084f*k);
        spine.localRotation=Q.Euler(-6+3*lift+57*k,2-7*k,1.4f*Sin(f*.059f));
        head.localRotation=Q.Euler(-27+24*lift-31*k,3-17*lift-6*k,-5+8*k);
        V mouth=root.InverseTransformPoint(Mouth);
        Q turn=Q.Euler(46-8*lift+119*k,4-5*k,6-6*k);
        V start=mouth+new V(.016f,.133f*lift,.019f+.026f*lift);
        // Solve the common grip first, then the two hands against the pot. No separate wrist arc in mid-air.
        V shoulderMid=root.InverseTransformPoint(spine.TransformPoint(new V(0,.352f,.027f)));
        V high=(start+turn*U*.312f)-shoulderMid;
        V low=new V(.009f,.43f,.585f)-shoulderMid;
        V arc=V.Slerp(high,low,k);
        if(k>.001f){
            V upper=new V(.02f,.545f,.321f);V lower=new V(.006f,-.25f,.4f);
            arc=V.Lerp(arc,V.Slerp(upper,lower,k)*1.12f,Sin(PI*k));
        }
        V pivot=shoulderMid+V.ClampMagnitude(arc,.697f);
        bottle.localPosition=pivot-turn*U*.312f;bottle.localRotation=turn;
        armReach=gripError=0;
        for(int j=0;j<2;j++){
            float s=j*2-1;
            V a=spine.TransformPoint(new V(.158f*s,.016f,0)),b=boot[j].TransformPoint(.117f*U);
            V q=Joint(a,b,.394f*scale,.368f*scale,root.rotation*(F*.68f+R*(.99f*s)));
            Bone(leg[j],a,q,root.forward,scale);Bone(shin[j],q,b,root.forward,scale);knee[j].position=q;
            flap[j].localRotation=Q.Euler(5-53*k+11*spread,-8*k*s, (4+29*k+18*spread)*s);
            var u=spine.TransformPoint(new V(.277f*s,.352f,.027f));
            shoulder[j].position=u;
            V grip=bottle.TransformPoint(new V(s*(j==1?.183f:.158f),j==1?.237f:.356f,-.013f));
            V dest=root.TransformPoint(new V(.141f*s,.081f+.006f*spread,.428f));
            float letGo=Ease(125.03f,126.59f,f);
            V wrist=V.Lerp(grip,dest,letGo);
            armReach=Max(armReach,(u-wrist).magnitude/scale);
            wrist=u+V.ClampMagnitude(wrist-u,.816f*scale);
            if(letGo==0)gripError=Max(gripError,(grip-wrist).magnitude);
            V joint=Joint(u,wrist,.422f*scale,.396f*scale,root.rotation*(s*R*.85f-U*(.44f-.71f*k)+.11f*F));
            elbow[j].position=joint;
            Bone(arm[j],u,joint,root.forward,scale);Bone(fore[j],joint,wrist,root.right,scale);
            Bone(sleeve[j],u,joint,root.forward,scale);
            sleeve[j].rotation=Q.Slerp(root.rotation*Q.Euler(173,0,16*s),root.rotation*Q.Euler(-111,0,65*s),k);
            V inside=(bottle.TransformPoint(U*(j==1?.243f:.369f))-wrist).normalized;
            V along=V.ProjectOnPlane(bottle.up,inside).normalized;
            palm[j].position=wrist;
            palm[j].rotation=Q.Slerp(Q.LookRotation(along,-inside),root.rotation*Q.Euler(22,6*s,3*s),letGo);
            for(int i=0;i<4;i++)fingers[j,i].localRotation=Q.Euler(21-27*k,(i-1.5f)*8.2f*s*k,0);
        }
        Toggle(bottle,k<.979f);
        Toggle(broken,k>=.979f&&f<127.78f);broken.localPosition=new V(.009f,0,.68f);
        Toggle(shards,k>=.979f);
        for(int j=0;j<flake.Length;j++){
            var part=flake[j];
            float t=Max(0,(f-125.77f-.27f*(j%4))/50);
            bool on=j<11||f>=127.78f;Toggle(part,on);
            if(!on)continue;
            float radius=j<11?.256f:.046f;
            float v=1.13f+.35f*(j%5),reach=.117f+.059f*(j%8);
            float a=j*2.4f,age=Clamp01(t*v/reach);
            V dir=new V(Cos(a),0,Sin(a));
            float r=radius+reach*age*(2-age);
            float size=.43f+.139f*(j%5);
            float h=Max(0,(.65f+.11f*(j%5))*t-4.905f*t*t);
            part.localPosition=new V(.009f,.033f*size+h,.68f)+dir*r;
            part.localScale=V.one*size;
            part.localRotation=Q.Euler(46*Sin(PI*age),j*74+155*age,3+Cos(j)*55*Sin(PI*age));
        }
    }
}
}
