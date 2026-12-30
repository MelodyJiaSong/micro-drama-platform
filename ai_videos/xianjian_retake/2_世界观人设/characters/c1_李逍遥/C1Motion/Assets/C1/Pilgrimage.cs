using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
public partial class Casting {
    static partial void AtLarge(Performer a,Score s,Cues m,float t,Transition join);
    // Both soles start together. The moving foot passes the support and
    // settles at the next station. Only the last recovery step closes the gap.
    static V Alley(bool right,float phase,float step,out float lift) {
        int beat=Min(4,FloorToInt(phase));
        float frac=Clamp01(phase-beat),x=right?.105f:-.105f;
        float z=beat;lift=0;
        if((beat%2==0)==right){
            int from=Max(0,beat-1),to=Min(4,beat+1);
            z=Lerp(from,to,Ease(.042f,.958f,frac));
            lift=(beat==0||beat==4?.086f:.147f)*Sin(PI*frac);
        }
        return new V(x,0,(z-2)*step-.043f);
    }
    static partial void Extended(Performer a,Score s,Cues m,float t,Transition join){
        if(s.key>2023){AtLarge(a,s,m,t,join);return;}
        float b=m.bow,g=m.gather,e=m.send,k=m.turn,j=m.reaction;
        V l=new V(-.115f,0,-.091f),r=new V(.112f,0,.091f);
        float la=m.leftLift,ra=m.rightLift,ly=-9,ry=7;
        Q face=Q.LookRotation(s.CastFace,U);
        V hip=new V(.007f,.894f-.029f*b+.006f*m.breath,s.stepLength*m.travel);
        V spin=new V(0,-4,0),lean=new V(3+6*b,-3,-1.5f);
        V arm=new V(.262f,-.091f,.122f),left=new V(-.26f,-.085f,.13f);
        V dir=-U+F*.15f,ldir=-U+F*.114f;
        V aim=-R,laim=R;
        V pole=R*.761f-U*.512f-F*.604f,lpole=-R*.716f-U*.571f-F*.63f;
        float grip=.206f,open=.206f,fold=.261f,sign=0;
        V look=s.origin+face*new V(0,1.55f,1.81f);
        float focus=m.focus,tuck=0,sit=0,roll=0;
        switch(s.key){
        case 2019:{
            float phase=Clamp(m.travel,0,5),step=s.stepLength;
            l=Alley(false,phase,step,out la);r=Alley(true,phase,step,out ra);
            float swing=Cos(PI*phase)*e,weightShift=Sin(PI*phase)*e;
            float d=Clamp(phase-.5f,0,4);
            hip=new V(-.059f*weightShift,.886f-.049f*b-.027f*Cos(2*PI*phase)*e,(d-2)*step+.061f*b-.046f*Ease(104,122,t));
            ly=-6;ry=7;
            float outside=1-k;
            spin=new V(0,23*outside+6*swing,2*weightShift);
            lean=new V(3+9*b+7*e,42*outside-12*swing,-2*weightShift+3*g);
            look=s.origin+face*(hip+Q.Euler(0,72*outside-12*Gate(82,91,95,103,t),0)*new V(.01f,.623f-.109f*b,1.48f));
            focus*=.76f;
            arm=V.Lerp(arm,new V(.183f,.193f,.319f),g);
            left=V.Lerp(left,new V(-.254f,.012f,.193f),g);
            arm=V.Lerp(arm,new V(.214f,.123f+.109f*swing,.214f+.31f*swing),e);
            left=V.Lerp(left,new V(-.227f,.124f-.111f*swing,.202f-.307f*swing),e);
            Q turn=Q.Euler(0,41*outside,0);
            arm=turn*arm;left=turn*left;
            dir=turn*V.Slerp(dir,F+.93f*U-.251f*R,Max(g,e));
            ldir=turn*V.Slerp(ldir,F+.88f*U+.271f*R,e);
            pole=turn*(pole-U*.31f*e);lpole=turn*(lpole-U*.31f*e);
            aim=turn*aim;laim=turn*laim;
            grip=.31f+.32f*e;fold=.33f+.36f*e;
            break;}
        case 2020:{
            r.z+=m.rightStep*.137f;
            hip.y-=.041f*b;hip.x-=.024f*m.travel;
            spin=new V(0,12*k-8*g,1.8f*b);
            lean=new V(5+23*b,41*k-12*g,-3*b);
            look=s.origin+face*V.Lerp(new V(-.164f,.84f,.812f),new V(1.21f,1.57f,.57f),k);
            focus*=.735f;
            arm=V.Lerp(arm,new V(.112f,.083f,.449f),g);
            left=V.Lerp(left,new V(-.177f,.173f,.242f),g);
            Q turn=Q.Euler(0,38*k,0);
            arm=turn*arm;left=turn*left;
            dir=turn*V.Slerp(dir,F-.37f*U-R*.45f,g);
            ldir=turn*V.Slerp(ldir,F+.81f*R,g);
            aim=turn*V.Slerp(aim,-U,g);laim=turn*laim;
            pole=turn*pole;lpole=turn*lpole;
            grip=.374f-.211f*g;fold=.29f+.36f*g;
            break;}
        case 2021:{
            hip.y-=.076f*b;hip.z-=.017f*b;
            spin=new V(0,-6*e+11*k,-2*j);
            lean=new V(4+32*b-5*j,39*k-7*e,-4*e+7*j);
            look=s.origin+face*V.Lerp(new V(.029f,.817f,.816f),new V(1.21f,1.21f-.433f*j,.62f),k);
            focus*=.761f*(1-.33f*j);
            arm=V.Lerp(arm,new V(.097f,.188f,.287f),g);
            arm=V.Lerp(arm,new V(.087f,.128f,.539f),e);
            left=V.Lerp(left,new V(-.108f,.151f,.271f),g);
            left=V.Lerp(left,new V(-.162f,.134f,.427f),e);
            Q turn=Q.Euler(0,38*k,0);
            arm=turn*arm;left=turn*left;
            dir=turn*V.Slerp(dir,F-.459f*R-.315f*U,g);
            ldir=turn*V.Slerp(ldir,F+.549f*R+.13f*U,g);
            aim=turn*V.Slerp(aim,U,g);laim=turn*V.Slerp(laim,U,g);
            pole=turn*pole;lpole=turn*lpole;
            grip=.149f+.478f*g*(1-m.transfer);open=.138f+.376f*m.transfer;
            fold=.152f;
            break;}
        case 2022:{
            float turnL=Ease(21,36,t),turnR=Ease(39,53,t);
            l+=new V(-.078f,0,-.152f)*turnL;r+=new V(.059f,0,-.174f)*turnR;
            la=.066f*Sin(PI*turnL);ra=.072f*Sin(PI*turnR);
            ly-=17*turnL;ry+=14*turnR;
            sit=Gate(55,69,73,86,t);
            float drop=Gate(50,59,62,70,t);
            roll=Ease(65,86,t);
            tuck=1.43f*Gate(60,68,75,87,t);
            hip=new V(.087f*k*(1-roll),.888f-.037f*b-.681f*sit,-.12f*turnL-.348f*Ease(52,67,t)+(.016f+(s.stepLength-.098f))*m.travel);
            hip.z+=.06f*Sin(PI*roll);
            // Let the hips land before letting the heels shoot forward.
            la+=.059f*Gate(64,68,72,80,t);
            ra+=.061f*Gate(67,70,73,81,t);
            l.z=Lerp(l.z,hip.z+.536f,Ease(66,74,t));
            r.z=Lerp(r.z,hip.z+.522f,Ease(68,76,t));
            l.z=Lerp(l.z,hip.z-.056f,Ease(74,86,t));
            r.z=Lerp(r.z,hip.z-.017f,Ease(76,87,t));
            spin=new V(0,16*k*(1-roll),-4*k);
            lean=new V(2+14*b+19*drop+9*sit,41*k*(1-roll),-9*k*(1-roll));
            look=s.origin+face*(hip+Q.Euler(0,71*k,0)*new V(.063f,.462f-.322f*b,1.28f));
            focus*=.747f*(1-roll);
            arm=V.Lerp(arm,new V(.257f,.32f,.37f),g);
            arm=V.Lerp(arm,new V(.461f,.171f,.24f),e);
            left=V.Lerp(left,new V(-.337f,.279f,.268f),g);
            left=V.Lerp(left,new V(-.433f,.107f,.21f),e);
            Q turn=Q.Euler(0,34*k,0);
            arm=turn*arm;left=turn*left;
            arm=V.Lerp(arm,new V(.336f,-.035f,.067f),j);
            left=V.Lerp(left,new V(-.378f,-.02f,.066f),j);
            pole=turn*pole;lpole=turn*lpole;
            dir=turn*V.Slerp(dir,F+.356f*U,Max(g,e));ldir=turn*V.Slerp(ldir,F+.271f*U,Max(g,e));
            aim=turn*aim;laim=turn*laim;
            grip=fold=.186f-.117f*j;
            break;}
        case 2023:{
            hip.x+=.044f*k;hip.y+=.026f*g;
            lean=new V(2+13*b,24*k+2*g,-5*e);
            spin=new V(0,8*k,-1*g);
            look=s.origin+face*V.Lerp(new V(0,1.54f,1.42f),new V(1.211f,1.593f,.469f),k);
            look=V.Lerp(look,s.origin+face*new V(.111f,1.088f,.502f),.914f*Gate(74,86,94,108,t));
            arm=V.Lerp(arm,new V(.163f,.317f,.356f),g);
            left=V.Lerp(left,new V(-.183f,.143f,.223f),g);
            Q turn=Q.Euler(0,16*k,0);
            arm=turn*arm;left=turn*left;
            dir=turn*V.Slerp(dir,U+F*.49f-R*.17f,g);
            ldir=turn*V.Slerp(ldir,F+.91f*R,g);
            aim=turn*aim;laim=turn*laim;
            pole=turn*pole;lpole=turn*lpole;
            grip=.27f+.384f*g*e;open=.18f+.19f*g;
            break;}
        }
        float weight=join.Weight(s,t,out LinkPose mode,out bool entering);
        if(s.key==2022&&!entering){
            // No upright exit from loss of consciousness.
            l.x-=.033f*weight;r.x+=.027f*weight;
            left.x-=.069f*weight;arm.x+=.042f*weight;
            weight=0;
        }
        if(s.key==2019){
            V baseShift=F*(entering?-2:2)*s.stepLength;
            hip-=baseShift;l-=baseShift;r-=baseShift;
            if(m.travel>.0001f&&m.travel<4.9999f)weight=0;
            Load(mode,weight,entering,ref hip,ref l,ref r,ref lean,ref spin,ref la,ref ra);
            hip+=baseShift;l+=baseShift;r+=baseShift;
        }else Load(mode,weight,entering,ref hip,ref l,ref r,ref lean,ref spin,ref la,ref ra);
        Ground(ref hip,spin,l,r,la,ra);
        a.Body(s.origin,face,hip,lean,spin,look,focus,.39f*e-.35f*b+.14f*m.breath,m.close,m.wind*s.clothMotion);
        a.Foot(0,l,ly,0,la,0,tuck);a.Foot(1,r,ry,0,ra,0,tuck);
        a.SupportKnee(0);a.SupportKnee(1);
        a.Drape(m.wind*s.clothMotion,sit);
        GuardHands(mode,weight,entering,V.zero,ref arm,ref left,ref dir,ref ldir);
        a.Hand(1,hip+arm,dir,aim,pole,grip,sign,open,s.key==2023?g*Gate(14,31,58,72,t)*(1-weight):0);
        a.Hand(0,hip+left,ldir,laim,lpole,fold,0,open);
        if(s.key==2022)a.BraceFloor(-89*roll,2.21f*Gate(67,72,79,86,t),Ease(81,87,t));
        a.SettleCloth();
    }
}
public sealed partial class Spell {
    Transform lozenge;
    static readonly V Offer=new V(.024f,.831f,.771f);
    partial void FarProps();
    partial void FarWork(float f,Cues m,Performer a,Studio stage);
    partial void LaterProps(){
        commonSpace=Node(weapon,"Stage marks");
        commonSpace.SetPositionAndRotation(score.origin,Q.LookRotation(score.CastFace,U));
        if(score.key>2023){FarProps();return;}
        if(score.key==2020||score.key==2021){
            var oak=w.Dye("694030");
            Timber(commonSpace,"Bed side",oak,new V(.017f,.537f,.937f),new V(1.651f,.117f,.667f));
            Timber(commonSpace,"Mattress",w.Dye("82796D"),new V(.017f,.621f,.937f),new V(1.604f,.07f,.647f));
            for(int i=0;i<4;i++)Timber(commonSpace,"Bed post",oak,
                new V((i%2==0?-1:1)*.723f,.248f,.934f+(i<2?-.248f:.248f)),new V(.079f,.496f,.079f));
            Timber(commonSpace,"Bolster",w.Dye("C6B4A2"),new V(.041f,.718f,.891f),new V(.43f,.124f,.375f));
        }
        if(score.key==2021){
            lozenge=w.Ball(commonSpace,"Pill size marker",w.Dye("B38A3D"),Offer,new V(.018f,.018f,.018f));
        }
    }
    partial void LaterWork(float f,Cues m,Performer actor,Studio stage){
        if(score.key>2023){FarWork(f,m,actor,stage);return;}
        Anchor=actor.Wrist[1];Tip=actor.Point;Hit=actor.head.position;Charge=0;
        CueOne=actor.ankles[0].position;CueTwo=actor.ankles[1].position;
        if(score.key==2020||score.key==2021){
            CueOne=actor.Wrist[1];
            CueTwo=commonSpace.TransformPoint(Offer);
            if(lozenge){
                V hold=V.Lerp(actor.Wrist[1],actor.Point,.615f)+U*.014f;
                lozenge.position=V.Lerp(hold,CueTwo,m.transfer);
                lozenge.gameObject.SetActive(f>=17&&f<55.5f);
                if(f>=17&&f<55.5f)CueOne=lozenge.position;
                Hit=CueTwo;
            }
        }
    }
}
}
