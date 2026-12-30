using UnityEngine;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
using static C6.Math3;
using static C6.Performance;

namespace C6 {
public sealed partial class Stage {
    void Ritual(){
        Props.Altar(items,air,t,opt.white);
        bool stopped=id==ActionId.Trance;
        float v=stopped?33:t;
        float sip=E(v,1.05f,1.86f)-E(v,3.14f,3.89f)+E(v,5.89f,6.66f)-E(v,7.39f,8.04f);
        Props.Held(items,b,sip,E(v,31.25f,31.76f));
        if(v<7.42f)return;
        float seg=RitualBeat(v);
        V d=v<14.78f?Path(v,(7.42f,P(-.61f,.455f,-.275f)),(8.89f,P(-.426f,.83f,-.24f)),(11.3f,P(-.88f,.38f,-.31f)),(13.05f,P(-.124f,.973f,-.134f)),(14.78f,P(-.66f,.78f,-.11f))):
            Path(seg,(0,P(-.66f,.78f,-.11f)),(.91f,P(.062f,.94f,-.25f)),(1.54f,P(.27f,.416f,-.855f)),(2.11f,P(-.38f,.081f,-1)),(2.57f,P(-.975f,.02f,-.295f)),(3.39f,P(-.87f,.52f,.126f)),(4.01f,P(-.187f,.901f,.311f)),(4.8f,P(-.823f,.31f,-.411f)),(5.78f,P(-.66f,.78f,-.11f)));
        d=V.Slerp(d,P(-.83f,.144f,.494f),E(v,30.89f,32.03f));
        var blade=new Blade(b.palmR,d,E(v,7.416f,7.69f));
        Sword(blade);targetPoint=b.palmR;
        float k=Arc(seg,1.95f,3.1f);
        if(k>0&&v>14.78f&&v<30.7f){
            air.Mist(blade.tip+.03f*Y,X*.22f,Y*.055f,Col(0xffdec1,.35f*k));
            Spray(P(-.47f,.925f,-.788f),U(seg,2.55f,2.94f),5,.24f,Col(0xe6cf9d,.71f));
        }
    }
    void Rescue(){
        V p=P(-.66f,0,.012f);
        float impact=3.80f;
        float lodged=3.99f;
        float van=1-E(t,4.67f,5.87f);
        // Keep the forest floor between the vanishing target and the arriving swordsman.
        // Radial threads buckle only after impact. No second projectile or spirit.
        if(!opt.white&&!opt.bare) {
            V Knot(int row,int ray) {
                float a=ray*TAU/17f+.043f*S(ray*TAU/17f*3f);
                float span=.19f+row*.223f;
                float dt=t-impact-span*.22f;
                float movement=dt>0?.094f*S(6.24f*dt)*Mathf.Exp(-.86f*dt):0;
                return p+P(C(a)*span*1.21f,.01f+span*(.084f+.057f*C(3*a))+movement+.012f*S(3.17f*t+2*a+span),S(a)*span*.92f);
            }
            for(int i=0;i<17;i++)for(int j=1;j<=7;j++) {
                V v=Knot(j,i);
                Color tint=Col(0xa1bab2,.41f);
                echo.Streak(Knot(j-1,i),v,Y*.006f,tint);
                if(j>1&&(i+3*j)%7!=0)echo.Streak(v,Knot(j,i+1),Y*.0039f,tint);
            }
        }
        if(t<5.87f){
            V root=p+Y*(.371f-.129f*E(t,impact,4.48f)+.027f*S(t*4)*U(t,4,0));
            root+=X*(-.113f*E(t,impact,impact+.17f));
            Color chitin=Col(0x5f3645),claw=Col(0x231d31);
            var twist=Q.Euler(0,13,0);
            partner.Ell(root+P(-.184f,.043f,.125f)*van,P(.452f,.308f,.382f)*van,chitin,twist,16,9,1,.64f);
            partner.Ell(root+P(.12f,.005f,-.205f)*van,P(.274f,.213f,.214f)*van,claw,twist,14,9,1,.63f);
            for(int s=-1;s<=1;s+=2){
                for(int i=0;i<4;i++){
                    float z=-.576f+.352f*i;
                    V a=root+P(s*.141f,-.022f,.4f*z)*van;
                    V j=root+P(s*(.59f+.086f*S(2*i)),.234f+.115f*C(2*i)+.044f*C(t*4+i),z)*van;
                    V end=p+P(s*(.83f+.14f*S(2*i)),.016f+.032f*Arc(t,impact,4.52f),z*1.377f)*van;
                    partner.Rod(a,j,.073f*van,.058f*van,chitin,9,0,.62f);
                    partner.Ball(j,.062f*van,claw,0,.63f);
                    partner.Rod(j,end,.048f*van,.004f*van,claw,10,0,.62f);
                }
                partner.Ball(root+P(.13f+s*.093f,.051f,-.39f)*van,.039f*van,Rust,0,.56f);
            }
            shadow.Mist(p+Y*.004f,X*.864f*van,Z*.625f*van,Col(0x1f1922,.84f*van));
        }
        if(t>2.46f&&t<9.55f){
            float u=U(t,2.46f,lodged);
            float k=1-E(t,9.24f,9.55f);
            V at=p+Y*(.866f+2.76f*(1-u*u)+.025f*Arc(t,lodged,4.22f));
            var g=new Blade(at,P(.052f*(1-u),-1,.028f*(1-u)),k);
            Sword(g,u<1);targetPoint=g.tip;
            if(u<1){
                air.Streak(at,at+Y*.84f,X*(.07f*u),Col(0xb8dbf2,.88f));
                air.Mist(at-.411f*Y,X*.148f,Y*.642f,Col(0x9acccf,.32f*u));
            }
        }
        Spray(p,U(t,lodged,4.53f),55,.982f,Col(0xdbcab1,.82f));
        Spray(p,U(t,4.72f,6.43f),89,1.1f,Col(0xaab9bd,.69f));
        Spray(P(.28f,.012f,.052f),U(t,8.04f,8.53f),29,.47f,Col(0xb9a58f,.69f));
        if(t>impact&&t<6.16f)echo.Mist(p+Y*.027f,X*1.13f,Z*1.042f,Col(0xd5cbaf,.48f*Arc(t,impact,6.16f)));
    }
    void Crossing(){
        if(!sky)return;
        V center=Fly(t);var q=FlightTilt(t);
        V At(float x,float y=0,float z=0)=>center+q*P(x,y,z);
        float[] xs={-2.265f,-2.248f,-2.135f,-1.97f,-1.764f,-1.39f,-1.169f,-.862f,-.661f,-.419f,-.226f,-.085f,.16f,.551f,.821f,1.217f,1.531f,1.835f,2.063f,2.178f,2.249f};
        float[] ys={.012f,.184f,.141f,.141f,.214f,.45f,.541f,.598f,.552f,.464f,.316f,.283f,.351f,.666f,.778f,.821f,.745f,.574f,.397f,.249f,.007f};
        for(int i=0;i<xs.Length;i++){
            var color=Color.Lerp(Tea,Col(0xb95826),.37f+.46f*R(i+31));
            items.Ring(At(xs[i]),q*Y*ys[i],q*Z*ys[i],36,color,1,.762f);
            if(i>0)items.Stitch(36);
        }
        foreach(var pair in new[]{(-1.951f,.155f),(-.081f,.31f)}) {
            for(int j=0;j<4;j++)items.Rod(At(pair.Item1-.049f+.024f*j),At(pair.Item1-.025f+.024f*j),pair.Item2,pair.Item2,Col(j%2==0?0x623a26:0x9f6d42),22,1,.61f);
        }
        items.Thread(At(-1.97f,-.145f),At(-1.846f,-.381f),At(-1.496f,-.467f+.081f*S(t*4)),.018f,.007f,Cord);
        for(int s=0;s<=1;s++){
            V root=At(.837f+s*.463f,.853f+s*.036f,.172f-s*.313f);
            Color cloth=Col(s==0?0xb0a28c:0x624764);
            V chest=root+q*P(-.12f+.017f*S(t*2.42f+s),.433f,.016f);
            V head=chest+q*P(-.027f,.186f);
            partner.Ell(root,P(.184f,.136f,.168f),cloth,q,14,8,1,.75f);
            partner.Rod(root,chest,.168f,.171f,cloth,16,1,.722f);
            partner.Ball(chest,.15f,cloth,1,.72f);
            partner.Ell(head,P(.097f,.142f,.104f),Skin,q,14,9,0,.82f);
            partner.Ell(head+q*P(.032f,.061f),P(.092f,.117f,.111f),Hair,q,14,9,0,.65f);
            partner.Ball(head+q*P(.072f,.154f),.068f,Hair,0,.68f);
            for(int j=-1;j<=1;j+=2){
                V knee=root+q*P(-.29f,.22f,j*.149f);
                V shin=root+q*P(-.448f,-.154f,j*.176f);
                V elbow=chest+q*P(-.061f,-.173f,j*.193f);
                partner.Rod(root,knee,.114f,.095f,cloth,10,1,.753f);
                partner.Ball(knee,.099f,cloth,1,.72f);
                partner.Rod(knee,shin,.096f,.063f,cloth,10,1,.72f);
                partner.Ell(shin,P(.124f,.056f,.06f),Ink,q,11,6,1,.61f);
                partner.Rod(chest+q*Z*(j*.118f),elbow,.08f,.068f,cloth,10,1,.74f);
                partner.Ball(elbow,.072f,cloth,1,.69f);
                partner.Rod(elbow,knee,.072f,.056f,cloth,11,1,.68f);
                partner.Ball(knee+Y*.097f,.044f,Skin,0,.79f);
            }
        }
        if(opt.white)return;
        for(int j=0;j<170;j++){
            float x=Frac(R(j+781)+t*(.021f+.024f*R(j+17)))*24-12;
            float y=1.58f*R(j*33+3)-.511f;
            float z=1.259f+R(j+19)*10;
            air.Mist(P(x,y,z),X*(.946f+R(j)*2),Y*(.368f+R(j)*.66f),Col(0xfaffff,.74f));
        }
        for(int j=0;j<9;j++){
            float x=Frac(j*.127f+t*.31f)*8-4f;
            V p=At(x,-.745f-.104f*C(t+.88f*j),-.7f+.16f*j);
            echo.Streak(p,p+X*1.542f,Y*.018f,Col(0xffffff,.48f));
        }
        for(int j=0;j<4;j++){
            var p=P(4.03f-1.02f*j-.462f*t,2.073f+.329f*j +.139f*C(t*1.2f),4.121f+j*.59f);
            for(int s=-1;s<2;s+=2){
                air.Streak(p,p+P(.27f*s,.125f*C(3.16f*t+j),.063f*s),Y*.046f,Col(0xfcf9e3,.91f));
            }
        }
    }
}
}
