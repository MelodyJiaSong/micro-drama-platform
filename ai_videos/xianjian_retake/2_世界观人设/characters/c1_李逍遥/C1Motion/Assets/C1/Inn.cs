using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;

namespace C1 {
public partial class Casting {
    static partial void Commons(Performer a,Score s,Cues m,float t,Transition join);
    static partial void ActLife(Performer a,Score s,Cues m,float t,Transition join){
        if(s.key>2011){Commons(a,s,m,t,join);return;}
        V l=new V(-.109f,0,-.061f),r=new V(.111f,0,.063f);
        float b=m.bow,g=m.gather,e=m.send,k=m.turn,fl=m.follow,j=m.reaction;
        float heelL=0,heelR=0,ly=-11,ry=9,la=m.leftLift,ra=m.rightLift;
        Q face=Q.LookRotation(s.CastFace,U);
        V hip=new V(.004f,.895f+.006f*m.breath,s.stepLength*m.travel);
        V spin=new V(0,-4,0),lean=new V(3,-4,0);
        V arm=new V(.262f,-.102f,.139f),left=new V(-.261f,-.101f,.135f);
        V dir=-U+F*.152f,ldir=-U+F*.17f;
        V aim=-R,laim=R;
        V pole=R*.66f-U*.54f-F*.71f,lpole=-R*.66f-U*.54f-F*.71f;
        float grip=.18f,open=.24f,sign=0,fold=.22f,seated=0;
        V look=s.mark+U*1.47f;
        float focus=m.focus;
        switch(s.key){
        case 2008:{
            float sit=Gate(22,41,47,64,t),rise=Gate(45,56,57,69,t);
            float hands=Gate(12,31,49,61,t);
            seated=sit;
            spin=new V(0,5*g,1.1f*g);
            lean=new V(1+19*b+21*rise,4-9*b,4*g);
            hip.y-=.689f*sit+.148f*rise;
            hip.x+=.028f*b;
            // Bring the heels under a still seated body, lift the sole during the
            // recovery stroke. Both shoe targets become world-locked before push-off.
            l.z=Lerp(Lerp(l.z,hip.z+.688f,sit),.358f,Ease(31,43,t));
            r.z=Lerp(Lerp(r.z,hip.z+.578f,sit),.459f,Ease(33,45,t));
            l.x-=.048f*Ease(30,43,t);r.x+=.042f*Ease(32,42,t);
            la+=.091f*Gate(31,36,39,45,t);
            ra+=.082f*Gate(32,36,38,43,t);
            hip.z+=.342f*Ease(42,59,t)-.025f*Ease(60,72,t);
            hip.y+=.062f*Gate(47,51,54,61,t);
            float pressing=Gate(36,42,49,55,t);
            lean.z-=12f*pressing;
            float palmY=Lerp(-.108f,Max(-.149f,.058f-hip.y),pressing);
            arm=V.Lerp(arm,new V(.312f,palmY,.042f-.061f*Ease(42,50,t)),hands);
            arm=V.Lerp(arm,new V(.287f,.091f,.39f),e*(1-hands));
            left=V.Lerp(left,new V(-.317f,.109f,.364f),g);
            float arch=Lerp(.15f,-1.505f,hands)+1.57f*e*(1-hands);
            dir=-U*Cos(arch)+F*Sin(arch)+R*.08f*hands;
            ldir=V.Slerp(ldir,F+.24f*U,g);
            aim=V.Slerp(-R,-U,hands);
            look=s.origin+face*new V(-.44f*k,1.41f,1.71f);
            focus*=1-fl;grip=.082f;
            break;}
        case 2009:case 2010:{
            float step=m.rightStep;
            r+=new V(.288f,0,.252f)*step;
            ry+=21*step;
            hip.x+=.136f*step;
            hip.y-=.061f*step+.051f*b;
            spin=new V(0,-6+21*e-11*j,1.28f*e);
            lean=new V(4-10*g+1*e+25*b,spin.y+8*e-3*g,2*g+6*e-8*j);
            // Cross the forearms in separate planes, then open into the boast.
            // Keep the lower wrist under the opposite sleeve. Withdraw it
            // down and out as the upper arm opens. Do not drag through the cuff.
            V foldedLeft=new V(.113f,.395f,.285f);
            arm=V.Lerp(arm,new V(-.122f,.199f,.198f),g);
            left=V.Lerp(left,foldedLeft,g);
            dir=V.Slerp(dir,-R+.39f*U-.09f*F,g);
            ldir=V.Slerp(ldir,R+.12f*U-.65f*F,g);
            pole=V.Lerp(pole,R*.7f-U+F*.156f,g);
            lpole=V.Lerp(lpole,-R*.82f-U*.37f+F*.226f,g);
            aim=V.Slerp(aim,-F,g);
            arm=V.Lerp(arm,new V(.447f,.221f,.411f),e);
            dir=V.Slerp(dir,F+.418f*R-.337f*U,e);
            aim=V.Slerp(aim,-U+.37f*F,e);
            V salute=new V(-.311f,.581f,.111f);
            V elbowOut=-R*.91f-U*.69f-F*.43f;
            V raised=U+.26f*R;
            if(s.key==2009){
                // Unfold in front of the chest before carrying the hand upward.
                float v=Ease(47,66,t),a0=1-v;
                V sweep=a0*a0*foldedLeft+2*a0*v*new V(-.518f,.426f,.521f)+v*v*salute;
                float on=Ease(45,48,t);
                left=V.Lerp(left,sweep,on);
                arm+=new V(.015f,-.041f,.069f)*Gate(48,52,53,59,t);
                V archDir=V.Slerp(R+.12f*U-.65f*F,raised,v)+F*.58f*Sin(PI*v);
                ldir=V.Slerp(ldir,archDir.normalized,on);
                laim=V.Slerp(laim,F,v);
                lpole=V.Lerp(lpole,elbowOut,v);
            }
            grip=.23f+.44f*e;fold=.17f;sign=e;
            look=s.origin+face*V.Lerp(new V(-1.147f,1.565f,1.45f),new V(.719f,1.67f,2.51f),k);
            if(s.key==2010){
                var protect=Q.Euler(lean);
                V at=U*.086f+protect*new V(0,.595f,.018f);
                // Keep each palm on its own side. The return route is outside and
                // forward of the shoulders, so the lead hand cannot cut through a sleeve.
                float inwards=Ease(21,33,t),release=Ease(76,94,t);
                V faceSide=at+protect*new V(.179f,.046f,.086f);
                V ear=at+protect*new V(-.179f,.035f,.019f);
                arm=V.Lerp(new V(.447f,.221f,.411f),faceSide,inwards)+new V(.078f,.05f,.119f)*Sin(PI*inwards);
                left=V.Lerp(salute,ear,inwards)-R*.047f*Sin(PI*inwards);
                float arc=4*release*(1-release);
                arm=V.Lerp(arm,new V(.262f,-.102f,.139f),release)+new V(.166f,.016f,.29f)*arc;
                left=V.Lerp(left,new V(-.261f,-.101f,.135f),release)+new V(-.166f,.016f,.29f)*arc;
                V handR=protect*(U-R*.36f-F*.119f),handL=protect*(U+R*.34f+F*.14f);
                dir=V.Slerp(F+.418f*R-.337f*U,handR,inwards);
                ldir=V.Slerp(raised,handL,inwards);
                V fallDir=V.Slerp(F,-U+F*.15f,Ease(.48f,1,release));
                float down=Ease(.02f,.48f,release);
                dir=V.Slerp(dir,fallDir,down);
                ldir=V.Slerp(ldir,fallDir,down);
                aim=V.Slerp(-U+.37f*F,protect*(-R),inwards);
                laim=V.Slerp(F,protect*R,inwards);
                pole=V.Lerp(R*.66f-U*.54f-F*.71f,protect*(F*.66f+R*.82f-U*.4f),inwards);
                lpole=V.Lerp(elbowOut,protect*(F*.59f-R*.8f-U*.46f),inwards);
                pole=V.Lerp(pole,R*.66f-U*.54f-F*.71f,Ease(.06f,.74f,release));
                lpole=V.Lerp(lpole,-R*.66f-U*.54f-F*.71f,Ease(.06f,.74f,release));
                grip*=1-j*.77f;fold*=1-j*.65f;
                focus*=1-j*.918f;
                look-=U*.71f*b;
            }break;}
        case 2011:{
            float turn=-121*(1-k);
            Q pivot=Q.Euler(0,turn,0);
            face=face*pivot;
            hip.y-=.511f*b;
            hip.x+=.103f*m.transfer*b;
            spin=new V(1*b,0,0);
            lean=new V(3+69*b,6*k-6*j,-4*b);
            l.x-=.06f*k;r.x+=.067f*k;
            r.z+=.093f*k;l.z-=.124f*k;
            arm=V.Lerp(arm,new V(.161f+.39f*m.transfer-hip.x,.091f-hip.y+.28f*(1-b),.581f+s.stepLength-.116f-hip.z),g);
            left=V.Lerp(left,new V(-.32f,.061f,.292f),g);
            dir=V.Slerp(dir,F+.12f*R,g);
            ldir=V.Slerp(ldir,F-.62f*U,g);
            aim=V.Slerp(aim,-U,g);laim=V.Slerp(laim,-U,g);
            grip=.21f-.118f*g;
            if(la<ra)la=0;else ra=0;
            V board=s.origin+Q.LookRotation(s.CastFace,U)*new V(.188f,.03f,.88f);
            look=V.Lerp(s.origin+face*(1.74f*F+1.33f*U),board,g);
            look=V.Lerp(look,s.origin+Q.LookRotation(s.CastFace,U)*new V(-1.71f,1.058f,-.49f),j);
            focus*=.76f-.43f*b;
            break;}
        }
        float weight=join.Weight(s,t,out LinkPose mode,out bool entering);
        if(entering&&s.key==2008){
            // Only a supine match cut can enter this take. Preserve the trunk on
            // the floor. Carry the arriving tension through feet, chin and fingers.
            float accent=weight*(mode==LinkPose.Run?1:mode==LinkPose.Sidestep?-.84f:mode==LinkPose.Guard?.44f:mode==LinkPose.Clinch?-.35f:0);
            r.z+=.088f*accent;
            l.z-=.079f*accent;
            r.x+=.047f*accent;
            spin.y+=4*accent;
            lean.y+=9*accent;
            arm.z+=.051f*accent;
            left.x+=.048f*accent;
            grip+=.081f*accent;
            weight=0;
        }
        Load(mode,weight,entering,ref hip,ref l,ref r,ref lean,ref spin,ref la,ref ra);
        Ground(ref hip,spin,l,r,la,ra);
        a.Body(s.origin,face,hip,lean,spin,look,focus,e-.26f*b,m.close,m.wind*s.clothMotion);
        float tuck=s.key==2008?1.48f*Gate(19,29,47,58,t):0;
        a.Foot(0,l,ly,heelL,la,0,tuck);a.Foot(1,r,ry,heelR,ra,0,tuck);
        a.SupportKnee(0);a.SupportKnee(1);
        a.Drape(m.wind*s.clothMotion,seated);
        GuardHands(mode,weight,entering,V.zero,ref arm,ref left,ref dir,ref ldir);
        a.Hand(1,hip+arm,dir,aim,pole,grip,sign,open);
        a.Hand(0,hip+left,ldir,laim,lpole,fold,0,open);
        if(s.key==2008)a.BraceFloor(-89*fl,(.82f*g+Gate(24,33,40,47,t)*2)*(1-Ease(42,47,t)),1-Ease(43,48,t));
        a.SettleCloth();
    }
}
public sealed partial class Spell {
    Transform hatch;
    partial void CommonProps();
    partial void CommonWork(float f,Cues m,Performer actor,Studio stage);
    Transform Board(Transform parent,string label,Material mat,V at,V size){
        var mesh=new Mesh{name=label,hideFlags=HideFlags.HideAndDontSave};
        w.made.Add(mesh);
        V[] points=new V[8];
        for(int i=0;i<8;i++)points[i]=V.Scale(size,new V((i&1)-.5f,((i>>1)&1)-.5f,((i>>2)&1)-.5f));
        mesh.vertices=points;
        mesh.triangles=new[]{0,2,3,0,3,1,4,5,7,4,7,6,0,1,5,0,5,4,2,6,7,2,7,3,0,4,6,0,6,2,1,3,7,1,7,5};
        mesh.RecalculateBounds();mesh.RecalculateNormals();
        return w.Put(parent,label,mesh,mat,at);
    }
    partial void LifeProps(){
        if(score.key>=2012){CommonProps();return;}
        if(score.key!=2011)return;
        var test=Node(weapon,"Sliding test hatch");
        test.SetPositionAndRotation(score.origin,Q.LookRotation(score.CastFace,U));
        Board(test,"Opening",w.Dye("151921"),new V(.176f,.004f,.852f),new V(.402f,.008f,.558f));
        hatch=Node(test,"Sliding lid");
        for(int i=0;i<3;i++)
            Board(hatch,"Board "+i,w.Dye(i==1?"9D653F":"855135"),new V((i-1)*.141f,.024f,0),new V(.139f,.029f,.582f));
        Board(hatch,"Handle",w.Dye("46382D"),new V(-.03f,.051f,-.122f),new V(.116f,.026f,.053f));
    }
    partial void LifeWork(float f,Cues m,Performer a,Studio stage){
        if(score.key>=2012){CommonWork(f,m,a,stage);return;}
        Anchor=a.Wrist[1];Hit=a.head.position;Tip=a.Point;Charge=0;
        if(score.key==2011&&hatch){
            hatch.localPosition=new V(.176f+.39f*m.transfer,0,.852f+score.stepLength-.116f);
            Hit=hatch.TransformPoint(new V(-.03f,.064f,-.122f));
        }
    }
}
}
