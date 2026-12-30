using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
public partial class Casting {
    // An anchored plant is constant in floor coordinates during the opposing leg's swing.
    // The feet are sampled from distance along the editable path, never accumulated per frame.
    static void Lap(float u,V line,float start,V hip,out V l,out V r,out float ll,out float rl){
        float length=Max(.01f,line.magnitude);
        int count=Max(4,CeilToInt(length/.436f));if(count%2!=0)count++;
        V step=line/count;
        V first=F*start;
        float phase=Clamp01(u)*count;
        float legLift=Min(1,length/2.5f);
        V Leg(bool right,out float air){
            float sign=right?1:-1;
            V flank=R*(.15f*sign)-F*(.043f*sign);
            V initial=first+R*(.155f*sign)+F*(right?.334f:-.315f);
            float k=phase-(right?0:1);
            if(k<=0){air=0;return initial;}
            // Right foot moves first, left foot is already behind the hips.
            int order=(FloorToInt(k*.5f)*2)+(right?0:1);
            float turn=Clamp01(phase-order);
            air=.102f*Sin(turn*PI)*legLift;
            V last=order<=1?initial:first+flank+step*(order-.496f);
            V next=first+flank+step*Min(count,order+1.504f);
            if(order>=count-2)next=first+line+flank+F*(right?.225f:-.198f);
            if(order>=count){air=0;return first+line+flank+F*(right?.225f:-.198f);}
            return V.Lerp(last,next,Ease(0,1,turn))+R*(sign*.041f*Sin(PI*turn));
        }
        l=Leg(false,out ll);r=Leg(true,out rl);
    }
    static void Ground(ref V hip,V spin,V a,V b,float la,float lb){
        for(int j=0;j<2;j++){
            V p=j==0?a:b;float lift=j==0?la:lb;
            V v=hip+Q.Euler(spin)*new V(j==0?-.094f:.094f,0,0)-p;
            hip.y=Min(hip.y,.092f+lift+Sqrt(Max(.0484f,.851f*.851f-v.x*v.x-v.z*v.z)));
        }
    }
    static void CloseBody(Score s,Cues m,float f,ref V p,ref V a,ref V b,ref V sp,ref V hip,
         ref float la,ref float lb,ref V gaze,ref float yawL,ref float yawR,ref float heel){
        if(s.key==1005){
            float c=Gate(48,55,83,91,f),dash=m.accent,reach=m.focus;
            float D=(s.mark-s.origin).magnitude;
            float dz=D-2.4113f, offset=s.stepLength-.31f;
            float rz=Max(.3f,D-1.003f);
            float crouch=Gate(49,60,74,87,f);
            // R lunges with the probing hand. L follows and catches the retreat.
            V z=new V(-.244f*dash,.871f-.17f*crouch+.012f*Sin(f*.82f),Lerp(.345f+offset,rz,dash));
            float rl=Gate(52,63,72,84,f), ll=Gate(55,66,72,82,f);
            V left=new V(-.156f-.195f*ll,0,.004f+offset+(.918f+dz-offset)*ll);
            V right=new V(.155f-.18f*rl,0,.667f+offset+(1.042f+dz-offset)*rl);
            float arcL=.148f*(Gate(55,60,61,66,f)+Gate(72,76,77,82,f));
            float arcR=.154f*(Gate(52,56,58,63,f)+Gate(72,76,79,84,f));
            p=V.Lerp(p,z,c);a=V.Lerp(a,left,c);b=V.Lerp(b,right,c);
            hip=V.Lerp(hip,new V(0,-13-9*reach+19*m.close,-4*reach),c);
            sp=V.Lerp(sp,new V(5+24*crouch-6*reach,11-34*reach+15*m.close,3+4*dash),c);
            yawR=Lerp(yawR,2-5*dash,c);yawL=Lerp(yawL,-26+15*dash,c);heel*=1-c;
            la=Lerp(la,arcL,c);lb=Lerp(lb,arcR,c);
            gaze=V.Lerp(gaze,s.mark+U*.96f,c);Ground(ref p,hip,a,b,la,lb);
        }else if(s.key==1017){
            float c=Ease(51,58,f),u=m.accent,run=Sin(u*PI*8);
            V line=s.egress;line.y=0;
            float z=.345f+s.stepLength-.31f;
            V spot=F*z+u*line;
            V basePosture=spot+U*(.848f-.055f*Abs(run)-.05f*Gate(54,60,61,68,f));
            p=V.Lerp(p,basePosture,c);
            Lap(u,line,z,p,out V left,out V right,out float liftL,out float liftR);
            a=V.Lerp(a,left,c);b=V.Lerp(b,right,c);
            la=Lerp(la,liftL,c);lb=Lerp(lb,liftR,c);
            hip=V.Lerp(hip,new V(0,7+11*run,3*run),c);
            sp=V.Lerp(sp,new V(9-12*Gate(56,65,91,99,f)+3*run,-6-19*run,-4*run-2),c);
            yawL=Lerp(yawL,-14,c);yawR=Lerp(yawR,24,c);heel*=1-c;
            gaze=s.mark+U*1.31f;Ground(ref p,hip,a,b,la,lb);
        }
    }
    static void CloseArms(Score s,Cues m,float f,V p,ref V a,ref V b,ref V dirA,ref V dirB,
                   ref V normal,ref float curl,ref float sign){
        if(s.key==1005){
            float c=Gate(50,56,83,91,f),aim=m.focus,close=m.close;
            float D=(s.mark-s.origin).magnitude;
            V elbow=p+V.Lerp(new V(.165f,.483f,.366f),new V(.222f,.319f,.439f),Ease(54,60,f));
            // Extend behind the advancing shoulder. Close the fingers only once the hips catch up.
            float advance=.652f+.086f*Gate(63,67,69,72,f);
            V pocket=new V(-.188f,.963f,Min(D-.298f,p.z+advance));
            V wrist=V.Lerp(elbow,pocket,aim);
            V free=p+new V(-.265f-.17f*aim,.25f-.076f*aim,.331f-.458f*aim+.17f*close);
            a=V.Lerp(a,wrist,c);b=V.Lerp(b,free,c);
            dirA=V.Slerp(dirA,V.Slerp(U+.18f*F,F-.135f*U+.2f*R,Ease(54,63,f)),c);
            dirB=V.Slerp(dirB,V.Slerp(-R+U,-R-.37f*U-F*.54f,aim),c);
            normal=V.Slerp(normal,-.73f*R-.84f*U,c);
            curl=Lerp(curl,.16f+.68f*close,c);sign*=1-Ease(50,55,f);
        }else if(s.key==1017){
            float c=Ease(54,64,f),u=m.accent,cycle=Sin(u*8*PI);
            a=V.Lerp(a,p+new V(.231f,.31f+.12f*cycle,.298f+.221f*cycle),c);
            b=V.Lerp(b,p+new V(-.219f,.29f-.114f*cycle,.263f-.214f*cycle),c);
            dirA=V.Slerp(dirA,F+U*(.3f+.47f*cycle),c);
            dirB=V.Slerp(dirB,F+U*(.4f-.47f*cycle),c);
            normal=V.Slerp(normal,-R-U*.14f,c);sign*=1-c;curl=Lerp(curl,.43f,c);
        }
    }
    public static void LeaveTogether(Performer partner,Score s,float u,float f){
        V front=s.CastFace;
        V path=s.companionEgress*s.companionSpeed;path.y=0;
        V cur=s.companionOrigin;
        V mid=path*u;float cycle=Sin(u*PI*6);
        V p=mid+U*(.852f-.046f*Abs(cycle))+.014f*R;
        V hip=new V(0,-9+6*cycle,cycle);
        Lap(u,path,0,p,out V a,out V b,out float l,out float r);
        Ground(ref p,hip,a,b,l,r);
        partner.Body(cur,Q.LookRotation(front,U),p,new V(9-10*Gate(54,62,91,98,f),11-15*cycle,5*cycle),
            hip,s.mark+U*1.31f,.72f,-cycle,0,-.25f);
        partner.Foot(0,a,-16,0,l);partner.Foot(1,b,17,0,r);partner.Drape(-.15f*cycle);
        for(int j=0;j<2;j++){
            int side=j*2-1;
            partner.Hand(j,p+new V(.212f*side,.378f-.118f*side*cycle,.329f-.162f*cycle*side),
                F+U*(.6f-.46f*side*cycle),-R*side,U*-.64f+R*side-.31f*F,.57f,0);
        }
    }
}
public sealed partial class Spell {
    Performer exitPartner;
    Transform exitShadow;
    void MoveInit(){
        if(score.key==1017){
            var pair=Node(guide.parent,"10 • Spacing partner only");
            exitPartner=new Performer(w,pair,true);
            exitShadow=w.Shadow(pair,U*.0017f,1.21f,1.57f,.44f);
            var stop=score.origin+Q.LookRotation(score.CastFace,U)*score.egress;
            w.Tube(guide,"Retreat path",w.Dye("E6AD66",2),.008f,.004f,score.origin+.032f*U,stop+.032f*U);
        }
    }
    void MoveAct(float f,Cues cues,Performer a,Studio stage){
        var target=stage.targets[0];
        Anchor=a.Wrist[1];Tip=a.Point;
        if(score.key==1005){
            var face=Q.LookRotation(score.CastFace,U);
            Hit=score.mark+face*new V(-.186f,.96f,-.151f);
            Charge=cues.close;
            target.Answer(.84f*Gate(69.6f,70,71.05f,72.1f,f));
        }else{
            Hit=score.mark;Charge=cues.accent;
            Casting.LeaveTogether(exitPartner,score,cues.accent,f);
            Toggle(exitPartner.root.parent,stage.showTarget);
            V p=exitPartner.pelvis.position;exitShadow.position=new V(p.x,.0017f,p.z);
        }
    }
}
}
