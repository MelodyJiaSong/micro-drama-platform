using UnityEngine;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
using static C6.Math3;

namespace C6 {
public static class Performance {
    public static readonly V DropR=P(-.295f,-.114f,-.095f),DropL=P(.317f,-.103f,-.115f);
    public static readonly V Guard=P(-.092f,.393f,-.293f),Hold=P(.098f,.256f,-.276f);
    public static readonly V Tip=P(-.162f,.568f,-.174f),Sip=P(-.032f,.66f,-.262f);
    public static V Path(float t,params (float time,V pt)[] knots) {
        if(t<=knots[0].time)return knots[0].pt;
        for(int j=1;j<knots.Length;j++){
            if(t>knots[j].time)continue;
            var a=knots[j-1];var b=knots[j];
            float dt=b.time-a.time,u=(t-a.time)/dt;
            var p=knots[Mathf.Max(0,j-2)];var q=knots[Mathf.Min(knots.Length-1,j+1)];
            V m=(b.pt-p.pt)*(.85f*dt/(b.time-p.time)),n=(q.pt-a.pt)*(.85f*dt/(q.time-a.time));
            if(j==1||p.pt==a.pt||a.pt==b.pt)m=V.zero;
            if(j==knots.Length-1||b.pt==q.pt||a.pt==b.pt)n=V.zero;
            return V.LerpUnclamped(a.pt,b.pt,u*u*(3-2*u))+u*(1-u)*((1-u)*m-u*n);
        }
        return knots[knots.Length-1].pt;
    }
    public static float Beat(float t,params (float t,float k)[] a) {
        for(int i=1;i<a.Length;i++)if(t<=a[i].t)return L(a[i-1].k,a[i].k,E(t,a[i-1].t,a[i].t));
        return a[a.Length-1].k;
    }
    public static V Step(V a,V b,float t,float t0,float t1,float lift=.075f)=>V.Lerp(a,b,E(t,t0,t1))+Y*lift*Arc(t,t0,t1);
    static void Travel(ref Body p,V start,V delta,float t,float a,float b,int count=4,float lift=.088f) {
        float u=U(t,a,b)*count;
        V right=p.rf+start,left=p.lf+start;
        for(int j=0;j<count;j++){
            V shift=delta*(j==count-1?1f:(j+1f)/(count-1));
            if(j%2==0)p.rf=Step(p.rf+((j==0)?start:V.zero),right+shift,u,j,j+1,lift);
            else p.lf=Step(p.lf+((j==1)?start:V.zero),left+shift,u,j,j+1,lift);
        }
        p.hips+=start+delta*U(u-.21f,0,count-.43f)+P(.048f*S(u*Mathf.PI),-.036f*Arc(Frac(u),.48f,1.0f),0);
        p.lean+=7*S(u*Mathf.PI);p.rot.z+=2.8f*S(u*Mathf.PI);
        p.rh.z-=.168f*S(u*Mathf.PI);p.lh.z+=.168f*S(u*Mathf.PI);
    }
    public static Body Evaluate(ActionId id,float t){
        Body a=new Body{
            hips=P(0,.938f,0),rot=P(1,8,0),face=P(0,0,0),
            rf=P(-.151f,.079f,-.046f),lf=P(.16f,.079f,.069f),rh=DropR,lh=DropL,
            blink=Blink(t),wind=.15f,hand=.23f,grip=.24f
        };
        switch(id) {
            case ActionId.Lesson: Lesson(ref a,t);break;
            case ActionId.Ritual:Ritual(ref a,t);break;
            case ActionId.Rescue:Rescue(ref a,t);break;
            case ActionId.Crossing:Crossing(ref a,t);break;
            case ActionId.Wine:Wine(ref a,t);break;
            case ActionId.Doubles:Doubles(ref a,t);break;
            case ActionId.Breath:Breath(ref a,t);break;
            default: Acting.Play(ref a,id,t);break;
        }
        a.Solve(t);
        if(id==ActionId.Bestow) {
            V pack=Bundle(a,t);
            float held=1-E(t,5.49f,6.12f);
            a.tray=1-E(t,5.75f,6.35f);
            V Release(int s,V palm,V joint) {
                V rest=pack+a.yaw*P(.086f*s,-.0445f,.057f);
                V slide=rest+a.yaw*P(s*.093f,-.076f,.097f)*E(t,5.49f,5.9f);
                return joint+ClampLen(V.Lerp(palm,slide,held)-joint,.667f);
            }
            a.palmR=Release(-1,a.palmR,a.shoulderR);
            a.palmL=Release(1,a.palmL,a.shoulderL);
            a.elbowR=Joint(a.shoulderR,a.palmR,a.chest*P(-.56f,-.8f,.51f),.321f,.352f);
            a.elbowL=Joint(a.shoulderL,a.palmL,a.chest*P(.56f,-.8f,.51f),.321f,.352f);
        }
        if(id==ActionId.Bead||id==ActionId.Hush) {
            if(id==ActionId.Bead) {
                V hold=a.yaw*P(-.016f,.012f,-.041f);
                float pick=E(t,1.02f,1.56f)-E(t,1.89f,2.26f);
                a.palmR=V.Lerp(a.palmR,P(-.741f,.366f,-.318f)-hold,pick);
                // Rest the bead on the gaze axis, with the palm one radius behind it.
                V jewel=a.head+a.look*P(0,.001f,-.334f);
                float gaze=E(t,2.21f,2.69f)-E(t,4.07f,4.81f);
                a.palmR=V.Lerp(a.palmR,jewel-hold,gaze);
            } else {
                float quiet=E(t,.87f,1.52f)-E(t,2.51f,3.23f);
                V hush=a.head+a.look*P(-.016f,-.137f,-.164f);
                a.palmR=V.Lerp(a.palmR,hush,quiet);
                a.hand=quiet;
                a.mouth*=1-.85f*quiet;
            }
            a.palmR=a.shoulderR+ClampLen(a.palmR-a.shoulderR,.667f);
            a.elbowR=Joint(a.shoulderR,a.palmR,a.chest*P(-.65f,-.83f,.16f),.321f,.352f);
        }
        float sip=id==ActionId.Lesson?E(t,3.13f,3.5f)-E(t,3.92f,4.39f):
                  id==ActionId.Ritual?E(t,1.05f,1.86f)-E(t,3.14f,3.89f)+E(t,5.89f,6.66f)-E(t,7.39f,8.04f):0;
        if(sip>0){
            var q=a.look*Q.Euler(114,-27,4);
            var at=a.head+a.look*P(.013f,-.059f,-.098f)-q*Y*.064f;
            a.palmL=V.Lerp(a.palmL,at,sip);
            a.elbowL=Joint(a.shoulderL,a.palmL,a.chest*P(.67f,-.72f,-.15f),.321f,.352f);
        }
        if(id==ActionId.Rescue) {
            float plant=E(t,8.15f,8.316f)-E(t,8.50f,8.77f);
            if(plant>0) {
                var spot=P(-.069f,.025f,.037f);
                a.press=-plant;
                a.palmR=a.shoulderR+ClampLen(V.Lerp(a.palmR,spot,plant)-a.shoulderR,.667f);
                a.elbowR=Joint(a.shoulderR,a.palmR,a.yaw*P(-.74f,-.08f,.78f),.321f,.352f);
            }
        }
        if(id==ActionId.Drain) {
            var turn=E(t,2.01f,2.42f)-E(t,3.06f,3.53f);
            if(turn>0) {
                var spout=a.head+a.look*P(.013f,-.059f,-.102f);
                var pot=a.yaw*Q.Euler(0,-49,-38);
                var handle=spout-pot*P(.181f,.048f);
                var basePoint=handle+pot*P(.084f,-.116f);
                a.palmR=V.Lerp(a.palmR,handle,turn);
                a.palmL=V.Lerp(a.palmL,basePoint,turn);
                a.elbowR=Joint(a.shoulderR,a.palmR,a.chest*P(-.83f,-.56f,-.26f),.321f,.352f);
                a.elbowL=Joint(a.shoulderL,a.palmL,a.chest*P(.71f,-.71f,-.21f),.321f,.352f);
            }
        }
        return a;
    }
    public static V Fly(float t) {
        float u=E(t,2.0f,20.9f);
        // The gourd recedes into the cloud bank while the master stays on its mark.
        float depth=E(t,9.7f,21.58f);
        return P(L(1.84f,-2.15f,u)-3.62f*depth,1.015f+.18f*S(t*.81f)+.34f*Arc(t,2,21)+.91f*depth,
            -.19f+1.46f*u+26.9f*depth*depth);
    }
    public static Q FlightTilt(float t)=>Q.Euler(-4*S(.75f*t),-5-3*S(.52f*t),-3*C(.82f*t));
    public static bool InAir(float t)=>t>=2.82f && t<21.62f;
    static void Crossing(ref Body b,float t) {
        b.rot=P(0,40,0);
        if(InAir(t)){
            var o=Fly(t);var r=FlightTilt(t);
            V top=o+r*P(-.84f,.603f,0);
            b.hips=top+r*P(-.018f,.906f,0);
            b.onDeck=true;
            b.rf=top+r*P(-.098f,.030f,.168f);b.lf=top+r*P(.078f,.033f,-.14f);
            b.rot=P(2+1.8f*S(.71f*t),76+3*S(.44f*t),4*C(t*.8f));
            b.rh=P(.159f,.361f,-.158f);b.lh=P(-.161f,.321f,-.185f);
            b.face=P(-8+4*C(t*.84f),-7*S(.79f*t),-2);b.wind=1;
        } else if(t<3) {
            b.rh=Path(t,(0f,DropR),(.76f,Guard),(1.68f,P(-.15f,.68f,-.34f)),(2.68f,Guard));
            b.lh=V.Lerp(DropL,Hold,E(t,.65f,2.18f));b.hand=.98f;
            b.face=P(-11*E(t,1,1.96f),-9,2);
        } else {
            b.rot.y=49;b.face=P(6,12,0);
            b.rh=V.Lerp(Hold,DropR,E(t,21.78f,22.94f));
        }
    }
    static void Rescue(ref Body b,float t) {
        // Feet break the top edge first. Accelerate into the fall, then brake
        // just before contact without changing the authored landing response.
        float fall=U(t,7.165f,8.04f);
        float y=3.777f*(1-fall)*(1+fall*(.20f-.12f*fall))-.476f*Arc(t,8.04f,8.76f);
        float x=Path(t,(0f,P(1.11f)),(7.21f,P(.94f)),(8.15f,P(.625f)),(8.36f,P(.48f)),(8.88f,P(.54f)),(10.08f,P(.466f))).x;
        float kneel=Arc(t,8.02f,8.83f);
        b.hips=P(x,.948f+y,-.126f);
        b.rf=P(.28f,.079f+Mathf.Max(0,y),.052f);
        b.lf=P(.842f,.079f+Mathf.Max(0,y)+.21f*Arc(t,7.5f,8.28f),-.324f);
        if(fall<1){b.rf.x+=x-.621f;b.lf.x+=x-.621f;}
        b.rot=P(4+60*kneel,88-24*E(t,7.65f,8.5f),11*kneel);
        b.rh=Path(t,(6,P(-.6f,.62f,.08f)),(7.65f,P(-.644f,.432f,0)),(8.32f,P(-.33f,.06f,-.456f)),(9.14f,P(-.203f,.21f,-.36f)),(10.26f,DropR));
        b.lh=Path(t,(6,P(.514f,.44f,.11f)),(7.95f,P(.766f,.536f,0)),(8.4f,P(.51f,.218f,0)),(9.13f,Hold),(10.77f,DropL));
        b.wind=.42f+.58f*Arc(t,7,9);b.face=P(14-39*kneel,35*E(t,8.9f,10.2f),-4);
    }
    public static V Bundle(Body b,float t) {
        V center=b.Root(Path(t,(0,P(0,.197f,-.319f)),(1.47f,P(-.018f,.36f,-.383f)),
            (2.84f,P(.009f,.2f,-.399f)),(4.61f,P(.006f,.25f,-.511f)),(5.49f,P(.006f,.25f,-.511f))));
        return V.Lerp(center,P(-.85f,1.142f,-.653f),E(t,5.49f,6.7f));
    }
    static void Wine(ref Body b,float t){
        b.rot=Path(t,(0,P(5,32,0)),(1.88f,P(12,39,-2)),(3.38f,P(5,42,3)),(4.45f,P(14,49,5)),(5.32f,P(12,49,4)),(6.7f,P(4,42,1)),(8.6f,P(1,34,0)));
        b.hips.y-=.06f*Arc(t,2.3f,6.3f);
        b.face=Path(t,(0,P(14,0)),(2.32f,P(19,9)),(4.23f,P(17,-5)),(4.61f,P(-13,2)),(6.15f,P(-8,3)),(8.55f,P(0,-7)));
        b.rh=Path(t,(0,P(-.26f,.035f,-.222f)),(1.83f,P(-.19f,.23f,-.362f)),(3.41f,P(-.167f,.26f,-.493f)),(4.06f,P(-.16f,.38f,-.49f)),(4.45f,P(-.149f,.29f,-.50f)),(5.37f,P(-.145f,.275f,-.495f)),(6.65f,Guard),(7.84f,DropR));
        b.lh=Path(t,(0,P(.184f,.064f,-.198f)),(1.73f,P(.168f,.192f,-.321f)),(3.27f,P(.128f,.177f,-.39f)),(5.83f,P(.117f,.21f,-.398f)),(6.88f,P(.14f,.187f,-.525f)),(7.49f,P(.13f,.184f,-.52f)),(8.6f,DropL));
        b.jars=true;
        b.grip=1-E(t,7.09f,7.73f);b.hand=1-E(t,5.54f,6.15f);b.wind=.43f;
        b.rh.y+=.051f*b.hand+.052f*Arc(t,5.54f,6.4f);
        b.lh+=P(.02f,-.042f,.038f)*b.grip-.045f*Y*Arc(t,7.1f,7.82f);
    }
    static void Doubles(ref Body b,float t){
        V r0=b.rf,l0=b.lf,r1=P(-.517f,.079f,-.271f),l1=P(.002f,.079f,.021f);
        b.rf=Step(Step(r0,r1,t,.98f,1.69f),r0,t,4.56f,5.41f,.092f);
        b.lf=Step(Step(l0,l1,t,2.32f,3.01f,.057f),l0,t,3.73f,4.29f);
        b.hips=Path(t,(0,P(0,.928f)),(.99f,P(.066f,.846f)),(1.69f,P(-.086f,.811f,-.073f)),(2.26f,P(-.313f,.82f,-.117f)),(2.68f,P(-.348f,.824f,-.163f)),(3.24f,P(-.232f,.876f,-.098f)),(3.87f,P(-.317f,.819f,-.11f)),(4.28f,P(-.171f,.8f,-.121f)),(4.9f,P(.032f,.848f)),(5.61f,P(.001f,.887f)),(6.39f,P(0,.938f)));
        b.rot=Path(t,(0,P(2,9)),(1.2f,P(-6,37,-9)),(2.12f,P(5,11,13)),(2.74f,P(1,-19,9)),(3.32f,P(9,32,-6)),(3.93f,P(13,63,2)),(4.74f,P(-3,11,-12)),(6.4f,P(2,9)));
        b.hips.x+=Beat(t,(0,0),(.98f,.057f),(1.47f,.086f),(1.92f,0),(2.54f,-.062f),(3.11f,0),
                        (3.91f,-.065f),(4.19f,-.097f),(4.66f,.119f),(4.92f,.073f),(5.42f,0));
        b.hips.y-=.127f*Arc(t,1.73f,3.31f);
        b.lean=-16*S(2.3f*t)*Arc(t,0,6.3f);b.face=P(9,-.37f*b.rot.y,2);
        b.rh=Path(t,(0,DropR),(.95f,Guard),(1.97f,P(-.51f,.266f,-.25f)),(2.66f,P(-.624f,.286f,-.18f)),(3.57f,Guard),(4.3f,P(-.33f,.35f,-.369f)),(5.2f,P(-.336f,.104f,-.314f)),(6,DropR));
        b.lh=Path(t,(0,DropL),(1.27f,P(.534f,.271f,-.18f)),(2.25f,Hold),(2.97f,P(.21f,.455f,-.214f)),(4.13f,P(.518f,.309f,-.114f)),(5.12f,Hold),(6.33f,DropL));
        b.splay=.36f;b.wind=.41f;
    }
    static void Breath(ref Body b,float t){
        float inhale=E(t,.34f,2.75f),exhale=E(t,3.21f,5.24f),recovery=E(t,5.66f,7.1f);
        b.rot=P(5-10*inhale+11*exhale-4*recovery,12+4*inhale-5*exhale,1);
        b.hips.y=.896f+.056f*inhale-.127f*exhale+.11f*recovery;
        b.rf.x=-.232f;b.lf.x=.211f;
        b.press=E(t,2.83f,3.97f)-E(t,5.01f,6.63f);
        b.rh=Path(t,(0,DropR),(.78f,P(-.382f,.02f,-.205f)),(2.72f,P(-.139f,.411f,-.26f)),(3.18f,P(-.148f,.393f,-.262f)),(4.08f,P(-.158f,.193f,-.408f)),(5.21f,P(-.234f,.023f,-.302f)),(6.4f,P(-.32f,-.05f,-.21f)),(7.2f,DropR));
        b.lh=P(-b.rh.x,b.rh.y+.009f,b.rh.z);
        b.face=P(8-8*inhale+7*exhale-6*recovery);b.splay=.67f;b.hand=b.grip=.01f;
        b.blink*=1-.86f*Arc(t,1,4.48f);b.wind=.62f;
    }
    // Three observed starts 20.084, 25.584, 30.084 s. The excerpt begins at 5.300 s.
    public static float RitualBeat(float time){
        float r=time-14.784f;
        if(r<5.5f)return r*(5.78f/5.5f);
        if(r<10f)return (r-5.5f)*(5.78f/4.5f);
        return (r-10f)*(5.78f/5.96f);
    }
    static void Ritual(ref Body b,float t) {
        float seg=RitualBeat(t);
        float drive=t<14.75f||t>30.94f?0:1;
        float slump=E(t,31.16f,32.00f);
        b.hips=P(.37f,.925f,.201f);
        b.rf=P(.16f,.079f,.08f);b.lf=P(.582f,.079f,.34f);
        b.rot=P(2,42,0);
        b.lh=P(.294f,.099f,-.165f);b.rh=DropR;
        b.grip=1;b.splay=.19f;
        if(t<14.78f){
            b.lh=Path(t,(0,b.lh),(.81f,P(.22f,.14f,-.23f)),(1.44f,P(.1f,.616f,-.27f)),(3.2f,P(.07f,.679f,-.195f)),(4.4f,Hold),(5.6f,P(.195f,.246f,-.328f)),(6.39f,P(.081f,.64f,-.258f)),(7.3f,P(.103f,.68f,-.213f)),(8.2f,P(.314f,.076f,-.13f)),(14.78f,P(.29f,.26f,-.18f)));
            b.rh=Path(t,(0,DropR),(6.82f,P(-.29f,.02f,-.13f)),(7.78f,P(-.19f,.31f,-.37f)),(8.93f,P(-.144f,.42f,-.51f)),(10.9f,P(-.24f,.398f,-.419f)),(13f,P(-.244f,.52f,-.33f)),(14.78f,P(-.213f,.24f,-.38f)));
            b.rot.x=-12*Arc(t,1,4)-14*Arc(t,5.95f,7.86f)+6*Arc(t,8,13);
            b.face=P(-18*Arc(t,1,4)-13*Arc(t,5.91f,7.77f),12*Arc(t,8.7f,11)-14*Arc(t,11.6f,13.84f),-3);
        } else {
            float j=seg;
            float u=E(t,30.6f,31.25f);
            b.hips+=Path(j,(0,P()),(.98f,P(.065f,-.067f,.032f)),(1.87f,P(.225f,-.149f,.008f)),(2.59f,P(.197f,-.159f,-.078f)),(3.6f,P(-.036f,-.122f,-.089f)),(4.62f,P(-.12f,-.141f,-.058f)),(5.78f,P()))*(1-u);
            b.rot=V.Lerp(Path(j,(0,P(2,42)),(1.22f,P(-8,18,-18)),(2,P(14,8,-24)),(2.64f,P(18,39,-16)),(3.42f,P(5,82,15)),(4.72f,P(17,64,9)),(5.78f,P(2,42))),P(15,49,0),u);
            b.rh=V.Lerp(Path(j,(0,P(-.213f,.24f,-.38f)),(1,P(-.131f,.38f,-.47f)),(2.1f,P(-.06f,.451f,-.464f)),(2.58f,P(-.36f,.329f,-.549f)),(3.73f,P(-.29f,.51f,-.384f)),(4.31f,P(-.133f,.42f,-.354f)),(5.78f,P(-.213f,.24f,-.38f))),Guard,u);
            b.lh=Path(j,(0,P(.29f,.26f,-.18f)),(1.5f,P(.32f,.186f,-.12f)),(2.6f,P(.45f,.221f,.022f)),(4.39f,P(.39f,.281f,-.211f)),(5.78f,P(.29f,.26f,-.18f)));
            b.lf=Step(Step(b.lf,P(.755f,.079f,.259f),j,.39f,1.04f),b.lf,j,3.81f,4.42f);
            b.rf=Step(Step(b.rf,P(.061f,.079f,-.017f),j,2.35f,3.05f),b.rf,j,5.08f,5.59f);
            float shift=Beat(j,(0,0),(.51f,-.132f),(.81f,-.091f),(1.21f,0),
                 (2.48f,.073f),(2.92f,.117f),(3.19f,.066f),(3.88f,-.116f),
                 (4.26f,-.12f),(4.62f,0),(5.14f,.166f),(5.39f,.151f),(5.78f,0));
            b.hips+=P(shift,-Mathf.Abs(shift)*.25f,.39f*shift)*(1-u);
            b.lean=drive*13*S(j*1.27f);b.face=P(-.56f*b.rot.x,-.37f*(b.rot.y-32),-3);
        }
        b.hand=E(t,7.1f,7.5f);b.wind=.18f+drive*.4f;
        if(slump>0){
            b.hips=V.Lerp(b.hips,P(.271f,.879f,.196f),slump);
            b.rot=V.Lerp(b.rot,P(79,48,-5),slump);
            b.face=V.Lerp(b.face,P(2,-39,6),slump);b.lean*=1-slump;
            b.rh=V.Lerp(b.rh,P(-.262f,.051f,-.756f),slump);
            b.lh=V.Lerp(b.lh,P(.301f,.045f,-.755f),slump);
            b.blink*=1-slump;
        }
    }
    static void Lesson(ref Body b,float t) {
        b.rot=Path(t,(0,P(9,66,0)),(2.24f,P(2,32,2)),(2.93f,P(11,23,-2)),(3.57f,P(-9,21,-3)),(4.49f,P(5,12,0)),(5.01f,P(7,-29,-12)),(5.68f,P(0,8,2)),(6.89f,P(1,24,1)),(7.71f,P(8,45,7)),(8.41f,P(8,-35,-8)),(9.15f,P(-6,19,1)),(10.14f,P(12,3,-2)),(10.63f,P(-8,36,0)),(11.05f,P(12,57,7)),(11.67f,P(2,6,-3)),(12.43f,P(0,10,0)),(14.62f,P(0,9,1)),(15.8f,P(9,-27,-4)),(16.46f,P(8,32,5)),(17.36f,P(11,33,6)),(17.93f,P(0,6,0)),(18.72f,P(-1,169,0)),(19.57f,P(-5,374,0)),(20.73f,P(1,495,3)),(21.25f,P(5,618,0)),(22.06f,P(6,747,0)),(22.64f,P(15,748,4)),(23.71f,P(1,738,0)),(24.8f,P(2,739,0)));
        float fall=U(t,.14f,2.26f),jump=Arc(t,17.965f,22.43f);
        // The sprite alternates front/back four times. Brake before the feet separate for landing.
        float turn=U(t,.34f,2.02f);
        float spinPhase=turn<.12f?turn*turn/.24f:turn>.88f?.88f-(1-turn)*(1-turn)/.24f:turn-.06f;
        b.rot.y+=1560f*(1-spinPhase/.88f);
        float height=2.019f*(1-fall*fall)+jump*(1.092f+.098f*S((t-18)*2.5f));
        float crouch=Beat(t,(0,0),(2.2f,0),(2.49f,.196f),(2.97f,0),(7.38f,0),(7.97f,.102f),(9.55f,.11f),(10.16f,.163f),(10.71f,.056f),(11.1f,.203f),(12.01f,0),(15.63f,0),(16.28f,.14f),(17.46f,.106f),(17.83f,.229f),(18.19f,0),(22.41f,0),(22.64f,.215f),(23.38f,.015f),(24.8f,0));
        float slide=.51f*(1-fall);
        b.hips=P(slide-.12f*Arc(t,10.59f,11.77f)+.121f*Arc(t,15.58f,16.45f)-.09f*Arc(t,16.49f,17.61f),.943f+height-crouch,.14f*(1-fall));
        // Translate each ankle only while it is free. The other leg takes the load first.
        V r0=b.rf,l0=b.lf;
        b.rf=Step(Step(r0,r0-.154f*X,t,7.24f,7.58f,.064f),r0,t,11.74f,12.08f,.057f);
        b.lf=Step(Step(l0,l0+.154f*X,t,7.78f,8.12f,.061f),l0,t,11.15f,11.48f,.056f);
        b.lf=Step(Step(b.lf,l0+.174f*X,t,15.36f,15.69f,.06f),l0,t,17.10f,17.40f,.044f);
        b.rf=Step(Step(b.rf,r0-.174f*X,t,15.91f,16.23f,.059f),r0,t,17.62f,17.91f,.046f);
        float transfer=Beat(t,(7f,0),(7.31f,.119f),(7.49f,.103f),(7.85f,-.186f),(8.03f,-.174f),(8.42f,0),
              (11f,0),(11.25f,-.099f),(11.4f,-.104f),(11.81f,.102f),(11.98f,.105f),(12.35f,0),
              (15.05f,0),(15.4f,-.122f),(15.59f,-.104f),(15.97f,.103f),(16.12f,.125f),(16.51f,0),
              (16.85f,0),(17.14f,-.125f),(17.31f,-.118f),(17.68f,.093f),(17.79f,.108f),(17.96f,0));
        b.hips.x+=transfer;
        b.hips.y-=.048f*(Arc(t,7.08f,8.33f)+Arc(t,11.11f,12.23f)+Arc(t,15.19f,16.33f)+Arc(t,16.96f,17.88f));
        b.lean-=transfer*36f;
        if(height>0){
            Q body=Q.Euler(0,b.rot.y,0);
            float tuck=Mathf.Clamp01(jump*3+(1-fall));
            float lift=1-fall>0?1-E(t,2.003f,2.26f):E(t,18.046f,18.26f)*(1-E(t,22.19f,22.43f));
            b.rf=V.Lerp(b.rf,b.hips+body*P(-.139f,-.86f+.259f*tuck,-.053f-.218f*tuck),lift);
            b.lf=V.Lerp(b.lf,b.hips+body*P(.156f,-.861f+.11f*tuck,.061f+.115f*tuck),lift);
            b.rf.y=Mathf.Max(b.rf.y,.079f);b.lf.y=Mathf.Max(b.lf.y,.079f);
        }
        if(t>21.21f&&t<22.22f) {
            float a=U(t,21.21f,22.22f)*360;
            float curl=E(t,21.21f,21.42f)-E(t,21.96f,22.22f);
            b.flip=a;
            Q spin=Q.Euler(0,b.rot.y,0);
            b.rf=V.Lerp(b.rf,b.hips+spin*P(-.14f,-.685f,-.219f),curl);
            b.lf=V.Lerp(b.lf,b.hips+spin*P(.13f,-.719f,.196f),curl);
        }
        b.rh=Path(t,(0,P(-.56f,.59f,.12f)),(2.29f,P(-.594f,.392f,-.121f)),(2.61f,P(-.297f,.086f,-.226f)),(3.35f,Guard),(4.21f,DropR),(5.42f,DropR),(6.11f,Tip),(7.36f,P(-.228f,.476f,-.348f)),(7.97f,P(-.47f,.368f,-.457f)),(8.56f,P(-.11f,.425f,-.489f)),(9.14f,Guard),(10.24f,P(-.143f,.339f,-.217f)),(10.66f,P(-.201f,.653f,-.213f)),(11.02f,P(-.202f,.294f,-.61f)),(11.48f,P(-.413f,.645f,-.371f)),(12.25f,Guard),(13.44f,P(-.186f,.86f,-.186f)),(14.73f,P(-.195f,.864f,-.192f)),(15.24f,P(-.144f,.591f,-.325f)),(16.18f,P(-.253f,.114f,-.563f)),(17.09f,P(-.54f,.232f,-.252f)),(17.8f,Guard),(18.61f,P(-.623f,.472f,-.158f)),(20.81f,P(-.69f,.541f,-.07f)),(21.74f,P(-.213f,.249f,-.23f)),(22.46f,P(-.52f,.246f,-.141f)),(23.56f,Guard),(24.78f,DropR));
        b.lh=Path(t,(0,P(.43f,.413f,.026f)),(2.61f,P(.349f,.19f,-.19f)),(3.06f,P(.21f,.246f,-.213f)),(3.45f,P(.069f,.615f,-.232f)),(3.93f,P(.041f,.652f,-.207f)),(4.49f,P(.24f,.026f,-.162f)),(4.89f,P(.32f,.074f,-.342f)),(5.16f,P(.505f,.138f,-.194f)),(5.79f,DropL),(6.5f,Hold),(7.5f,Hold),(8.01f,P(.45f,.29f,.16f)),(8.61f,Hold),(9.86f,P(.413f,.327f,-.079f)),(10.53f,Hold),(11.18f,P(.557f,.417f,.051f)),(12.2f,Hold),(15.49f,Hold),(16.41f,P(.542f,.45f,-.039f)),(17.72f,Hold),(18.43f,P(.625f,.49f,-.098f)),(20.81f,P(.617f,.504f,-.087f)),(21.73f,Hold),(22.56f,P(.496f,.251f,-.143f)),(24.09f,DropL));
        b.splay=.2f;
        float tuckHand=Arc(t,21.17f,22.29f);
        b.rh=V.Lerp(b.rh,P(-.16f,.203f,-.251f),tuckHand);
        b.lh=V.Lerp(b.lh,P(.161f,.186f,-.24f),tuckHand);
        b.face=P(-16*Arc(t,3.02f,4.23f)-13*Arc(t,6.14f,7.2f)-21*Arc(t,12.11f,15.52f)+12*Arc(t,15.79f,17.55f),
                 Beat(t,(0,-9),(3,0),(5,-19),(6.46f,0),(7.14f,35),(8.19f,-23),(8.81f,22),(10,0),(11,12),(12.3f,0),(16,-35),(17.42f,24),(18.12f,0),(23.6f,0)),0);
        b.face.x-=24f*(E(t,22.47f,22.98f)-E(t,23.63f,24.18f));
        b.face.y+=27f*Arc(t,22.23f,23.27f)-16f*Arc(t,23.27f,23.98f);
        b.grip=1-E(t,4.83f,4.976f);
        b.hand=E(t,5.56f,5.91f)*(1-E(t,17.5f,17.98f))+E(t,22.9f,23.51f)*(1-E(t,23.65f,24.3f));
        b.wind=.36f+.56f*(E(t,5.89f,6.42f)-E(t,22.83f,23.78f));
    }
    public static void Walk(ref Body b,V start,V delta,float t,float a,float end,int n=4,float lift=.088f)=>Travel(ref b,start,delta,t,a,end,n,lift);
}
}
