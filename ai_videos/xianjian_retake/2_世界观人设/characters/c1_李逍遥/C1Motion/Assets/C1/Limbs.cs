using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
public sealed partial class Performer {
    void Leg(int i,int s){
        upperLeg[i]=Node(root,i==0?"L thigh":"R thigh");
        lowerLeg[i]=Node(root,i==0?"L shin":"R shin");
        ankles[i]=Node(root,i==0?"L boot":"R boot");
        var th=upperLeg[i];var calf=lowerLeg[i];var foot=ankles[i];
        w.Tunic(th,"Trousers",trouser,7,.045f,S(.037f,.032f),S(.19f,.054f,.057f),S(.65f,.07f,.078f),S(.92f,.078f,.086f),S(1.055f,.076f),S(1.12f,.055f));
        w.Tunic(calf,"Loose knee",trouser,8,.037f,S(-.112f,.06f),S(.024f,.086f),S(.076f,.092f),S(.115f,.079f),S(.153f,.084f),S(.204f,.066f));
        w.Tunic(calf,"Leg wraps",boot,7,.014f,S(.15f,.068f),S(.22f,.079f),S(.42f,.071f),S(.83f,.052f),S(.96f,.057f),S(1.024f,.05f));
        Binding(calf,true,boot,s);
        w.Shape(foot,"Black boot",boot,S(-.084f,.059f,.133f,.069f),S(-.06f,.061f,.135f,.07f),
             S(-.028f,.058f,.126f,.062f),S(.001f,.054f,.073f,.018f),S(.055f,.055f,.062f),S(.085f,.048f));
        w.Shape(foot,"Leather sole",seam,S(-.092f,.056f,.132f,.069f),S(-.088f,.0615f,.138f,.071f),S(-.077f,.0615f,.138f,.071f),S(-.074f,.058f,.133f,.07f));
        w.Shadow(foot,new V(0,-.0898f,.062f),.30f,.54f,.73f);
    }
    void Arm(int i,int s){
        var upper=upperArm[i]=Node(root,i==0?"L shoulder":"R shoulder");
        var lower=lowerArm[i]=Node(root,i==0?"L elbow":"R elbow");
        var hand=palms[i]=Node(root,i==0?"L wrist":"R wrist");
        w.Tunic(upper,"Inner sleeve",under,7,.028f,S(-.05f,.074f),S(.16f,.088f),S(.57f,.075f),S(.73f,.072f),S(.84f,.081f),S(1.06f,.064f),S(1.125f,.052f),S(1.18f,.023f),S(1.19f,.001f));
        w.Tunic(upper,"Hemp cap",linen,8,.019f,S(-.279f,.009f),S(-.205f,.063f),S(-.084f,.088f),S(.06f,.101f),S(.36f,.104f),S(.60f,.109f),S(.623f,.097f),S(.61f,.088f));
        w.Tunic(upper,"Rough cuff",thread,8,.022f,S(.563f,.109f),S(.583f,.11f),S(.599f,.109f));
        w.Tunic(lower,"Soft fold",under,7,.022f,S(-.183f,.001f),S(-.164f,.034f),S(-.102f,.061f),S(-.029f,.072f),S(.084f,.074f),S(.134f,.068f),S(.202f,.073f),S(.28f,.063f),S(.338f,.065f),S(.43f,.047f));
        w.Shape(lower,"Cotton bracer",belt,S(.32f,.052f),S(.412f,.054f),S(.75f,.038f),S(.97f,.034f),S(1.012f,.029f));
        Binding(lower,false,belt,s);
        // Fingers run along local +Y. Local +Z is the palm side. Joints can curl individually.
        w.Ball(hand,"Wrist",skin,V.zero,new V(.032f,.037f,.026f));
        w.Shape(hand,"Palm",skin,S(-.014f,.026f,.02f),S(.036f,.039f,.018f),S(.076f,.038f,.014f),S(.085f,.026f,.011f));
        for(int d=0;d<5;d++){
            bool thumb=d==4;
            float x=thumb?-.032f:(d-1.5f)*.018f;
            float len=thumb?.057f:d==3?.061f:d==1?.088f:.079f;
            float y=thumb?.025f:d==3?.067f:.074f;
            var joint=digits[i,d]=Node(hand,thumb?"Thumb":"Proximal "+d,new V(x*s,y,thumb?.009f:0));
            float r=thumb?.0118f:.00935f;
            w.Ball(joint,"Knuckle",skin,thumb?R*.006f*s:V.zero,new V(r*.973f,.0121f,r*.934f));
            w.Shape(joint,"Phalanx",skin,S(-.004f,r),S(len*.31f,r*.94f),S(len*.58f,r*.98f));
            var tip=tips[i,d]=Node(joint,"Distal",U*(len*.5f));
            w.Ball(tip,"Knuckle",skin,V.zero,new V(r,r,r));
            w.Shape(tip,"Phalanx",skin,S(0,r*.97f),S(len*.36f,r*.85f),S(len*.48f,r*.72f),S(len*.5f,.002f));
        }
    }
    // Positions are in player space. The elbow and knee are solved on their anatomical bend plane.
    public void Body(V basePos,Q heading,V hip,V chestAngles,V hipAngles,V gaze,float focus,float sway,float blink,float wind) {
        root.SetPositionAndRotation(basePos,heading); ReachError=0;LegError=0;
        pelvis.localPosition=hip;pelvis.localRotation=Q.Euler(hipAngles);
        torso.localPosition=hip+U*.086f;torso.localScale=new V(1,1.163f,1);torso.localRotation=Q.Euler(chestAngles);
        head.position=torso.TransformPoint(new V(0,.515f,.014f));
        V look=(gaze-head.position).normalized;
        head.rotation=Q.Slerp(torso.rotation,Q.LookRotation(look,U),focus);EyeLine=look;
        tail.localRotation=Q.Euler(4+12*sway+7*wind,4*wind,-5*sway-7*wind);
        cloth.localRotation=Q.Euler(1.8f+2*sway,4*wind,1.7f*wind);
        for(int i=0;i<2;i++){
            int s=i*2-1;
            lids[i].localScale=new V(1,1-.925f*blink,1);
            brows[i].localRotation=Q.Euler(0,0,s*(focus-.8f)*16);
            ties[i].localRotation=Q.Euler(9*sway+15*wind,0,s*(wind*11+sway*4));
            beltEnds[i].localRotation=Q.Euler(-5-11*sway,0,s*(5+11*wind));
        }
    }
    public void Foot(int i,V contact,float angle,float heel=0,float lift=0,float bendOffset=0,float kneeUp=0,bool anchorToe=false){
        int s=i*2-1;
        V h=Hip[i]=pelvis.TransformPoint(new V(s*.094f,0,0));
        var foot=ankles[i];
        Q turn=Q.Euler(0,angle,0);Q toe=Q.Euler(heel,0,0);
        V pivot=anchorToe?new V(0,-.088f,.207f):new V(0,-.092f,.181f);
        foot.localRotation=turn*toe;
        foot.localPosition=contact+U*(.092f+lift)+turn*(pivot-toe*pivot);
        if(anchorToe){
            // Constrain the actual lowest vertex to the lift track. A flat-foot
            // height estimate leaves a visible gap when only the toe is loaded.
            float lowest=100;
            foreach(var part in foot.GetComponentsInChildren<MeshFilter>(false))
                if(part.name!="Contact")lowest=Min(lowest,FloorHeight(part));
            if(lowest<5f)foot.position+=U*(lift-lowest);
        }
        V to=foot.position;V pole=root.rotation*turn*F;
        if(Abs(bendOffset)>.001f)pole=root.rotation*Q.Euler(0,angle+bendOffset,0)*F;
        if(kneeUp!=0)pole+=root.rotation*U*kneeUp;
        V mid=Knee[i]=Joint(h,to,.431f,.43f,pole);
        LegError=Max(LegError,(h-to).magnitude-.861f);
        Span(upperLeg[i],h,mid,pole);Span(lowerLeg[i],mid,to,pole);
        var sh=foot.Find("Contact");
        sh.position=new V(to.x,.003f,to.z)+root.rotation*turn*F*.062f;
        if(anchorToe){
            V toeShadow=root.TransformPoint(contact+turn*F*.173f);
            toeShadow.y=.003f;sh.position=V.Lerp(sh.position,toeShadow,Ease(0,39,heel));
        }
        sh.rotation=root.rotation*turn*Q.Euler(90,0,0);Toggle(sh,lift<.05f);
    }
    public void Hand(int i,V wrist,V dir,V palmFacing,V elbowBias,float fist,float sign,float spread=0,float indexOnly=0){
        int s=i*2-1;
        V shoulder=Shoulder[i]=torso.TransformPoint(new V(.18f*s,.305f,0));
        V to=root.TransformPoint(wrist)-shoulder;
        ReachError=Max(ReachError,to.magnitude-.598f);
        V wristPos=Wrist[i]=shoulder+V.ClampMagnitude(to,.598f);
        V mid=Elbow[i]=Joint(shoulder,wristPos,.318f,.283f,root.rotation*elbowBias);
        Span(upperArm[i],shoulder,mid,root.forward);
        Span(lowerArm[i],mid,wristPos,root.right);
        var hand=palms[i];hand.position=wristPos;
        V normal=V.ProjectOnPlane(palmFacing,dir);
        if (normal.sqrMagnitude<.0001f)normal=V.ProjectOnPlane(R,dir);
        hand.localRotation=Q.LookRotation(normal,dir);
        for(int d=0;d<5;d++){
            float curl=Lerp(fist,d<2?.012f:1,sign);
            if(indexOnly>0)curl=Lerp(curl,d==0?.074f:d==4?.379f:.753f,indexOnly);
            digits[i,d].localRotation=d==4?Q.Euler(32+24*curl,0,s*(24-41*curl)):
              Q.Euler(9+66*curl,0,s*(1.5f-d)*(1+6*spread));
            tips[i,d].localRotation=Q.Euler(d==4?35+38*curl:4+86*curl,0,0);
        }
        if(i==1)Point=tips[i,0].TransformPoint(U*.039f);
    }
}
}
