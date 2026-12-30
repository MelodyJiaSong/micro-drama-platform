using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
public partial class Casting {
    // A walk can stop on the open stance between two half steps.
    static V Advance(bool right,float phase,int count,float step,out float lift){
        int beat=Min(count-1,FloorToInt(phase));
        float u=Clamp01(phase-beat);
        bool swing=(beat%2==0)==right;
        int from=Max(0,beat-1),to=Min(count-1,beat+1);
        float z=swing?Lerp(from,to,Ease(.07f,.926f,u)):beat;
        lift=swing?.098f*Sin(PI*u):0;
        float x=right?.115f:-.115f;
        return new V(x,0,(z-(count-1)*.5f)*step-.067f+x*.197f);
    }
    static partial void AtLarge(Performer a,Score s,Cues m,float t,Transition join){
        float b=m.bow,g=m.gather,e=m.send,k=m.turn,j=m.reaction,handOff=m.transfer;
        V l=new V(-.114f,0,-.083f),r=new V(.114f,0,.076f);
        float ly=-9,ry=7,la=m.leftLift,ra=m.rightLift;
        Q face=Q.LookRotation(s.CastFace,U);
        V hip=new V(0,.891f+.005f*m.breath-.024f*b,s.stepLength*m.travel);
        V spin=new V(0,-4,0),lean=new V(3+5*b,-3,-1.5f);
        V arm=new V(.262f,-.09f,.121f),left=new V(-.26f,-.085f,.13f);
        V dir=-U+F*.15f,ldir=-U+F*.114f;
        V aim=-R,laim=R;
        V pole=R*.761f-U*.512f-F*.604f,lpole=-R*.716f-U*.571f-F*.63f;
        float grip=.188f,open=.216f,fold=.231f;
        V look=s.origin+face*new V(0,1.551f,1.765f);
        float focus=m.focus,tuck=0,sit=0,roll=0;
        int count=s.key==2026?4:s.key==2027||s.key==2029?2:0;
        float phase=Clamp(m.travel,0,count);
        float stride=0;
        if(count>0){
            l=Advance(false,phase,count,s.stepLength,out la);
            r=Advance(true,phase,count,s.stepLength,out ra);
            float d=Clamp(phase-.5f,0,count-1);
            float f=Sin(PI*phase),h=Gate(0,.512f,count-.55f,count,phase);
            hip.x=-.051f*f;
            hip.z=(d-(count-1)*.5f)*s.stepLength+.026f*b;
            hip.y-=.015f*h*Cos(2*PI*phase);
            stride=Cos(PI*phase)*h;
            ly=-5;ry=5;
            arm.z+=.206f*stride;left.z-=.206f*stride;
            arm.y+=.091f*Abs(stride);left.y+=.088f*Abs(stride);
            dir+=F*.616f*stride;ldir-=F*.624f*stride;
        }
        bool hurt=s.key==2024||s.key==2025;
        switch(s.key){
        case 2024:case 2025:{
            bool struck=s.key==2024;
            float time=struck?t:106;
            float sink=Ease(31,57,time),step=m.rightStep,fl=m.follow;
            float support=handOff;
            roll=struck?0:fl;
            tuck=1.3f*Ease(36,51,time)*(1-Ease(.11f,.87f,roll));
            sit=sink*(1-roll);
            hip=new V(.012f+.028f*b,.891f-.672f*sink-.071f*Gate(26,37,41,56,time)+.649f*roll,-.041f-.253f*step-.1f*sink);
            r.z-=.292f*step;r.x+=.079f*step;
            l.z+=.19f*Ease(39,49,time);l.x-=.073f*Ease(39,49,time);
            la+=.062f*Gate(38,42,45,49,time);
            r.z=Lerp(r.z,.157f,Ease(50,65,time));
            ra+=.07f*Gate(49,54,60,66,time);
            if(roll>0){
                // Pull both boot paths through the inverse torso rotation.
                // The heel bears the load first. The shins then straighten
                // while the shoulder settles. No backward-and-forward scrape.
                float theta=89*Deg2Rad*roll;
                float cs=Cos(theta),sn=Sin(theta);
                float outwards=Ease(.281f,1,roll);
                float dist=Lerp(.501f,.778f,outwards);
                float dy=Lerp(-.127f,-.091f,roll);
                hip.y=.092f+sn*dist-cs*dy;
                l.z=hip.z+cs*dist+sn*dy;
                r.z=hip.z+cs*Lerp(.551f,.751f,outwards)+sn*Lerp(-.127f,.016f,roll);
            }
            // A changed retreat length repositions the final resting point
            // on both sides of the cut. The default trajectories stay intact.
            float extra=(s.stepLength-.329f)*step;
            hip.z-=extra;r.z-=extra;l.z-=extra*Ease(39,49,time);
            float catchBreath=Gate(23,33,42,57,time);
            spin=new V(0,7*k+4*g,2*k);
            lean=new V(2+19*b+18*catchBreath-8*support,19*k-6*g,1.8f+3*g+5*k);
            float holding=Max(g,.327f*sit);
            arm=V.Lerp(arm,new V(.07f,.173f,.293f+.048f*catchBreath),holding);
            arm=V.Lerp(arm,new V(.325f,-.03f,.087f),roll);
            float reach=Gate(24,38,48,57,time);
            left=V.Lerp(left,new V(-.386f,.074f,-.116f),reach);
            left=V.Lerp(left,new V(-.332f,-.1615f,-.019f),sink);
            left=V.Lerp(left,new V(-.315f,.053f,.217f),support);
            // The hand clears the stone on the way to the arriving support.
            left.y+=.117f*Sin(PI*support)*(1-roll);
            left=V.Lerp(left,new V(-.352f,-.038f,.091f),roll);
            dir=V.Slerp(dir,-R-.491f*F+.059f*U,holding);
            ldir=V.Slerp(ldir,-F-.091f*U-.318f*R,sink*(1-roll));
            ldir=V.Slerp(ldir,-R+.112f*U,Ease(0,.516f,support));
            ldir=V.Slerp(ldir,F+.27f*U+.416f*R,Ease(.516f,1,support));
            aim=V.Slerp(aim,-F+.19f*U,holding);laim=V.Slerp(laim,-U,sink*(1-roll));
            pole=R*.98f-U*.76f-F*.642f;lpole=-R*.961f-U*.51f-F*.22f;
            look=s.origin+face*new V(.12f+k,1.571f-.375f*b-.091f*j,1.17f);
            focus=.69f*(1-roll);
            grip=.237f+.091f*holding;fold=.118f+.148f*support;open=.362f;
            break;}
        case 2026:{
            float yaw=31*k-4*stride;
            spin=new V(0,14*k-6*stride,-2.1f*k);
            hip.y-=.098f*b;
            lean=new V(3+34*b,yaw,2.8f*k);
            V first=new V(-.435f,.12f,-.071f),second=new V(.527f,.12f,.281f);
            V spot=V.Lerp(first,second,Ease(27,41,t));
            look=s.origin+face*V.Lerp(spot,new V(-1.073f,1.254f,1.31f),Ease(64,81,t));
            focus=.53f+.13f*b;
            float leftFirst=1-Ease(28,37,t);
            left=V.Lerp(left,new V(-.308f,-.102f,.418f),g*leftFirst);
            arm=V.Lerp(arm,new V(.324f,-.096f,.421f),g*(1-leftFirst));
            Q q=Q.Euler(0,yaw,0);
            arm=q*arm;left=q*left;dir=q*dir;ldir=q*ldir;
            pole=q*pole;lpole=q*lpole;aim=q*aim;laim=q*laim;
            grip=fold=.114f+.224f*(1-b);open=.146f+.243f*b;
            break;}
        case 2027:{
            spin=new V(0,8*k+3*stride,0);lean=new V(2+21*b,13*k-6*stride,1.2f*stride);
            look=s.origin+face*new V(.941f*k,1.543f-.329f*b,1.404f);
            focus=.75f-.376f*b;
            // Cover the right fist with a left palm just beyond the knuckles.
            V pair=new V(.021f,.284f-.026f*b,.335f+.091f*e);
            arm=V.Lerp(arm,pair+new V(.092f,-.017f,-.03f),g);
            left=V.Lerp(left,pair+new V(-.103f,.005f,.058f),g);
            dir=V.Slerp(dir,-R+.326f*U+.19f*F,g);
            ldir=V.Slerp(ldir,R+.2f*U-.087f*F,g);
            aim=V.Slerp(aim,F-.09f*U,g);laim=V.Slerp(laim,-F-.135f*U,g);
            pole=V.Lerp(pole,R*.917f-U*1.09f-F*.225f,g);
            lpole=V.Lerp(lpole,-R*.96f-U*1.08f-F*.24f,g);
            grip=.249f+.743f*g;fold=.231f-.127f*g;open=.174f;
            break;}
        case 2028:{
            r.z+=.207f*m.rightStep;r.x+=.029f*m.rightStep;
            hip.x+=.044f*m.travel;hip.y-=.033f*b;
            spin=new V(0,9*k-6*e,-1.6f*e);
            lean=new V(4+14*b,34*k-14*e,-4*e+2*handOff);
            look=s.origin+face*new V(1.297f*k,1.57f+.162f*b,1.24f-.484f*Abs(k));
            arm=V.Lerp(arm,new V(.161f,.204f,.291f),g);
            arm=V.Lerp(arm,new V(.191f,.214f,.496f),e);
            left=V.Lerp(left,new V(-.219f,.08f,.167f),g);
            Q q=Q.Euler(0,24*k-9*e,0);
            arm=q*arm;left=q*left;
            dir=q*V.Slerp(dir,F+.372f*U-.319f*R,Max(e,g));
            aim=q*V.Slerp(aim,U,Max(e,g));laim=q*laim;
            pole=q*pole;lpole=q*lpole;
            grip=.24f-.15f*g+.859f*handOff;
            fold=.37f+.449f*handOff;open=.117f+.31f*e*(1-handOff);
            break;}
        case 2029:{
            spin=new V(0,19*k+4*stride,1.08f*g);
            lean=new V(4-11*j+9*b,42*k-8*stride,2*g-3*e);
            hip.z-=.036f*g;
            focus=.752f;
            float behind=Gate(48,56,58,70,t);
            look=s.origin+face*V.Lerp(new V(.229f,1.574f+j*1.474f,1.886f),new V(-1.96f,1.512f,.796f),behind);
            left=V.Lerp(left,new V(-.509f,.084f,-.056f),g);
            arm=V.Lerp(arm,new V(.179f,.196f,.384f),e);
            Q q=Q.Euler(0,23*k,0);
            arm=q*arm;left=q*left;
            dir=q*V.Slerp(dir,F+.278f*U-.235f*R,e);
            ldir=q*V.Slerp(ldir,-R-.514f*U+F*.227f,g);
            aim=q*V.Slerp(aim,U,e);laim=q*V.Slerp(laim,-F,g);
            pole=q*pole;lpole=q*lpole;
            grip=.278f+.167f*b-.136f*e;fold=.167f-.111f*g;open=.19f+.344f*g;
            break;}
        }
        float weight=join.Weight(s,t,out LinkPose mode,out bool entering);
        if(hurt&&(!entering||s.key==2025)){
            // These options express the direction of arriving momentum,
            // never a running or standing pose after the injury.
            if(weight>.0001f){
                float w=weight*(1-roll);
                V bias=mode==LinkPose.Run ? new V(.005f,.011f,-.043f):
                    mode==LinkPose.Sidestep ? new V(-.046f,.008f,.002f):
                    mode==LinkPose.Guard ? new V(.008f,.006f,-.013f):
                    new V(.024f,.009f,.039f);
                hip+=w*bias;
                lean+=w*new V(121*bias.z,177*bias.x,61*bias.x);
                left.x-=.032f*w;arm.x+=.031f*w;
                spin.y+=145*bias.x*w;
            }
            weight=0;
        }
        if(count>0){
            // Mid-step trims inherit the active leg. Preserve its planted
            // partner and modulate torso, pelvis and arms across the cut.
            if(weight>.0001f){
                V bias=mode==LinkPose.Run ? new V(.005f,-.039f,.121f):
                    mode==LinkPose.Sidestep ? new V(.134f,-.057f,0):
                    mode==LinkPose.Guard ? new V(.034f,-.061f,-.049f):
                    new V(-.017f,-.092f,.094f);
                float sign=entering?-1:1;
                hip+=weight*new V(bias.x*sign,bias.y,bias.z*sign);
                lean=V.Lerp(lean,mode==LinkPose.Run?new V(21,13*sign,2):
                    mode==LinkPose.Sidestep?new V(12,22*sign,-9*sign):
                    mode==LinkPose.Guard?new V(9,18,6):new V(17,-26,5),weight);
                spin.y+=weight*(mode==LinkPose.Run?7:mode==LinkPose.Guard?16:-9)*sign;
                weight*=.78f;
            }
        }else Load(mode,weight,entering,ref hip,ref l,ref r,ref lean,ref spin,ref la,ref ra);
        Ground(ref hip,spin,l,r,la,ra);
        float cloth=hurt?.142f*(1-roll):m.wind;
        a.Body(s.origin,face,hip,lean,spin,look,focus,hurt?.129f*g:.42f*e-.369f*b,m.close,cloth*s.clothMotion);
        a.Foot(0,l,ly,0,la,0,tuck);a.Foot(1,r,ry,0,ra,0,tuck);
        a.SupportKnee(0);a.SupportKnee(1);
        a.Drape(cloth*s.clothMotion,sit);
        GuardHands(mode,weight,entering,V.zero,ref arm,ref left,ref dir,ref ldir);
        a.Hand(1,hip+arm,dir,aim,pole,grip,0,open);
        a.Hand(0,hip+left,ldir,laim,lpole,fold,0,open);
        if(s.key==2025)a.BraceFloor(-89*roll,-1.14f*Sin(roll*PI),Ease(80,86,t));
        a.SettleCloth();
    }
}
public sealed partial class Spell {
    Transform studyBlade,propUp,highMark;
    static readonly V startPad=new V(-.026f,.47f,-.996f);
    static readonly V stopPad=new V(-.026f,.47f,-.579f);
    void LowMark(string label,V at,Material colour){
        Board(commonSpace,label,colour,at,new V(.347f,.011f,.156f));
    }
    partial void FarProps(){
        var buff=w.Dye("9F745B");var ash=w.Dye("5A6C77");
        if(score.key==2024){
            studyBlade=Node(commonSpace,"Blunt rehearsal point");
            Timber(studyBlade,"Training blade",w.Dye("AFBBC1"),new V(0,0,.352f),new V(.031f,.044f,.704f));
            Board(studyBlade,"Guard",buff,new V(0,0,.671f),new V(.224f,.052f,.049f));
            Board(studyBlade,"Grip",w.Dye("574739"),new V(0,0,.772f),new V(.047f,.047f,.19f));
        }
        if(score.key==2024||score.key==2025){
            propUp=Node(commonSpace,"Retractable support mark");
            Timber(propUp,"Shoulder pad",ash,V.zero,new V(.284f,.274f,.113f));
            Board(propUp,"Lower pad",ash,new V(0,-.212f,-.017f),new V(.199f,.214f,.079f));
        }
        if(score.key==2026){
            LowMark("Low mark A",new V(-.435f,.006f,-.071f),ash);
            LowMark("Low mark B",new V(.527f,.006f,.281f),ash);
        }
        if(score.key==2027||score.key==2028){
            LowMark("Elder A",new V(-.154f,.006f,1.172f),buff);
            LowMark("Elder B",new V(1.061f,.006f,.854f),ash);
        }
        if(score.key==2029){
            highMark=Node(commonSpace,"High eyeline");
            w.Ball(highMark,"Attendant height",ash,V.zero,new V(.112f,.102f,.092f));
            LowMark("Behind and left",new V(-.664f,.006f,-.524f),ash);
            LowMark("Threshold",new V(.166f,.006f,1.736f),buff);
        }
    }
    partial void FarWork(float f,Cues m,Performer actor,Studio stage){
        Anchor=actor.Wrist[1];Tip=actor.Point;Hit=actor.head.position;Charge=0;
        CueOne=actor.Wrist[0];CueTwo=actor.Wrist[1];
        if(studyBlade){
            V target=new V(.047f,1.072f,.164f);
            studyBlade.localPosition=V.Lerp(new V(.26f,1.014f,1.194f),target,m.send);
            studyBlade.localRotation=Q.Euler(-3,7-6*m.send,0);
            studyBlade.gameObject.SetActive(f<=47);
            CueOne=studyBlade.position;Hit=commonSpace.TransformPoint(target);
        }
        if(propUp){
            propUp.localPosition=V.Lerp(startPad,stopPad-F*(score.stepLength-.329f),m.transfer);
            propUp.gameObject.SetActive(m.transfer>.001f);
            CueTwo=propUp.TransformPoint(new V(0,0,.0565f));
        }
        if(score.key==2026){
            CueOne=commonSpace.TransformPoint(new V(-.435f,.011f,-.071f));
            CueTwo=commonSpace.TransformPoint(new V(.527f,.011f,.281f));
        }
        if(highMark){
            highMark.localPosition=new V(.166f,2.846f,1.736f);
            highMark.gameObject.SetActive(f>=22&&f<=135);
            CueOne=highMark.position;CueTwo=commonSpace.TransformPoint(new V(-.664f,.006f,-.524f));
        }
    }
}
}
