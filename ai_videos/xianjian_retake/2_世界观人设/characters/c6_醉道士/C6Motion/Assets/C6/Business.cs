using UnityEngine;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
using static C6.Math3;
using static C6.Performance;
namespace C6 {
public sealed partial class Stage {
    void Actions(){
        if(id==ActionId.Ask||id==ActionId.Drain||id==ActionId.Promise){
            items.Box(P(.526f,1.062f,.37f),P(.148f,2.123f,.144f),Tea,Q.identity,1,.64f);
            items.Box(P(-.349f,.048f,-.023f),P(.094f,.096f,1.29f),Tea,Q.identity,1,.64f);
        }
        switch(id){
        case ActionId.Wine:{
            V l=b.palmL+.15538f*Y-b.yaw*P(.02f,0,.038f),r=b.palmR-.03996f*Y;
            V to=P(-.793f,1.13f,-.214f);
            float u=E(t,5.54f,6.49f);
            V top=V.Lerp(r,to,u);
            targetPoint=top;
            Props.Crock(items,top,.88f);
            V bottle=V.Lerp(l,to+P(.081f,.014f,-.312f),E(t,7.1f,7.96f));
            Props.Crock(items,bottle,.82f);
            V reach=V.Lerp(P(-.846f,.84f,-.214f),top-P(.014f,.16492f),E(t,1.41f,3.44f));
            V other=V.Lerp(P(-.875f,.88f,-.595f),bottle-b.yaw*P(.017f,.15538f,.056f),E(t,5.86f,7.0f));
            Props.Transfer(partner,reach,other,P(-1.032f,0,-.366f),0,.11f+.89f*Arc(t,4.52f,8.6f),b.yaw*Z);
            break;
        }
        case ActionId.Doubles:{
            for(int j=0;j<4;j++){
                V foot=j==0||j==3?b.rf:b.lf;
                float hit=new[]{1.69f,3.01f,4.37f,5.41f}[j];
                Spray(P(foot.x,.009f,foot.z),U(t,hit,hit+.26f),11,.187f,Col(0xfdffff,.74f));
            }
            targetPoint=b.rf;break;
        }
        case ActionId.Breath:{
            float v=U(t,3.12f,5.63f);
            for(int j=0;j<13&&v>0&&v<1;j++){
                float u=Mathf.Clamp01(v*1.65f-.038f*j);
                var p=b.head+b.look*P(.012f,-.069f,-.1f)+P(.235f*u,.114f*u,-.29f*u);
                air.Mist(p,X*(.019f+.121f*u),Y*(.012f+.096f*u),Col(0xdee9ed,(1-u)*.23f*Arc(v,0,1)));
            }
            break;
        }
        case ActionId.Drain:{
            float hold=E(t,.63f,1.03f),give=E(t,6.2f,6.58f);
            V start=P(-.728f,.65f,-.388f),take=P(-.629f,1.218f,-.406f);
            V handle=V.Lerp(V.Lerp(start,b.palmR,hold),take,give);
            float sip=E(t,2.01f,2.42f)-E(t,3.06f,3.53f);
            Props.WhitePot(items,b,handle,sip);
            V arrive=handle+P(.048f,-.113f,0);
            V palm=V.Lerp(arrive,P(-.822f,.876f,-.302f),E(t,1.036f,1.49f)-E(t,5.79f,6.26f));
            float squat=1-E(t,1.28f,3.41f);
            Props.Transfer(partner,palm,P(-.844f,.889f-.32f*squat,-.668f),P(-1.031f,0,-.471f),squat,.44f+.56f*squat);
            targetPoint=handle;break;
        }
        case ActionId.Refuse:{
            V root=P(-.992f,.346f,-.471f);
            V shoulder=root+P(.196f,.379f,.045f);
            partner.Rod(root,shoulder,.142f,.197f,Col(0x396774),16,1,.67f);
            partner.Ball(shoulder,.148f,Col(0x396774),0,.7f);
            partner.Ell(shoulder+P(.15f,.181f,.051f),P(.107f,.142f,.101f),Skin,Q.Euler(0,-101,0),12,8,0,.74f);
            partner.Ball(shoulder+P(.108f,.251f,.068f),.102f,Hair,0,.66f);
            for(int s=-1;s<=1;s+=2){
                V knee=root+P(.229f,-.241f,s*.119f);
                partner.Rod(knee,root,.088f,.124f,Ink,11,0,.72f);
                partner.Rod(knee,knee-X*.406f,.085f,.059f,Ink,11,0,.72f);
                partner.Rod(shoulder+Z*s*.135f,shoulder+P(.236f,-.224f),.075f,.049f,Col(0x396774),11,1,.71f);
                partner.Ball(shoulder+P(.236f,-.224f),.048f,Skin,0,.8f);
            }break;
        }
        case ActionId.River:{
            if(t<2.84f){
                for(int j=0;j<5;j++) {
                    float a=t*.761f+j*1.26f;
                    echo.Stroke(P(0,.128f+.014f*C(t+j)),X*1.11f,Z*.471f,a,a+1.24f,.006f,Col(0xb5e5f7,.81f));
                }
            }
            break;
        }
        case ActionId.Scent:{
            for(int j=0;j<15;j++){
                var v=Frac(t*.35f+j*.074f);
                var p=P(-1.4f+v*1.091f,1.24f+.27f*v+.09f*C(j+.9f*t),-.222f+.19f*S(t+j));
                air.Streak(p,p-P(.042f,.016f,.008f),Y*.009f,Col(0xebc9b3,.74f*Arc(v,0,1)));
            }break;
        }
        case ActionId.Bead:{
            V p=V.Lerp(P(-.741f,.366f,-.318f),b.palmR+b.yaw*P(-.016f,.012f,-.041f),E(t,1.57f,1.972f));
            items.Ball(p,.039f,Col(0x8965c6),2,.58f,14);targetPoint=p;
            items.Rod(P(-.741f,.012f,-.318f),P(-.741f,.315f,-.318f),.155f,.094f,Ash,9,1,.65f);
            air.Mist(p,X*.12f,Y*.126f,Col(0xb9adf5,.21f));break;
        }
        case ActionId.Vow:{
            float u=E(t,0,3.96f);
            var p=P(-.745f-1.014f*u,1.773f+1.38f*u+.057f*S(6.19f*t),-.018f+1.7f*u);
            for(int j=-1;j<=1;j+=2)partner.Ell(p+X*(j*.037f),P(.039f,.007f,.045f),Col(0xceb0cc),Q.Euler(0,0,j*55*S(27*t)),8,5);
            break;
        }
        case ActionId.Mediate:{
            for(int s=-1;s<=1;s+=2){
                float step=.927f+.181f*E(t,2.158f,2.59f);
                var p=P(s*step,1.36f,-.08f);
                Color cloth=Col(s==1?0xa3a4a4:0x2e565c);
                partner.Rod(p-Y*1.259f,p,.244f,.167f,cloth,15,1,.67f);
                partner.Ball(p,.166f,cloth,0,.67f);
                partner.Ell(p+Y*.206f,P(.095f,.148f,.107f),Skin,Q.identity,12,7,0,.76f);
                partner.Ball(p+P(s*.026f,.29f),.096f,Hair,0,.6f);
                for(int j=-1;j<=1;j+=2){
                    partner.Ell(p+P(-s*.061f,-1.29f,j*.103f),P(.131f,.067f,.067f),Ink,Q.identity,11,6,1,.61f);
                    partner.Rod(p+Z*(j*.157f),p+P(-s*.21f,-.417f,j*.193f),.099f,.093f,cloth,11,1,.68f);
                }
            }break;
        }
        case ActionId.Bestow:{
            V item=Bundle(b,t);
            items.Box(item,P(.193f,.039f,.166f),Bone,b.yaw,1,.82f);
            items.Box(item+Y*.014f,P(.057f,.026f,.17f),Tea,b.yaw,1,.69f);
            items.Ball(item+Y*.052f,.033f,Col(0x8965c6),2,.61f,14);
            float catchIt=E(t,2.84f,4.74f);
            V lower=item+b.yaw*P(0,-.0445f,-.071f);
            Props.Transfer(partner,V.Lerp(P(-.872f,.87f,-.266f),lower-b.yaw*X*.052f,catchIt),
                V.Lerp(P(-.908f,.87f,-.699f),lower+b.yaw*X*.052f,catchIt),P(-1.092f,0,-.468f),0,Arc(t,1.46f,7.1f),b.yaw*Z);
            targetPoint=item;break;
        }
        }
    }
}
}
