using UnityEngine;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
using static C6.Math3;
using static C6.Performance;

namespace C6 {
public static class Acting {
    public static void Play(ref Body b,ActionId id,float t) {
        float u=t*2.5f;
        b.mouth=.48f*(.5f+.5f*S(11*t))*(.5f+.5f*C(4*t));
        switch(id) {
        case ActionId.Ask:
        case ActionId.Drain: {
            bool drink=id==ActionId.Drain;
            float rising=drink?E(t,3.99f,5.82f):0;
            float weight=drink?Arc(t,3.6f,4.88f):.14f*Arc(t,.6f,4.05f);
            b.hips=P(.035f+.033f*S(1.53f*t)-.16f*weight,L(.163f,.929f,rising)+.09f*weight,.162f-.304f*weight-.13f*rising);
            b.rf=P(-.197f,.079f,-.211f);
            b.lf=Step(P(.136f,.079f,-.681f),P(.21f,.079f,-.012f),t,drink?3.38f:50,drink?4.51f:51,.051f);
            b.rot=P(-10+8*rising+42*weight+.8f*S(u),12+4*S(1.9f*t),-4+2*S(1.53f*t));
            b.face=P(-7+10*rising,18+4*S(t*3),-5);
            b.rh=P(-.299f,.35f,-.302f);b.lh=P(.283f,.079f,-.245f);
            if(!drink) {
                b.rh=Path(t,(0,b.rh),(.79f,P(-.254f,.444f,-.34f)),(1.45f,P(-.232f,.421f,-.28f)),(2.21f,P(-.36f,.619f,-.48f)),(3.21f,P(-.289f,.55f,-.45f)),(4,Guard),(5.7f,P(-.278f,.35f,-.304f)));
                b.lh=Path(t,(0,b.lh),(1.72f,Hold),(2.61f,P(.075f,.331f,-.375f)),(4.63f,Hold),(5.78f,b.lh));
                b.face.x-=14*Arc(t,1.42f,3.29f);b.face.y+=12*Arc(t,2.77f,5.71f);
                b.hand=.072f;
            } else {
                b.rh=Path(t,(0,b.rh),(.53f,P(-.371f,.455f,-.353f)),(1.03f,P(-.364f,.54f,-.474f)),(1.82f,P(-.163f,.536f,-.339f)),(2.4f,P(-.112f,.668f,-.195f)),(3.15f,P(-.109f,.69f,-.181f)),(3.68f,P(-.242f,.359f,-.351f)),(4.55f,P(-.305f,.211f,-.341f)),(5.75f,P(-.2f,.18f,-.261f)),(6.46f,P(-.32f,.31f,-.45f)));
                b.lh=Path(t,(0,b.lh),(1.58f,P(.092f,.38f,-.347f)),(2.41f,P(.076f,.61f,-.257f)),(3.04f,P(.05f,.676f,-.244f)),(3.86f,P(.34f,-.023f,.08f)),(4.39f,P(.347f,-.118f,-.048f)),(5.38f,P(.35f,.11f,-.25f)),(6.23f,DropL));
                b.face.x-=17*Arc(t,1.86f,3.54f);b.face.y*=1-Arc(t,.49f,4.8f);
                b.hand=E(t,.8f,1.16f)*(1-E(t,6.15f,6.51f));b.blink*=1-.93f*Arc(t,1.78f,3.48f);
            }
            break;
        }
        case ActionId.Promise: {
            b.rot=Path(t,(0,P(1,21)),(.47f,P(-9,21,-6)),(1.08f,P(9,16,2)),(2.11f,P(3,30,1)),(3.26f,P(0,39)),(4.08f,P(2,54)),(5.29f,P(1,72)),(6.18f,P(3,68)));
            b.face=P(3*S(2*t),10-25*Arc(t,3.85f,5.04f),3*C(2*t));
            b.rh=Path(t,(0,P(-.32f,.31f,-.45f)),(.81f,P(-.05f,.499f,-.199f)),(1.67f,Guard),(2.18f,P(-.264f,.409f,-.431f)),(3.09f,Guard),(3.87f,P(-.277f,.565f,-.34f)),(4.63f,DropR),(6.18f,DropR));
            b.hand=Arc(t,1.5f,3);b.lh=V.Lerp(DropL,Hold,Arc(t,.56f,4.74f));
            Walk(ref b,P(.16f),P(-1.01f,0,-.373f),t,4.12f,6.09f,4,.193f);
            // Clear the sill with the full boot. The root transfers after the leading toe.
            b.rf=Step(P(.009f,.079f,-.046f),P(-.648f,.079f,-.179f),t,4.19f,4.93f,.206f);
            b.lf=Step(P(.32f,.079f,.069f),P(-.765f,.079f,-.462f),t,5.10f,5.68f,.218f);
            b.rf=Step(b.rf,P(-1.087f,.079f,-.362f),t,5.80f,6.13f,.079f);
            b.hips=Path(t,(0,P(.16f,.938f,0)),(3.86f,P(.16f,.938f,0)),(4.19f,P(.236f,.913f,.027f)),(4.49f,P(.149f,.856f,.019f)),(4.93f,P(-.119f,.769f,-.093f)),(5.12f,P(-.322f,.742f,-.147f)),(5.39f,P(-.562f,.839f,-.226f)),(5.71f,P(-.735f,.888f,-.349f)),(6.14f,P(-.904f,.925f,-.391f)));break;
        }
        case ActionId.Refuse: {
            b.face=P(25-22*E(t,3.46f,4.23f),17*S(5*t)*Arc(t,.19f,2.44f),-4);
            b.rot=P(7*Arc(t,.46f,2.21f),28+117*E(t,3.41f,4.91f),-3);
            b.rh=Path(t,(0,DropR),(1.2f,P(-.096f,.369f,-.257f)),(1.74f,P(-.316f,.431f,-.361f)),(2.42f,Guard),(3.32f,P(-.487f,.218f,-.433f)),(4.14f,P(-.53f,.103f,.11f)),(4.77f,DropR));
            b.lh=V.Lerp(DropL,Hold,Arc(t,1.46f,5.36f));
            b.wind=.19f+.67f*Arc(t,2.8f,4.46f);
            // Turn over the loaded foot, then plant along the new heading.
            b.rf=Step(P(.067f,.079f,.075f),P(-.084f,.079f,.192f),t,3.52f,3.94f);
            b.lf=Step(P(.325f,.079f,-.074f),P(-.414f,.079f,-.093f),t,4.02f,4.51f,.106f);
            b.rf=Step(b.rf,P(-.27f,.079f,.55f),t,4.61f,5.02f);
            b.lf=Step(b.lf,P(-.777f,.079f,.65f),t,5.11f,5.55f,.101f);
            b.rf=Step(b.rf,P(-.519f,.079f,.85f),t,5.64f,5.99f);
            b.hips=Path(t,(0,P(.196f,.938f)),(3.22f,P(.196f,.938f)),(3.52f,P(.252f,.906f,-.04f)),
                (3.96f,P(.061f,.852f,.103f)),(4.25f,P(-.087f,.881f,.136f)),(4.55f,P(-.224f,.855f,.054f)),
                (4.77f,P(-.329f,.846f,.085f)),(5.07f,P(-.331f,.808f,.247f)),(5.32f,P(-.387f,.834f,.446f)),
                (5.58f,P(-.535f,.846f,.619f)),(5.79f,P(-.642f,.889f,.685f)),(6.04f,P(-.647f,.931f,.754f)));break;
        }
        case ActionId.River: {
            b.wind=.08f;
            if(t<2.84f) {
                b.hips=P(.075f*S(t),.293f+.028f*C(2*t));
                b.rot=P(-84,87,5*S(t));
                b.rf=b.hips+P(-.795f,-.093f,.174f);
                b.lf=b.hips+P(-.821f,-.112f,-.153f);
                b.rh=P(-.302f,.08f,.069f);b.lh=P(.412f,.136f,.041f);
                b.blink=0;b.mouth=.14f;
            }else{
                float stretch=Arc(t,2.97f,5.38f);
                b.hips.y-=.093f*(1-E(t,2.94f,3.99f));
                b.rot=P(17-24*stretch-11*E(t,5.16f,6.1f),16-31*E(t,4.88f,6.1f),5*S(3*t));
                b.rh=V.Lerp(DropR,P(-.501f,.873f,-.111f),stretch);
                b.lh=V.Lerp(DropL,P(.52f,.913f,-.151f),stretch);
                b.face=P(-16*stretch+21*Arc(t,5.22f,6.11f),-26*S(2.48f*t)*E(t,4.39f,5.56f),4);
                b.blink*=E(t,4.2f,4.81f);b.mouth=.91f*stretch;
            }break;
        }
        case ActionId.Scent: {
            b.rot=Path(t,(0,P(0,-32,4)),(1.48f,P(4,2,0)),(2.73f,P(12,43,4)),(3.58f,P(4,32,0)),(4.51f,P(1,1,-3)),(6.59f,P(4,12)));
            b.face=P(-14*Arc(t,1.28f,3.1f),23*Arc(t,.82f,2.49f),4*S(t*1.88f));b.blink*=1-.78f*Arc(t,1.65f,2.58f);
            b.rh=Path(t,(0,DropR),(1.47f,Guard),(2.51f,P(-.125f,.534f,-.389f)),(3.51f,Guard),(4.11f,P(-.315f,.45f,-.335f)),(5.66f,P(-.297f,.375f,-.447f)),(6.6f,DropR));
            b.lh=V.Lerp(DropL,Hold,Arc(t,3.94f,6.51f));b.hand=E(t,3.37f,3.91f)*(1-E(t,5.39f,6.09f));break;
        }
        case ActionId.Trance: {
            b.hips=P(.271f,.879f,.196f);b.rot=P(79,48,-5);b.face=P(2,-39,6);
            b.rf=P(.16f,.079f,.08f);b.lf=P(.582f,.079f,.34f);
            b.rh=P(-.262f,.051f,-.756f);b.lh=P(.301f,.045f,-.755f);
            b.blink=0;b.grip=b.hand=.82f;b.mouth=.29f+.15f*S(3*t);break;
        }
        case ActionId.Bead: {
            float bend=Arc(t,.14f,3.91f);
            b.rot=P(44*bend,35+16*bend,11*bend);b.hips+=P(-.084f,-.309f,-.083f)*bend;
            b.face=P(19*bend+21*(E(t,2.18f,3.77f)-E(t,4.36f,5.25f)),9-10*E(t,2.08f,2.54f),3);
            b.rh=Path(t,(0,DropR),(1.01f,P(-.29f,-.12f,-.389f)),(1.9f,P(-.31f,-.217f,-.612f)),(2.62f,Guard),(3.31f,P(-.176f,.532f,-.296f)),(4.68f,P(-.143f,.478f,-.228f)),(5.78f,P(-.07f,.191f,-.143f)));
            b.lh=V.Lerp(DropL,P(.414f,.27f,.098f),bend);b.hand=.65f*E(t,1.78f,2.07f);break;
        }
        case ActionId.Vow: {
            b.face=Path(t,(0,P(-23,21)),(1.46f,P(-29,2,-3)),(2.75f,P(-3,11,1)),(4.21f,P(26,9,5)),(5.84f,P(16,-15)),(7.09f,P(1,-21,0)));
            b.hips.y-=.047f*Arc(t,2.31f,6.86f);b.rot=P(2+8*Arc(t,2.16f,6.49f),12-18*E(t,4.68f,7.09f),1);
            b.rh=V.Lerp(DropR,Guard,Arc(t,.7f,4.68f));b.lh=V.Lerp(DropL,P(.225f,.049f,-.18f),Arc(t,2.1f,6.46f));
            b.blink*=1-.92f*Arc(t,3.3f,4.82f);break;
        }
        case ActionId.Hush: {
            b.rot=P(3+12*Arc(t,1.48f,3.57f),32+24*Arc(t,1.21f,3.52f)-56*E(t,3.57f,4.84f),-5);
            b.rh=Path(t,(0,DropR),(.88f,Guard),(1.58f,P(-.07f,.606f,-.23f)),(2.53f,P(-.04f,.563f,-.303f)),(3.49f,P(-.228f,.28f,-.411f)),(4.15f,DropR));
            b.face=P(-4,47*Arc(t,.23f,1.36f)-34*Arc(t,2.83f,4.53f),3);
            b.hand=Arc(t,.74f,3.07f);break;
        }
        case ActionId.Praise: {
            b.rot=P(-8*Arc(t,1.32f,2.78f),-31+48*Arc(t,.8f,3.58f),3*S(3*t));
            b.face=P(-8*Arc(t,1.3f,2.7f)+6*S(t*5)*Arc(t,2.75f,3.66f),28*Arc(t,.49f,1.81f)-22*Arc(t,1.83f,3.52f),-4);
            b.rh=Path(t,(0,DropR),(.97f,Guard),(2.19f,P(-.594f,.318f,-.247f)),(2.74f,P(-.481f,.305f,-.173f)),(3.69f,Guard),(4.76f,DropR));
            b.mouth+=.54f*Arc(t,1.4f,2.91f);b.blink*=1-.64f*Arc(t,1.64f,2.82f);break;
        }
        case ActionId.Mediate: {
            Walk(ref b,P(.115f,0,.92f),P(-.098f,0,-.957f),t,.24f,2.09f);
            float stop=E(t,1.31f,2.24f)-E(t,4.71f,6.34f);
            b.hips.y-=.101f*Arc(t,1.73f,4.19f);
            b.rh=V.Lerp(b.rh,P(-.676f,.423f,-.217f),stop);
            b.lh=V.Lerp(b.lh,P(.637f,.377f,-.21f),stop);
            b.rot=P(4,22*S(2.11f*t)*stop,3*stop);
            b.face=P(1+18*Arc(t,5.24f,6.97f),36*S(2.11f*t+.57f)*stop,-2);
            b.hand=b.grip=.02f;b.wind=.22f+.44f*Arc(t,1,2.95f);break;
        }
        case ActionId.Bestow: {
            b.rot=P(2+9*Arc(t,3.18f,6.33f),38+13*E(t,2,4.12f),1);
            b.face=P(17*Arc(t,.38f,3.3f)-9*Arc(t,3.64f,5.35f)+8*Arc(t,6.79f,8.03f),-6,3);
            b.rh=Path(t,(0,P(-.113f,.154f,-.181f)),(1.47f,P(-.185f,.421f,-.319f)),(2.84f,P(-.116f,.203f,-.33f)),(4.61f,P(-.082f,.235f,-.502f)),(5.65f,P(-.101f,.235f,-.47f)),(6.88f,Guard),(8.67f,DropR));
            b.lh=Path(t,(0,Hold),(1.74f,P(.097f,.114f,-.314f)),(2.79f,P(.134f,.105f,-.329f)),(4.59f,P(.094f,.171f,-.514f)),(5.74f,P(.121f,.156f,-.466f)),(7.1f,Hold),(8.68f,DropL));
            b.hand=b.grip=.35f;b.wind=.54f;break;
        }
        case ActionId.Part: {
            b.rot=P(6,42+139*E(t,.91f,2.85f),2);b.face=P(6+14*Arc(t,.42f,1.67f),-41*Arc(t,2.72f,4.61f),1);
            Walk(ref b,P(.14f,0,-.39f),P(-.064f,0,.711f),t,1.42f,3.08f);
            b.rf=Step(P(.03f,.079f,-.29f),P(.06f,.079f,-.075f),t,1.27f,1.69f);
            b.lf=Step(P(.25f,.079f,-.49f),P(-.222f,.079f,-.225f),t,1.78f,2.21f,.096f);
            b.rf=Step(b.rf,P(.211f,.079f,.32f),t,2.30f,2.65f,.086f);
            b.lf=Step(b.lf,P(-.06f,.079f,.321f),t,2.74f,3.12f);
            b.hips=Path(t,(0,P(.14f,.938f,-.39f)),(.96f,P(.14f,.938f,-.39f)),(1.29f,P(.204f,.907f,-.42f)),
                (1.72f,P(.124f,.889f,-.226f)),(1.98f,P(.023f,.892f,-.145f)),(2.26f,P(-.078f,.895f,-.141f)),
                (2.42f,P(-.105f,.874f,-.099f)),(2.69f,P(.034f,.843f,.114f)),(2.94f,P(.128f,.88f,.233f)),
                (3.18f,P(.076f,.931f,.321f)));
            // Optional separate interaction. Use the preceding back view as its edit point.
            b.rot.y-=149*E(t,5.57f,7.27f);
            b.face.y-=23*Arc(t,5.42f,6.71f);
            b.rf=Step(b.rf,P(.142f,.079f,.498f),t,5.58f,5.94f);
            b.lf=Step(b.lf,P(.068f,.079f,.132f),t,6.04f,6.39f);
            b.rf=Step(b.rf,P(-.079f,.079f,.389f),t,6.48f,6.84f);
            b.lf=Step(b.lf,P(.183f,.079f,.193f),t,6.93f,7.26f);
            b.hips+=Path(t,(5.41f,P()),(5.67f,P(-.065f,-.02f)),(5.99f,P(-.016f,-.045f,.049f)),
                (6.23f,P(.04f,-.032f,.061f)),(6.47f,P(.02f,-.045f,-.02f)),
                (6.66f,P(0,-.032f,-.073f)),(6.89f,P(-.067f,-.032f,-.04f)),
                (7.13f,P(-.092f,-.03f,.006f)),(7.42f,P(-.024f,0,-.03f)));
            b.face.x+=9*Arc(t,7.26f,8.35f);
            b.rh=V.Lerp(b.rh,Guard,1-E(t,.27f,1.28f));b.wind=.6f;break;
        }
        }
    }
}
}
