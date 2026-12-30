using UnityEngine;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
using static C6.Math3;
using static C6.Performance;
namespace C6 {
public static class Anteroom {
    // Newly staged lead-in and release. U0..743 in between are driven by the k6001 source.
    public static void Shape(ref Body b,float t) {
        if (t<0) {
            float leap=U(t,-1.055f,0), lift=leap*(2-leap), close=E(t,-1.55f,-1.06f)-E(t,-1.06f,-.81f);
            float weight=E(t,-3.8f,-2.4f)-E(t,-1.84f,-1.14f), settle=1-E(t,-1.2f,-.5f);
            b.rot=Path(t,(-4.68f,P(6,67,3)),(-3.67f,P(5,76,2)),(-2.6f,P(1,79,-3)),(-1.5f,P(7,62,0)),(-1.11f,P(17,53,-3)),(-.7f,P(5,28,-8)),(0,P(9,-174,0)));
            b.face=Path(t,(-4.68f,P(12,7)),(-3.62f,P(-5,5)),(-2.48f,P(7,9)),(-1.04f,P(-16,6)),(0,P(0,-9)));
            b.hand=.12f+.85f*(E(t,-4.33f,-3.57f)-E(t,-2.7f,-1.84f));
            b.rh=Path(t,(-4.68f,Guard),(-3.54f,P(-.15f,.572f,-.167f)),(-2.86f,P(-.148f,.491f,-.33f)),(-2.28f,P(-.149f,.388f,-.567f)),(-1.15f,P(-.33f,.061f,-.184f)),(-.6f,P(-.48f,.522f,-.02f)),(0,P(-.56f,.59f,.12f)));
            b.lh=Path(t,(-4.67f,P(.28f,.054f,-.15f)),(-2.93f,P(.319f,.021f,-.193f)),(-1.08f,P(.306f,-.01f,.114f)),(0,P(.43f,.413f,.026f)));
            b.hips=P(1.74f-1.23f*lift-.049f*weight,.943f+.018f*settle+2.019f*lift-.269f*close+.006f*settle*S(t*4),.14f*lift-.027f*weight);
            var turn=Q.Euler(0,b.rot.y,0);
            float tuck=E(t,-1.065f,-.65f);
            b.rf=V.Lerp(P(1.661f,.097f,.132f),b.hips+turn*P(-.139f,-.601f,-.271f),tuck);
            b.lf=V.Lerp(P(1.814f,.097f,-.127f),b.hips+turn*P(.156f,-.751f,.176f),tuck);
            b.wind=.20f+.09f*S(3*t)+.38f*Arc(t,-1.45f,-.03f)+.16f*lift;
            // The preceding shot is a separate take: cross the measured 17.7 cm sill before the demonstration.
            if(t< -4.666666f){
                float p=t+12.666666f;
                b.rot=Path(p,(0,P(3,96,-2)),(1.81f,P(-2,106,1)),(3.06f,P(8,91,-2)),(4.45f,P(5,68,-4)),(5.06f,P(8,59,-3)),(6.17f,P(4,47,1)),(8,P(6,67,3)));
                b.face=Path(p,(0,P(2,8)),(2.63f,P(6,10)),(4.24f,P(2,12)),(5.11f,P(19,2)),(6.21f,P(3,13)),(8,P(12,7)));
                b.rh=Path(p,(0,P(-.245f,.17f,-.231f)),(1.74f,Guard),(2.78f,P(-.285f,.385f,-.408f)),(3.51f,P(-.221f,.517f,-.337f)),(4.37f,Guard),(5.44f,P(-.427f,-.04f,-.147f)),(6.27f,P(-.37f,.12f,-.29f)),(8,Guard));
                b.lh=Path(p,(0,P(.21f,.28f,-.249f)),(2,P(.335f,.139f,-.221f)),(3.18f,P(.297f,.25f,-.204f)),(4.61f,P(.227f,.253f,-.254f)),(5.73f,P(.321f,.022f,-.106f)),(8,P(.28f,.054f,-.15f)));
                b.hand=.13f+.86f*(E(p,2.36f,2.79f)-E(p,3.57f,4.2f));
                b.hips=Path(p,(0,P(3.05f,1.127f,-.786f)),(2.21f,P(3.03f,1.138f,-.782f)),(4.21f,P(2.95f,1.084f,-.752f)),(4.98f,P(2.62f,1.078f,-.556f)),(5.45f,P(2.275f,1.047f,-.31f)),(5.82f,P(2.03f,.931f,-.175f)),(6.35f,P(1.783f,.939f,-.041f)),(6.68f,P(1.741f,.967f,0)),(8,P(1.74f,.962f,0)));
                b.rf=Step(Step(P(2.988f,.272f,-.633f),P(2.39f,.272f,-.228f),p,4.12f,4.94f,.12f),P(1.661f,.097f,.132f),p,5.68f,6.41f,.156f);
                b.lf=Step(P(3.117f,.271f,-.916f),P(1.814f,.097f,-.127f),p,4.91f,5.99f,.187f);
                b.lf.y+=.067f*Arc(p,5.17f,5.87f);
            }
        }
        if(t>24.7666f) {
            float u=t-24.7666f, look=E(u,0,.98f);
            b.rot.y+=23*look; b.face.y+=28*E(u,0,.72f); b.face.x+=6*E(u,.45f,1.2f);
            b.rot.x+=2.23f*look; b.hips.y-=.008f*S(u*3);
            b.rh+=P(-.03f,.14f,-.073f)*look; b.wind=.36f+.12f*S(3*u);
        }
    }
}
}
