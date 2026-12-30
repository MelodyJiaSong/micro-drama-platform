using UnityEngine;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
using static C6.Math3;
using static C6.Performance;

namespace C6 {
    // Apply only to this rehearsal. Existing repertory and the two supplied rigs stay untouched.
    public static class Peak {
        public static int Shot;
        public static float Seconds;
        public static float Heel;
        public static float Flight(float t) {
            // Metres from the landing. Free fall gives way to a controlled brake in the last turns.
            return Mathf.Max(0,Path(t,(0,P(27.40f)),(.78f,P(26.63f)),(1.85f,P(24.24f)),
                (2.73f,P(20.76f)),(3.45f,P(16.792f)),(4.20f,P(11.05f)),(4.843f,P(6.38f)),
                (5.39f,P(3.098f)),(5.84f,P(1.096f)),(6.031f,P(.235f)),(6.093f,P(0)),(6.21f,P(0))).x);
        }
        public static V Drift(float t) {
            return Path(t,(0,P(1.764f,0,-3.455f)),(1.21f,P(1.371f,0,-2.715f)),(2.85f,P(.994f,0,-1.561f)),
               (4.07f,P(.755f,0,-.556f)),(4.90f,P(.49f,0,.064f)),(5.71f,P(.084f,0,.041f)),(6.093f,P()));
        }
        public static void Kick(ref Body b,float t){
            // Friction at the right sole followed by the weight transferring to the trailing toe.
            float test=E(t,.35f,.85f)-E(t,1f,1.62f);
            float lower=E(t,1.90f,2.99f)-E(t,3.029f,3.32f);
            float lean=E(t,1.34f,2.37f);
            float release=E(t,2.323f,2.594f);
            float plant=Arc(t,2.322f,2.594f);
            float dt=Mathf.Max(0,t-3.29f);
            float lift=13.7f*dt-3.897f*dt*dt;
            float pull=E(t,3.245f,3.533f);
            Heel=(E(t,.40f,.86f)-E(t,1,1.55f))*.26f+(E(t,3.06f,3.29f)-E(t,3.31f,3.55f));
            b.hips=P(1.74f-.027f*test-.094f*lean-.22f*dt,.9614f+.004f*S(t*4.11f)-.258f*lower+.067f*Heel+lift,.025f*lean+.20f*dt);
            b.rot=P(6+15*lower+9*pull,67+9*test-28*lean+24*lower-475*dt,-2-7*lower+6*pull);
            var q=Q.Euler(0,b.rot.y,0);
            b.rf=V.Lerp(P(1.661f-.123f*release,.0962f+.068f*plant+.080f*Heel,.132f-.087f*release-.016f*Heel),
                b.hips+q*P(-.16f,-.565f,-.288f),pull);
            b.lf=V.Lerp(P(1.814f,.0965f,-.127f),b.hips+q*P(.212f,-.71f,.14f),E(t,3.036f,3.355f));
            b.rf.y+=lift*(1-pull);
            b.lf.y+=lift*(1-E(t,3.036f,3.355f));
            b.lh=V.Lerp(P(.28f,.064f,-.15f),P(.53f,.31f,.13f),pull);
            b.rh=V.Lerp(Guard,P(-.451f,.574f,-.32f),pull);
            b.wind=.129f+.036f*S(t*2.3f)+.17f*test+.28f*plant+pull*.45f+.32f*lower;
            b.face=P(6,-12);b.grip=1f;b.splay=.16f;
        }
        public static void Shape(ref Body b,float u){
            if(Shot==1){Kick(ref b,Seconds);return;}
            if(Shot!=2)return;
            float t=Seconds;
            if(t<6.093f){
                float progress=U(t,0,4.843f);
                var drift=Drift(t);
                float airborne=Flight(t);
                float dip=E(u,2.20f,2.49f);
                var delta=drift+Y*(.943f+airborne-.196f*dip)-b.hips;
                b.hips+=delta;
                b.rf+=delta;b.lf+=delta;
                if(t<4.843f){
                    // 3.1 rotations approaching the four rapid flips from the captured insert.
                    float turn=1.08f*progress+.84f*progress*progress-.92f*progress*progress*progress;
                    float bank=1-E(t,3.42f,4.843f);
                    float phase=progress*6.283185f;
                    b.rot=P(9+(12*S(phase*1.73f)-3)*bank,1626+1116*(1-turn),bank*(-16*C(phase)+5));
                    b.face=P(11*bank,-9-15*bank*S(phase*2));
                    var pivot=Q.Euler(0,b.rot.y,0);
                    float kick=(E(t,.23f,1.29f)-E(t,2.38f,3.99f));
                    b.rh=V.Lerp(P(-.56f,.59f,.12f),P(-.727f,.226f+.222f*S(phase),-.107f),bank);
                    b.lh=V.Lerp(P(.43f,.413f,.026f),P(.608f,.159f+.084f*C(phase*2),.24f),bank);
                    b.rf=b.hips+pivot*P(-.139f-.137f*bank,-.601f+.18f*kick,-.271f-.29f*kick);
                    b.lf=b.hips+pivot*P(.156f+.222f*bank,-.751f+.103f*kick,.176f+.122f*bank);
                    b.hand=.15f*bank;
                }
                b.wind=.368f+(.52f+.081f*S(6.4f*t))*(1-E(t,5.74f,6.402f));
            }
            if(t>6.092f&&t<6.51f)b.wind+=.44f*(1-E(t,6.093f,6.51f));
            float onFoot=E(t,5.969f,6.097f)*(1-E(u,17.9f,18.144f)+E(u,22.25f,22.451f));
            b.rf.y+=onFoot*-.00838f;
            b.lf.y+=onFoot*.00789f;
            // Let the turn finish in three-quarter profile, gaze just past the lens.
            float turnToBoy=E(t,27.66f,29.74f);
            b.face.y-=16*turnToBoy;
            b.rot.y-=10*turnToBoy;
        }
    }
}
