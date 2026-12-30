using UnityEngine;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
using static C6.Math3;

namespace C6 {
// One metre per unit. J43 silhouette with joint-driven cloth, no scene caches.
public static class Tailor {
    static readonly Color Shade=Col(0x353c41), Seam=Col(0x786e5c), Fold=Col(0x575b59),
        Brow=Col(0x302123), Tie=Col(0x746c60), Tint=Col(0x84503c), Shoe=Col(0x2b2928);
    static float Pulse(Body b,float phase)=>S(phase+3.9f*b.time)+.53f*S(1.61f*phase+6.4f*b.time);
    public static void Build(Part m,Body b,bool plain,bool sword,bool point,bool seated,bool hush=false) {
        Leg(m,b,-1);Leg(m,b,1);
        Garment(m,b,plain,seated);
        Chest(m,b,plain);
        Arm(m,b,-1,plain,sword,point,hush);
        Arm(m,b,1,plain,false,false);
        Face(m,b,plain);
    }
    static void Leg(Part m,Body b,int s) {
        var foot=s<0?b.ankleR:b.ankleL;
        var knee=s<0?b.kneeR:b.kneeL;
        var hip=s<0?b.hipR:b.hipL;
        var r=b.yaw*Q.Euler(0,-s*12,0);
        float airborne=E(foot.y,.22f,.56f);
        r=Q.Slerp(r,b.chest*Q.Euler(-21,-s*8,0),airborne*.86f);
        if(b.onDeck)r=Performance.FlightTilt(b.time)*Q.Euler(0,83-s*5,0);
        m.Rod(hip,knee,.091f,.064f,Shade,12,1,.83f);m.Ball(knee,.066f,Shade,0,.83f);
        m.Rod(knee,foot,.072f,.047f,Ink,12,1,.84f);
        V f=foot+(knee-foot)*.38f;
        m.Rod(foot,f,.048f,.063f,Tie,12,1,.79f);
        for(int j=0;j<5;j++){
            var a=V.Lerp(foot,f,(j+.18f)*.18f);var d=V.Lerp(foot,f,(j+1)*.18f);
            m.Rod(a,d,.054f+.002f*j,.055f+.002f*j,Shade,12,1,.84f);
        }
        m.Ell(foot+r*P(0,-.0605f,-.052f),P(.057f,.0185f,.132f),Seam,r,16,6,1,.69f);
        m.Ell(foot+r*P(0,-.033f,-.048f),P(.056f,.042f,.13f),Shoe,r,16,7,1,.8f);
        m.Ell(foot+r*P(0,-.002f,-.016f),P(.051f,.049f,.072f),Shoe,r,12,6,1,.8f);
        m.Thread(foot+r*P(-.044f,-.034f,-.142f),foot+r*P(0,-.029f,-.204f),foot+r*P(.044f,-.034f,-.142f),.0026f,.0026f,Seam);
    }
    static V BendLeg(V hip,V knee,V ankle,float u){
        V a=V.LerpUnclamped(hip,knee,2*u),d=V.LerpUnclamped(knee,ankle,2*u-1);
        return V.Lerp(a,d,E(u,.36f,.64f));
    }
    static void Garment(Part m,Body b,bool plain,bool sit){
        const int rings=48,steps=13;
        V side=b.yaw*X, back=b.yaw*Z;
        float scale=plain?.61f:.93f;
        for(int i=0;i<=steps;i++) {
            float u=(float)i/steps,t=u*scale;
            V r=BendLeg(b.hipR,b.kneeR,b.ankleR,t),l=BendLeg(b.hipL,b.kneeL,b.ankleL,t);
            V a=(r+l)*.5f;
            var follow=Q.Slerp(b.chest,b.yaw,E(t,0,.28f));
            V down=Dir(a-b.hips,follow*-Y);
            var localSide=Dir(V.ProjectOnPlane(side,down),side);
            var localBack=Dir(V.Cross(down,localSide),back);
            if(sit && u>.1f){
                V contour=Dir(V.Lerp((b.kneeL+b.kneeR)*.5f-b.hips,(b.ankleL+b.ankleR-b.kneeL-b.kneeR)*.5f,E(t,.36f,.63f)),-Y);
                localBack=Dir(V.Cross(contour,localSide),back);
            }
            float sw=Mathf.Abs(V.Dot(l-r,localSide))*.5f;
            float sd=Mathf.Abs(V.Dot(l-r,localBack))*.5f;
            float width=L(.164f,Mathf.Max(sw+.091f,.203f+.086f*t),E(t,-.06f,.28f));
            float depth=L(.125f,Mathf.Max(sd+.085f,.164f+.061f*t),E(t,0,.45f));
            float drift=u*u*b.wind;
            V hem=localBack*.105f+localSide*(.089f+.039f*Pulse(b,-1.6f));
            for(int j=0;j<rings;j++) {
                float v=(float)j/rings*TAU;
                float pleat=.010f*C(12*v+.53f*t)+.0055f*S(7*v-.58f*t)+.003f*C(18*v);
                float fly=.032f*Pulse(b,v*4)*drift;
                float loose=Mathf.Max(0,L(.007f,.067f,u)*drift*(1.19f+S(v)));
                V p=a+localSide*C(v)*(width+pleat+fly+loose)+localBack*S(v)*(depth+pleat+fly+loose);
                p+=hem*drift+down*(.011f*C(8*v+.37f)+.006f*S(5*v))*u;
                p-=down*.06f*(1-u);
                p.y=Mathf.Max(p.y,.032f);
                Color c=Color.Lerp(Shade,Fold,.56f+.245f*S(v*5)+.17f*C(v*11));
                if(j==34)c=Seam;
                if(i==steps)c=Color.Lerp(c,Seam,.59f);
                m.Vertex(p,c,1,.946f);
            }
            if(i>0)m.Stitch(rings);
        }
    }
    static void Chest(Part m,Body b,bool plain){
        var q=b.chest;
        V O(float x,float y,float z)=>b.hips+q*P(x,y,z);
        m.Rod(b.top-q*Y*.052f,b.head,.083f,.056f,Skin,14,1);
        void Band(float y,float w,float d,Color col,bool start=false,float tone=1) {
            m.Ring(O(0,y,-.004f),q*X*w,q*Z*d,32,col,1,tone);
            if(!start)m.Stitch(32);
        }
        Band(-.055f,.15f,.10f,Robe,true);
        Band(.059f,.16f,.122f,Shade);
        Band(.15f,.172f,.125f,Robe);
        Band(.277f,.187f,.133f,Robe);
        Band(.392f,.209f,.132f,Robe);
        Band(.462f,.19f,.103f,Robe);
        Band(.501f,.113f,.087f,Seam);
        Band(.528f,.079f,.066f,Bone);
        Band(.533f,.063f,.059f,Bone);
        void Lapel(V a,V d,V e,float width,Color col) {
            V side=V.Cross(e-a,-Z).normalized;
            for(int i=0;i<=14;i++) {
                var u=i/14f;
                V p=B(a,d,e,u);
                for(int j=-1;j<=1;j++){
                    V h=p+side*(width*j)+Z*(.009f*j*j);
                    m.Vertex(b.hips+q*h,j==1?Color.Lerp(col,Seam,.52f):col,1);
                }
                if(i>0)m.Stitch(3,false);
            }
        }
        Lapel(P(-.075f,.516f,-.05f),P(-.047f,.417f,-.167f),P(.072f,.345f,-.135f),.023f,Bone);
        Lapel(P(.075f,.516f,-.05f),P(.045f,.434f,-.167f),P(-.049f,.327f,-.144f),.024f,Bone);
        Lapel(P(-.099f,.498f,-.042f),P(-.103f,.413f,-.158f),P(.056f,.266f,-.139f),.031f,Fold);
        Lapel(P(.106f,.498f,-.042f),P(.094f,.367f,-.207f),P(-.117f,.105f,-.117f),.038f,Fold);
        m.Thread(O(.095f,.484f,-.068f),O(.086f,.349f,-.211f),O(-.127f,.113f,-.117f),.004f,.004f,Seam);
        Band(.065f,.171f,.134f,Tea,true,.76f);Band(.072f,.173f,.14f,Tint,false,.76f);
        Band(.115f,.173f,.139f,Tea,false,.77f);Band(.121f,.17f,.134f,Tint,false,.76f);
        var center=O(0,.092f,-.145f);
        m.Box(center,P(.052f,.042f,.01f),Brass,q,2,.94f);
        m.Box(center-q*Z*.006f,P(.039f,.028f,.008f),Tea,q,0,.77f);
        m.Rod(center-q*P(0,0,.011f),center+q*P(.029f,0,-.011f),.004f,.003f,Brass,7,2);
    }
    static void Arm(Part m,Body b,int s,bool plain,bool sword,bool point,bool hush=false){
        V o=s<0?b.shoulderR:b.shoulderL,a=s<0?b.elbowR:b.elbowL,p=s<0?b.palmR:b.palmL;
        V dir=Dir(p-a,-Y);V end=p-.077f*dir;
        V normal=b.chest*X;
        m.Ell(o,P(.083f,.077f,.1f),Robe,b.chest,14,8,1,.963f);
        var sag=V.ProjectOnPlane(-Y,dir);
        float size=plain?.72f:1;
        for(int i=0;i<=12;i++){
            float u=i/12f;
            V start=V.Lerp(o,a,u),last=V.Lerp(a,end,u);
            V c=B(o,a*2-(o+end)*.5f,end,u);
            c=V.Lerp(B(o,a,end,u),c,.49f);
            V axis=Dir(last-start,dir);
            normal=Dir(V.ProjectOnPlane(normal,axis),Axis(axis)*X);
            V off=V.Cross(normal,axis);
            float r=size*L(.084f,.109f,u);
            for(int j=0;j<16;j++){
                float v=TAU*j/16;
                V w=normal*C(v)+off*S(v);
                V at=c+w*(r+.005f*S(v*5+u));
                at+=sag*size*(.038f+.051f*u)*u+axis*(.008f*S(7*v)*u);
                at+=b.wind*size*.021f*u*u*(b.chest*Z)*Pulse(b,v);
                var tint=i==12?Seam:i==11?Shade:Color.Lerp(Robe,Fold,.54f+.31f*S(v*4+u*.8f));
                m.Vertex(at,tint,1,.94f);
            }
            if(i>0)m.Stitch(16);
        }
        m.Rod(a,end,.059f,.042f,Bone,13,1,.87f);
        m.Rod(end-dir*.058f,end+dir*.007f,.061f,.053f,Bone,14,1,.96f);
        m.Rod(end,p,.033f,.039f,Palm,10);
        if(b.press>0||b.press<0&&s<0){
            V front=Dir(V.Lerp(dir,b.yaw*P(s*.13f,b.press>0?-.075f:0,-1),Mathf.Abs(b.press)),dir);
            Q flat=Q.LookRotation(front,Y);
            V wide=flat*X;
            m.Ell(p,P(.039f,.024f,.057f),Palm,flat,13,8);
            for(int j=0;j<4;j++){
                V at=p+wide*((j-1.5f)*.017f);
                float len=.097f+.007f*S(j*1.8f);
                m.Thread(at+front*.036f,at+front*.077f-Y*(b.press<0?.014f:0),at+front*len-Y*(b.press<0?.017f:.009f),.009f,.007f,Palm);
            }
            m.Thread(p-wide*(s*.027f),p-wide*(s*.052f)+front*.014f,p-wide*(s*.061f)+front*.04f-.009f*Y,.012f,.009f,Palm);
            return;
        }
        if(b.jars) {
            bool lid=s<0;
            float grip=lid?b.hand:b.grip;
            V front=Dir(V.Lerp(dir,b.yaw*(-Z),grip),dir);
            V wide=Dir(V.Cross(front,Y),b.yaw*X);
            Q flat=Q.LookRotation(front,V.Lerp(Y,b.yaw*X*.02f+Y,1-grip));
            m.Ell(p,P(.034f,.025f,.042f),Palm,flat,13,8);
            for(int j=0;j<4;j++){
                V at=p+wide*((j-1.5f)*.016f);
                V knuckle=at+front*.052f+(lid?-.019f:.008f)*Y*grip;
                V tip=at+front*(lid?.068f:.059f)+(lid?-.055f:.014f)*Y*grip;
                m.Thread(at+front*.022f,knuckle,tip,.009f,.007f,Palm);
            }
            m.Thread(p+wide*(s*.025f),p+wide*(s*.054f),p+wide*(s*.066f)+(lid?-.046f:.014f)*Y*grip,.012f,.009f,Palm);
            return;
        }
        if(b.tray>0){
            // Open palm under the rear lip. The receiving hands take the front edge.
            V front=Dir(V.Lerp(dir,b.yaw*(-Z),b.tray),dir);
            V wide=Dir(V.Cross(front,Y),b.yaw*X);
            Q flat=Q.LookRotation(front,Y);
            m.Ell(p,P(.034f,.025f,.042f),Palm,flat,13,8);
            for(int j=0;j<4;j++){
                V basept=p+wide*((j-1.5f)*.015f);
                m.Thread(basept+front*.022f,basept+front*.043f+.007f*Y,basept+front*.059f+.014f*Y,.009f,.007f,Palm);
            }
            m.Thread(p+wide*(s*.024f),p+wide*(s*.046f)+.011f*Y,p+wide*(s*.045f)+front*.03f+.018f*Y,.012f,.009f,Palm);
            return;
        }
        V across=Dir(V.Cross(dir,b.chest*(s*X)),b.chest*Z);
        V inwards=Dir(V.Cross(dir,across),-s*X);
        V forward=hush?Dir(V.Lerp(dir,b.look*Y,b.hand),dir):point?Dir(V.Lerp(dir,b.chest*Y,.64f),dir):dir;
        if(hush)across=Dir(V.Lerp(across,b.look*X,b.hand),across);
        float curl=s<0?b.hand:b.grip;
        if(sword)curl=1;
        m.Ell(p-dir*.012f,P(.036f,.058f,.029f),Palm,Axis(dir),10,6);
        for(int j=0;j<4;j++) {
            V basept=p+dir*.019f+across*((1.5f-j)*.0172f);
            float angle=point&&j<(hush?1:2)?.07f:curl;
            float extent=(.073f+.007f*S(j*1.8f))*(j==3?.83f:1);
            V tip=Dir(forward*(1-1.32f*angle)+inwards*(angle+.03f),forward);
            V d=basept+tip*(extent*.68f)+forward*extent*.32f;
            m.Thread(basept,basept+forward*extent*.68f,d,.01f,.007f,Palm,5);
            m.Ball(d,.0072f,Skin,0,1,6);
        }
        V thumb=p-dir*.031f+across*.028f;
        m.Thread(thumb,p+across*.044f+inwards*.032f,p+inwards*.032f+dir*.017f,.015f,.009f,Palm);
    }
    static void Face(Part m,Body b,bool plain) {
        Q q=b.look; V h=b.head;
        V H(float x,float y,float z)=>h+q*P(x,y,z);
        m.Ell(h,P(.084f,.121f,.091f),Skin,q,20,14);
        m.Ell(H(0,-.045f,-.014f),P(.070f,.083f,.078f),Skin,q,16,12);
        m.Ell(H(0,-.018f,-.086f),P(.013f,.036f,.017f),Palm,q*Q.Euler(-16,0,0),12,7);
        m.Ell(H(0,-.037f,-.099f),P(.014f,.012f,.013f),Palm,q);
        for(int s=-1;s<=1;s+=2) {
            m.Ell(H(.082f*s,-.017f,.001f),P(.014f,.032f,.018f),Palm,q);
            m.Ell(H(.079f*s,.018f,.006f),P(.012f,.064f,.045f),Hair,q);
            m.Thread(H(.011f*s,.018f,-.091f),H(.039f*s,.027f,-.087f),H(.062f*s,.017f,-.064f),.0056f,.0024f,Brow,6,7,.72f);
            float v=.0052f*b.blink;
            m.Ell(H(.034f*s,.002f,-.083f),P(.018f,v,.004f),Bone,q*Q.Euler(0,-s*19,0),8,4);
            m.Ell(H(.033f*s,.002f,-.088f),P(.005f,v,.003f),Hair,q,7,4,0,.6f);
            m.Thread(H(.014f*s,.003f,-.090f),H(.036f*s,.004f+v,-.091f),H(.055f*s,.006f,-.072f),.0025f,.0017f,Ink,6,6,.71f);
            m.Thread(H(.004f*s,-.051f,-.091f),H(.039f*s,-.055f,-.101f),H(.071f*s,-.081f,-.083f)+q*X*(b.wind*.009f*S(b.time*3)),.006f,.0008f,Hair,9,7,.64f);
            m.Thread(H(s*.056f,.08f,-.04f),H(s*.089f,-.035f,-.043f),H(s*.079f,-.126f,-.038f)+b.wind*P(.04f,0,.034f*S(4*b.time)),.004f,.0012f,Hair);
        }
        m.Ell(H(0,-.063f,-.091f),P(.029f,.0028f+.008f*b.mouth,.0028f),Tint,q,10,4,0,.75f);
        m.Ell(H(0,.023f,.036f),P(.092f,.126f,.094f),Hair,q,22,12,0,.72f);
        m.Ell(H(0,.082f,.004f),P(.086f,.061f,.087f),Brow,q,18,9,0,.71f);
        for(int j=-4;j<=4;j++){
            float i=j/4f;
            m.Thread(H(.068f*i,.081f-.027f*i*i,-.064f+.017f*i*i),H(.09f*i,.154f,.005f),H(.017f*i,.146f,.051f),.012f,.01f,Color.Lerp(Hair,Tie,.09f+.08f*C(j*3)),8,7,.69f);
        }
        m.Ell(H(0,.135f,.046f),P(.061f,.021f,.054f),Tie,q,15,7,1,.91f);
        m.Ell(H(0,.146f,.046f),P(.052f,.019f,.054f),Ash,q*Q.Euler(0,0,13),15,7,1,.94f);
        m.Ell(H(0,.174f,.051f),P(.044f,.038f,.04f),Hair,q,15,8,0,.71f);
        for(int j=-3;j<=3;j++) {
            float u=j/3f;
            V sweep=P(.04f*b.wind*(1+.3f*S(b.time*4)),0,.033f*b.wind*S(3*b.time));
            V tail=H(.009f*u,-.212f+.032f*u*u,-.139f)+sweep;
            m.Thread(H(.022f*u,-.107f,-.07f),H(.017f*u,-.159f,-.092f)+sweep*.38f,tail,.009f,.0011f,j%2==0?Hair:Brow,8,6,.69f);
        }
    }
}
}
