using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
public partial class Casting {
    public static void Pose(Performer actor,Score score,Cues data,float t,Transition join){
        if(Other(actor,score,data,t,join))return;
        var l=score.origin;
        V face=score.Care?score.CastFace:(score.mark-l).normalized;face.y=0;
        Q q=Q.LookRotation(face.normalized,V.up);
        float w=data.gather,k=data.send,h=data.transfer, breath=data.breath;
        var center=new V(.023f*h,.89f-.076f*h+.009f*breath+.014f*w,.035f+data.travel*score.stepLength+.052f*h);
        float lag=data.follow;
        float bob=.009f*(data.leftLift+data.rightLift);
        center.y+=bob;
        float rearStep=score.stepLength-.110f;
        float frontStep=score.stepLength+.133f;
        V footL=new V(-.154f,0,-.212f+data.leftStep*rearStep);
        V footR=new V(.156f,0,.224f+data.rightStep*frontStep);
        float dz=Max(Abs(footR.z-center.z+.018f),Abs(footL.z-center.z+.026f));
        center.y=Min(center.y,.092f+Sqrt(Max(.40f,.844f*.844f-dz*dz)));
        V goal=score.mark+U*1.35f;
        float attention=Ease(0,24,t)*.18f+.79f;
        var gaze=V.Lerp(goal,score.mark+score.emergence,Gate(score.release-19,score.release+1,score.release+7,score.impact,t)*.72f);
        if(score.key==1002)gaze=V.Lerp(goal,goal+U*1.27f,data.accent);
        if(score.Care)gaze=l+face*2.31f+U*(1.388f-.14f*k+.029f*breath);
        var lean=new V(2.4f+data.bow+3.8f*h,-6+data.turn,-1.6f*lag);
        var hips=new V(0,-4-8*h,-2.2f*h);
        float leftLift=.038f*data.leftLift,rightLift=.053f*data.rightLift;
        float yawL=-40-8*h,yawR=8-5*h,toe=4*h+.24f*data.leftLift;
        CloseBody(score,data,t,ref center,ref footL,ref footR,ref lean,ref hips,ref leftLift,ref rightLift,ref gaze,ref yawL,ref yawR,ref toe);
        float entry=join.Weight(score,t,out LinkPose from,out bool incoming);
        Load(from,entry,incoming,ref center,ref footL,ref footR,ref lean,ref hips,ref leftLift,ref rightLift);
        actor.Body(l,q,center,lean,hips,gaze,attention,lag,Gate(7,10,11,14,t)+Gate(score.home+3,score.home+6,score.home+7,score.home+10,t),data.wind*score.clothMotion);
        actor.Foot(0,footL,yawL,toe,leftLift);
        actor.Foot(1,footR,yawR,0,rightLift);
        actor.Drape(data.wind*score.clothMotion);
        float x=center.z;
        float y=center.y+.10f;
        V relaxedR=new V(.268f,y-.085f,x+.264f);
        V relaxedL=new V(-.275f,y-.096f,x+.135f);
        V loadR=new V(.062f,y+.524f,x+.258f);
        V loadL=new V(-.037f,y+.414f,x+.207f);
        float elbowRoom=score.key==1006?.0105f:score.key==1015?.004f:0;
        V reachR=new V(.073f,y+.403f+data.wrist,x+.705f-elbowRoom*Ease(90,107,t));
        V reachL=new V(-.162f,y+.156f,x+.196f);
        V a=V.Lerp(V.Lerp(relaxedR,loadR,w),reachR,k);
        V b=V.Lerp(V.Lerp(relaxedL,loadL,w),reachL,k);
        V dirA=V.Slerp(V.Slerp(F*.73f-U*.63f,U+F*.08f,w),F+U*(.025f+data.wrist*.85f),k);
        V dirB=V.Slerp(V.Slerp(F*.35f-U*.86f,R+F*.32f+U*.29f,w),R*.62f+F*.63f,k);
        AdjustHands(score,data,t,ref a,ref b,ref dirA,ref dirB);
        float curlA=.34f,signA=Clamp01(.91f*w+k);
        V palmA=V.Slerp(-R+.16f*F,-U-.44f*R,k);
        CloseArms(score,data,t,center,ref a,ref b,ref dirA,ref dirB,ref palmA,ref curlA,ref signA);
        GuardHands(from,entry,incoming,center,ref a,ref b,ref dirA,ref dirB);
        V poleA=R*.81f-U*.51f-F*.15f;
        V poleB=-R*.83f-U*.41f-F*.56f;
        actor.Hand(1,a,dirA,palmA,poleA,Lerp(curlA,.72f,entry),signA*(1-entry),0);
        actor.Hand(0,b,dirB,R*.4f-U,poleB,.39f+k*.45f,0,.3f*w);
    }
    static partial void AdjustHands(Score score,Cues data,float t,ref V right,ref V left,ref V finger,ref V other);
    static bool Other(Performer actor,Score score,Cues data,float t,Transition join){
        bool handled=false;CustomPose(actor,score,data,t,join,ref handled);return handled;
    }
    static partial void CustomPose(Performer actor,Score score,Cues data,float t,Transition join,ref bool handled);
}
}
