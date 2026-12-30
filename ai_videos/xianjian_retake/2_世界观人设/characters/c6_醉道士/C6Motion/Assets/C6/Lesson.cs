using UnityEngine;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
using static C6.Math3;
using static C6.Performance;

namespace C6 {
public sealed partial class Stage {
    // The two masks measured at G058 f654 and f724 have different cardinalities.
    // These are layout samples only, not pixel art: x and apparent depth normalized below.
    static readonly int[] marks={64,120,69,132,84,112,97,141,105,133,110,102,119,150,123,108,136,145,161,151,
                           180,95,188,132,196,151,201,100,207,141,215,110,219,131,225,142,234,114,243,118};
    static V GroundPoint(int j) {
        var p=P((marks[j*2]-158)*.028f,0,(121-marks[j*2+1])*.043f);
        return p.normalized*Mathf.Max(p.magnitude,1.07f);
    }
    static V RingPoint(int j,float radius) {
        // Alternating near and far slots. The rear rank rides slightly higher.
        int slot=j<8?j*2:(15-j)*2+1;
        float sx=(slot-7.5f)/7.62f;
        float depth=Mathf.Sqrt(1-sx*sx)*(j<8?1:-1);
        return P(1.46f*sx*(1+.108f*depth)*radius,2.476f+.224f*depth*radius,.98f*depth*radius);
    }
    static Blade First(float v){
        V grip=Path(v,(6.22f,P(0,1.87f,.032f)),(6.36f,P(0,2.361f,.061f)),(6.52f,P(-.667f,2.732f,.13f)),(6.709f,P(-1.187f,1.37f,.027f)),(6.948f,P(-1.185f,1.141f,.007f)),(7.46f,P(-1.185f,1.566f,0)),(7.84f,P(-1.154f,1.58f,0)));
        if(v>7.84f){
            float angle=(v-7.84f)/.936f*TAU;
            grip=P(-1.154f*C(angle),1.58f-.239f*S(angle)+.016f*S(4*angle),-.816f*S(angle));
            if(v>9.872f){
                V finish=Evaluate(ActionId.Lesson,10.55f).palmR;
                V arc=Path(v,(9.872f,P(-.55f,1.386f,-.735f)),(10.079f,P(.226f,1.34f,-.768f)),(10.304f,P(-.386f,1.304f,-.66f)),(10.476f,P(-.509f,1.496f,-.348f)),(10.55f,finish));
                grip=V.Lerp(grip,arc,E(v,9.872f,10.027f));
            }
        }
        var d=Path(v,(6.406f,Y),(6.55f,P(-1,.093f)),(6.706f,-Y),(9.999f,-Y),(10.267f,P(-.9f,-.08f,-.176f)),(10.48f,Y));
        return new Blade(grip,d,E(v,6.22f,6.378f),10+17*S(3*v));
    }
    void Bloom(){
        // A transient, upward clearing envelope at the join to the in-hand cut.
        float spread=E(t,8.98f,10.22f),leave=E(t,10.34f,10.66f);
        if(spread==0||leave==1)return;
        float hot=E(t,10.00f,10.253f)*(1-leave);
        for(int j=0;j<11;j++){
            float a=j*TAU/11+t*1.4f;
            V pt=P();
            for(int k=0;k<=19;k++){
                float u=k/19f;
                float x=R(j+18)*.171f+.851f;
                V p=P(0,.069f+3.33f*u*spread+3.782f*leave)+Props.V3(a+.25f*S(t*10+7*u+j))*x*(.578f+.325f*S(5.62f*u)+.091f*C(17*u+t*8));
                if(k!=0) {
                    var tint=Color.Lerp(Col(0x5755dc,.36f*spread),Col(0xa7eeff,.78f),hot);
                    tint.a*=(1-u*u)*opt.airStrength;
                    var wall=X*(.009f+.084f*hot);
                    air.Quad(pt-wall,p-wall,p+wall,pt+wall,tint);
                }
                pt=p;
            }
        }
        var o=b.hips+P(0,leave*3.5f,-.54f);
        air.Mist(o,X*1.27f,Y*1.962f,Col(0x70caff,hot*.97f));
        air.Mist(o,X*.94f,Y*1.48f,Col(0xc2f5ff,hot*.88f));
        echo.Mist(P(0,.012f),X*1.58f,Z*1.08f,Col(0x568de0,.54f*hot));
    }
    void Fracture(){
        if(t<10.902f||t>19.57f)return;
        for(int j=0;j<2;j++){
            float start=j==0?10.906f:11.461f;
            float u=E(t,start,start+.318f);
            if(u<=0)continue;
            float scale=1-E(t,18.88f,19.57f);
            V a=j==0?P(-.33f,.007f,-.339f):P(-.929f,.008f,-.85f);
            var dir=j==0?P(-.851f,0,-.49f):P(.926f,0,-.37f);
            for(int k=0;k<26;k++) {
                float at=k/26f;
                V d=a+dir*.079f+P((R(k+230*j)-.5f)*.071f,0,(R(k*14+217*j)-.5f)*.07f);
                if(at<=u) {
                    feedback.Rod(a,d,.019f*scale,.014f*scale,Col(0x060d18),7,0,.48f);
                    if(k%5==1)feedback.Rod(d,d+P(-.015f,0,-.15f),.014f*scale,.001f,Col(0x0a1321),5,0,.68f);
                    float pulse=Arc(t,start+at*.224f,start+at*.224f+.253f);
                    if(pulse>0){
                        float h=(.351f+R(k+97)*.25f)*pulse;
                        echo.Streak(a,a+Y*h,X*.034f,Col(0x78ede1,.82f));
                        echo.Streak(d,d+Y*h*1.14f,X*.023f,Col(0xb0f8e8,.75f));
                        echo.Mist(a+.029f*Y,X*.171f,Z*.229f,Col(0x76dffd,pulse*.57f));
                    }
                }
                a=d;
            }
        }
    }
    void Lesson(){
        if(t<=4.89f)Props.Held(items,b,E(t,3.13f,3.5f)-E(t,3.92f,4.39f));
        else{
            V a=Evaluate(ActionId.Lesson,4.89f).palmL+Y*.021f;
            float u=U(t,4.89f,5.234f),rebound=Arc(t,5.234f,5.478f);
            V p=V.Lerp(a,P(1.29f,.065f,-.267f),u)+Y*(.192f*4*u*(1-u)+.037f*rebound)+X*.069f*E(t,5.23f,5.49f);
            Props.Flask(items,p,Q.Euler(5,-25,-12-443*u-16*rebound),1.33f);
            items.Thread(p,p+P(.18f,-.091f,.081f),p+P(.236f,-.053f,-.098f),.005f,.003f,Cord);
            if(u==1)shadow.Mist(P(p.x,.004f,p.z),X*.239f,Z*.166f,Col(0x201b22,.71f));
        }
        Spray(P(),U(t,2.21f,2.78f),31,.61f,Col(0xd3cebb,.59f));
        if(t>=6.21f&&t<10.55f){
            var g=First(t);Sword(g,true,true,t<6.59f);targetPoint=g.tip;
            if(t<7.31f){
                source.Ball(g.grip,.027f,Col(0xdbfbff),3);
                air.Mist(g.grip,X*.47f,Y*.43f,Col(0x8bdcff,.59f));
            }
            if(t>7.64f)for(int j=0;j<22;j++){
                var n=First(t-j*.015f);var p=First(t-(j+1)*.015f);
                V low=V.Lerp(n.grip,n.tip,.3f),prev=V.Lerp(p.grip,p.tip,.3f);
                float k=(1-j/22f);
                air.Quad(low,n.tip,p.tip,prev,Col(0x6681f7,.38f*k*k));
                air.Quad(n.tip,n.tip+.036f*Y,p.tip+.036f*Y,p.tip,Col(0xcbf3ff,.93f*k));
            }
        }
        Bloom();
        if(t>=10.55f&&t<12.614f){
            V d=Path(t,(10.55f,Y),(10.702f,Y),(10.878f,P(-.453f,-.727f,-.612f)),(11.004f,P(-.979f,.032f,-.182f)),(11.13f,P(-.795f,.578f,-.193f)),(11.29f,Y),(11.403f,P(-.807f,.56f,-.37f)),(11.52f,P(.154f,-.746f,-.622f)),(11.666f,P(.632f,.713f,-.349f)),(11.815f,Y));
            float rise=E(t,11.816f,12.104f);
            V p=V.Lerp(b.palmR,P(0,2.476f,0),rise);
            Sword(new Blade(p,d),t>11.816f,t>11.906f);targetPoint=blades[0].tip;
        }
        Fracture();
        if(t>=12.614f&&t<15.53f){
            float appear=E(t,12.604f,12.86f),fly=E(t,14.481f,15.199f);
            float extent=(.07f+.93f*appear)*(1-.992f*fly);
            int n=16;
            for(int j=0;j<n;j++){
                int index=j*(16/n);
                V p=RingPoint(index,extent*opt.arcRadius)+Y*(.72f*fly+.011f*S(j+3*t));
                var g=new Blade(p,Y,(1-.79f*fly)*(1-E(t,15.19f,15.53f)),13*S(j+4*t));
                Sword(g,true,true);if(j==0)targetPoint=p;
                if(!opt.white){
                    air.Mist(p+Y*.368f,X*.089f,Y*.598f,Col(0x77caff,.26f*opt.airStrength));
                    air.Streak(p+Y*.24f,p-Y*(.22f+.36f*fly),X*.027f,Col(0xa7ddff,.52f));
                }
            }
            for(int j=0;j<6;j++){
                float a=t*1.91f+1.051f*j;
                air.Stroke(P(0,2.563f+j*.014f),X*(1.44f*extent),Z*(1.032f*extent),a,a+1.11f,.013f,Col(0x83b4f7,.63f*appear));
            }
            for(int j=0;j<74;j++){
                float v=Frac(t*.48f+R(j+opt.seed)),rad=.473f+.85f*R(3*j+23);
                V p=Props.V3(j*2.4f+v*1.1f)*rad+Y*(.178f+2.489f*v);
                air.Streak(p,p-Y*.095f,X*.007f,Col(0xc4eeee,.79f*(1-v)*appear*(1-fly)));
            }
            echo.Mist(P(0,.031f),X*2.09f,Z*1.35f,Col(0x4075ca,.32f*appear*(1-fly)));
            float eddy=E(t,13.78f,14.04f)*(1-E(t,14.922f,15.263f));
            for(int k=0;k<4&&eddy>0;k++){
                float a=k*TAU/4-t*4.15f;
                air.Stroke(P(0,.15f+.16f*k),X*(1.631f-k*.071f),Z*1.03f,a,a+3.597f,.038f*eddy,Col(0x635bcf,.437f*eddy),42,.627f);
            }
        }
        if(t>=15.83f&&t<19.53f){
            float gather=E(t,18.682f,19.391f);
            for(int j=19;j>=0;j--){
                float begin=15.87f+(19-j)*.068f,fall=U(t,begin,begin+.374f);
                if(t<begin)continue;
                V p=GroundPoint(j);
                float h=2.56f*(1-fall*fall)+.597f+.044f*Arc(t,begin+.374f,begin+.486f);
                V origin=V.Lerp(p+h*Y,P(0,.872f),gather);
                float k=L(1,.69f,E(fall,.67f,1))*(1-.3f*gather);
                if(gather>.99f&&j>0)continue;
                if(gather>0&&gather<1){
                    air.Streak(origin,p+Y*.035f,X*.076f,Col(0x5761d6,.865f));
                    air.Streak(origin,origin+Y*(2.338f*gather),X*.04f,Col(0x7674fc,.796f));
                }
                Sword(new Blade(origin,-Y,k,12*S(j+1)),true,true);
                if(fall<1){
                    air.Streak(origin-.143f*Y,origin+Y*1.33f,X*.087f,Col(0xbdf4ff,.96f));
                    air.Mist(origin,X*.154f,Y*.83f,Col(0x6acffb,.69f));
                }
                if(j==19)targetPoint=origin-Y*.542f;
                var strike=U(t,begin+.372f,begin+.671f);
                Spray(p,strike,11,.35f,Col(0xc7eaff));
                if(strike>0&&strike<1)echo.Mist(p+Y*.023f,X*.39f,Z*.32f,Col(0xbbddff,.93f*(1-strike)));
            }
        }
        if(t>=19.53f&&t<22.56f){
            V p=Path(t,(19.53f,P(0,.872f)),(20.31f,P(0,.84f)),(21.32f,P(0,.592f)),(21.6f,P(-.61f,.76f,-.232f)),(22.07f,P(-1.13f,1.027f,-.128f)),(22.28f,P(-1.133f,1.91f,-.112f)),(22.56f,P(-1.135f,3.893f,-.105f)));
            V axis=Path(t,(19.53f,-Y),(21.28f,-Y),(21.6f,P(-.81f,-.56f)),(21.805f,P(-.952f,-.341f)),(22.05f,P(-.291f,.93f)),(22.15f,Y));
            float k=Beat(t,(19.53f,.492f),(20.18f,.839f),(21.25f,.606f),(22.12f,1f),(22.39f,1f),(22.56f,0));
            Sword(new Blade(p,axis,k,t*287),true,true);
            targetPoint=p;
            air.Mist(p,X*.21f,Y*.34f,Col(0x9cfdff,.38f*k));
        }
        // Leave the sky empty, then resolve into a single downward blade above the topknot.
        if(t>=22.965f&&t<23.67f) {
            float k=E(t,22.95f,23.109f)*(1-E(t,23.42f,23.67f));
            float h=Beat(t,(22.95f,3.784f),(23.105f,2.894f),(23.46f,2.066f),(23.67f,1.926f));
            V tip=P(-.019f,h,-.068f);
            Sword(new Blade(tip+.9f*k*Y,-Y,k,18f),true,true);
            targetPoint=tip;
            float flash=Arc(t,23.367f,23.667f);
            air.Mist(tip,X*(.08f+.134f*flash),Y*(.125f+.094f*flash),Col(0xa6ecff,.53f*k));
        }
        if(t>17.98f&&t<22.43f){
            for(int j=0;j<4;j++) {
                float v=j*TAU/4+t*4;
                air.Stroke(b.hips-Y*(.43f+j*.07f),X*.75f,Z*.75f,v,v+1.96f,.013f,Col(0x8dbee1,.64f),26,.09f);
            }
        }
        Spray(P(),U(t,22.43f,23.06f),37,.82f,Bone);
    }
}
}
