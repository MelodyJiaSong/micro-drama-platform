using UnityEngine;
using static C1.Workshop;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
public sealed partial class Performer {
    // Solve the rigid supports before the hanging panels. Decals and soft cloth
    // cannot support the body or lift a palm off the floor.
    readonly System.Collections.Generic.List<V> supportPoints=new System.Collections.Generic.List<V>();
    MeshFilter[] bodySurfaces;
    bool Flexible(Transform t){
        if(drape!=null)foreach(var part in drape)if(t==part.tr)return true;
        return false;
    }
    float FloorHeight(MeshFilter item){
        var mat=item.transform.localToWorldMatrix;
        item.sharedMesh.GetVertices(supportPoints);
        float h=100f;
        foreach(var pt in supportPoints)h=Min(h,mat.m10*pt.x+mat.m11*pt.y+mat.m12*pt.z+mat.m13);
        return h;
    }
    public void SettleCloth(){
        if(drape==null)return;
        foreach(var part in drape){
            var v=part.deformed;bool shifted=false;
            for(int k=0;k<v.Length;k++){
                V p=part.tr.TransformPoint(v[k]);
                float plane=.0025f+.0006f*part.kind;
                if(p.y>=plane)continue;
                V outwards=V.ProjectOnPlane(p-pelvis.position,U).normalized;
                p+=outwards*(plane-p.y)*.22f;
                p.y=plane;
                v[k]=part.tr.InverseTransformPoint(p);
                shifted=true;
            }
            if(!shifted)continue;
            part.mesh.vertices=v;
            part.mesh.RecalculateNormals();part.mesh.RecalculateBounds();
        }
    }
    // World-space minimum actually drawn vertex, per support group. Record both
    // hands, forearms, knees/legs, feet and the skirt separately.
    public string GroundReadout(){
        if(bodySurfaces==null)bodySurfaces=root.GetComponentsInChildren<MeshFilter>(true);
        var h=new float[10];for(int k=0;k<h.Length;k++)h[k]=100;
        foreach(var item in bodySurfaces){
            if(!item||!item.sharedMesh||item.name=="Contact"||!item.gameObject.activeInHierarchy)continue;
            var tr=item.transform;
            int id=Flexible(tr)?8:9;
            for(int j=0;j<2;j++){
                if(tr.IsChildOf(palms[j]))id=j;
                if(tr.IsChildOf(lowerArm[j]))id=2+j;
                if(tr.IsChildOf(lowerLeg[j])||tr.IsChildOf(upperLeg[j]))id=4+j;
                if(tr.IsChildOf(ankles[j]))id=6+j;
            }
            h[id]=Min(h[id],FloorHeight(item));
        }
        return string.Join("\t",System.Array.ConvertAll(h,q=>q.ToString("F6",System.Globalization.CultureInfo.InvariantCulture)));
    }
    // Rotate the back knee around its IK circle to respect the floor.
    public void SupportKnee(int j){
        V a=Hip[j],b=ankles[j].position,k=Knee[j];
        if(k.y>=.097f)return;
        V u=(b-a).normalized;
        V c=a+u*V.Dot(k-a,u),d=k-c;
        V up=V.ProjectOnPlane(U,u);
        if(up.sqrMagnitude<.001f)return;
        V across=V.Cross(u,up).normalized;
        if(V.Dot(across,d)<0)across=-across;
        float t=Clamp((.097f-c.y)/up.magnitude,-d.magnitude,d.magnitude);
        V p=c+t*up.normalized+across*Sqrt(Max(0,d.sqrMagnitude-t*t));
        V pole=(p-c).normalized;
        Span(upperLeg[j],a,p,pole);Span(lowerLeg[j],p,b,pole);
        Knee[j]=p;
    }
    readonly System.Collections.Generic.List<V> sole=new System.Collections.Generic.List<V>();
    // Maximise the height of a supporting plane below the rigid figure at the waist.
    Q Balance(V centre,float low){
        V along=V.ProjectOnPlane(head.position-pelvis.position,U).normalized;
        V across=V.Cross(U,along);
        if(along.sqrMagnitude<.2f)return Q.identity;
        sole.Clear();
        foreach(var item in bodySurfaces){
            if(!item||!item.sharedMesh||item.name=="Contact"||!item.gameObject.activeInHierarchy||Flexible(item.transform))continue;
            var mat=item.transform.localToWorldMatrix;
            item.sharedMesh.GetVertices(supportPoints);
            foreach(var p in supportPoints){
                V x=mat.MultiplyPoint3x4(p);
                if(x.y>low+.334f)continue;
                V v=x-centre;
                sole.Add(new V(V.Dot(v,across),x.y-low,V.Dot(v,along)-.05f));
            }
        }
        float ax=0,az=0,score=-100;
        for(float step=.064f;step>.00004f;step*=.5f){
            float sx=ax,sz=az;
            for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++){
                float x=sx+i*step,z=sz+j*step;
                if(Abs(x)>.162f||Abs(z)>.222f)continue;
                float h=10;
                foreach(var v in sole){
                    h=Min(h,x*v.x+z*v.z+v.y);
                    if(h<score)break;
                }
                if(h>score){score=h;ax=x;az=z;}
            }
        }
        return Q.FromToRotation(U+ax*across+az*along,U);
    }
    public void BraceFloor(float roll,float bank,float settle=0){
        if(Abs(roll)<.001f&&Abs(bank)<.001f)return;
        if(bodySurfaces==null)bodySurfaces=root.GetComponentsInChildren<MeshFilter>(true);
        V pivot=pelvis.position;
        Q q=root.rotation*Q.Euler(roll,0,bank)*Q.Inverse(root.rotation);
        root.rotation=q*root.rotation;
        root.position+=pivot-pelvis.position;
        float low=100f;
        foreach(var item in bodySurfaces){
            if(!item||!item.sharedMesh||item.name=="Contact"||!item.gameObject.activeInHierarchy||Flexible(item.transform))continue;
            low=Min(low,FloorHeight(item));
        }
        if(low>5f)throw new System.Exception("Support surface missing");
        if(settle>0){
            Q tilt=Q.Slerp(Q.identity,Balance(pivot,low),settle);
            root.rotation=tilt*root.rotation;
            root.position+=pivot-pelvis.position;
            q=tilt*q;
            low=100;
            foreach(var item in bodySurfaces){
                if(!item||!item.sharedMesh||item.name=="Contact"||!item.gameObject.activeInHierarchy||Flexible(item.transform))continue;
                low=Min(low,FloorHeight(item));
            }
        }
        root.position-=U*low;
        SettleCloth();
        V after=pelvis.position;
        V Follow(V p)=>after+q*(p-pivot);
        for(int i=0;i<2;i++){
            Shoulder[i]=Follow(Shoulder[i]);Elbow[i]=Follow(Elbow[i]);Wrist[i]=Follow(Wrist[i]);
            Hip[i]=Follow(Hip[i]);Knee[i]=Follow(Knee[i]);
            var sh=ankles[i].Find("Contact");Toggle(sh,false);
        }
        Point=Follow(Point);EyeLine=q*EyeLine;
    }
}
public partial class Casting {
    static partial void ActLife(Performer a,Score s,Cues m,float t,Transition join);
    static partial void OffDuty(Performer a,Score s,Cues m,float t,Transition join){
        if(s.key>=2008){ActLife(a,s,m,t,join);return;}
        V l=new V(-.143f,0,-.127f),r=new V(.136f,0,.146f);
        Q face=Q.LookRotation(s.CastFace,U);
        float bow=m.bow,stretch=m.send,brace=m.gather,turn=m.turn,drop=m.follow;
        float left=m.leftLift,right=m.rightLift,ly=-21,ry=6;
        float bend=0,twist=0;
        V hip=new V(0,.88f+.006f*m.breath,.022f+s.stepLength*m.travel);
        V spin=new V(0,-8,0),lean=new V(5,-5,1);
        V gaze=s.mark+U*1.47f;
        float focus=m.focus;
        V arm=new V(.207f,.152f,.323f),free=new V(-.224f,.171f,.266f);
        V d=F*.78f-U*.21f,other=F*.61f-U*.39f;
        float grip=.51f,spread=.28f;
        switch(s.key){
        case 2004:
            hip.y-=.044f*stretch+.313f*bow+.014f*drop;
            hip.x=-.021f-.097f*drop;
            spin=new V(0,-9+19*stretch+5*drop,-2*stretch);
            lean=new V(6-25*stretch+15*bow-5*drop,spin.y+7*stretch,5*stretch+5*drop);
            gaze-=U*(.43f*stretch+bow);focus*=1-.94f*drop;
            arm=V.Lerp(arm,new V(.113f,.325f,.383f),brace);
            free=V.Lerp(free,new V(-.061f,.32f,.281f),brace);
            arm+=new V(.068f,-.111f,-.136f)*stretch;
            free+=new V(-.118f,-.158f,-.103f)*stretch;
            var support=Ease(38,54,t);
            arm=V.Lerp(arm,new V(.261f,.253f,.537f),support);
            free=V.Lerp(free,new V(-.246f,.224f,.489f),support);
            float settle=Ease(62,76,t);
            arm=V.Lerp(arm,new V(.346f,.511f,.311f-.128f*settle),drop);
            free=V.Lerp(free,new V(-.287f,.255f,.309f-.116f*settle),drop);
            d=V.Slerp(F-.44f*U,U+.11f*R,drop);other=V.Slerp(F-.47f*U,-U-R*.38f,drop);
            grip=.58f-.49f*support;
            hip.y+=.048f*drop;
            l.z=Lerp(l.z,hip.z+.031f,drop);r.z=Lerp(r.z,hip.z-.037f,drop);
            ly-=23*drop;ry+=30*drop;
            bend=drop*91;twist=drop*-14;
            break;
        case 2005:
            lean=new V(6+10*brace+4*stretch,-8+16*stretch,3*brace);
            arm=V.Lerp(arm,new V(.245f,.039f,.17f),brace);
            arm=V.Lerp(arm,new V(.037f,.29f,.221f),stretch);
            free=V.Lerp(free,new V(-.091f,.238f,.286f),stretch);
            d=V.Slerp(-U+.36f*F,U-R*.44f,stretch);
            other=V.Slerp(F*.6f-U,R+U*.24f,stretch);
            gaze=V.Lerp(gaze,s.origin+face*(hip+new V(.18f,.12f,.48f)),Gate(8,25,43,63,t));
            focus*=.68f;grip=.26f+m.wrist*.61f;break;
        case 2006:
            // Three short backward steps with eyes still facing the enemy, followed by the low stumble.
            var path=new V(-.541f,0,-.841f)*s.stepLength;
            float low=Gate(31,45,51,66,t);
            hip=new V(.018f,.877f+.007f*m.breath-.071f*bow-.442f*low,.019f)+path*m.travel;
            spin=new V(0,-7-5*turn-8*low,turn*3);
            lean=new V(6+13*bow+67*low,-7-2*turn+9*stretch-6*low,-5*low);
            r+=path*(1.10f*m.rightStep)-F*(.235f*m.rightStep);
            l+=path*(.655f*m.leftStep)+F*(.368f*m.leftStep);
            l.x-=.029f*m.leftStep;r.x+=.03f*m.rightStep;
            ly=Lerp(ly-5*turn,-58f,m.leftStep);ry+=12*turn;
            // The last retreat plants the toe. Keep the toe and its yaw
            // constant while weight passes off the left palm.
            r+=new V(.066f,0,-.04f)*Gate(38,45,57,68,t);
            ry=Lerp(ry,4,Gate(38,44,57,66,t));
            arm=V.Lerp(new V(.254f,.219f+.063f*stretch,.23f+.144f*stretch),new V(.27f,.102f,-.117f),low);
            free=V.Lerp(new V(-.216f,.22f-.093f*stretch,.263f-.15f*stretch),new V(-.435f,.0522f-hip.y,.566f),low);
            free.x-=.072f*Sin(low*PI);
            // Arc clear of the ribs, allowing the elbow to open gradually
            // as the right arm travels from guard to the rear.
            arm.x+=.028f*Sin(low*PI);
            arm.y-=.011f*Sin(low*PI);
            if(low>0){
                // Lower the palm only after the advancing shoulder can support the reach.
                var joint=Q.Euler(lean)*new V(-.18f,.305f*1.163f,0)+U*.086f;
                V d0=joint-free;
                float dropLimit=Sqrt(Max(0,.593f*.593f-d0.x*d0.x-d0.z*d0.z));
                free.y=Max(free.y,joint.y-dropLimit);
            }
            // Follow the right forearm under the shoulder. Interpolating the
            // near-opposite guard and trailing vectors directly selected a
            // different arc whenever the animation changed sign.
            // Open the fingers away from the sash as the hand passes the hip.
            float sweep=Gate(28,39,52,69,t);
            float pitch=Lerp(-Atan(.72f*stretch),2.315f,sweep);
            float inward=.96f*Gate(27,34,39,45,t)+.98f*Gate(55,62,64,70,t)-.82f*Gate(30,36,39,46,t);
            d=(F*Cos(pitch)-U*Sin(pitch)-R*inward).normalized;
            other=V.Slerp(F-U*.61f*stretch,F+R*.1f,low);
            gaze=V.Lerp(s.mark+U*1.35f,s.origin+face*(hip+new V(-.1f,-.36f,1.0f)),low);
            grip=.45f-.414f*low;
            break;
        case 2007:
            spin.y=-8+14*turn;lean=new V(2+6*brace,21*turn+spin.y,2*turn);
            arm=V.Lerp(new V(.237f,-.073f,.079f),new V(.161f,.203f,.339f),brace);
            free=V.Lerp(new V(-.224f,-.085f,.025f),new V(-.227f,.162f,.254f),brace);
            d=V.Slerp(-U+.035f*F,F+.21f*U,brace);other=V.Slerp(-U,F,brace);
            gaze=s.origin+face*Q.Euler(0,78*turn,0)*F*2.4f+U*(1.389f+.16f*turn);
            grip=.19f+.39f*brace;break;
        }
        float amount=join.Weight(s,t,out LinkPose mode,out bool entering);
        if(s.key==2004&&!entering)amount=0;
        Load(mode,amount,entering,ref hip,ref l,ref r,ref lean,ref spin,ref left,ref right);
        Ground(ref hip,spin,l,r,left,right);
        a.Body(s.origin,face,hip,lean,spin,gaze,focus,stretch-.35f*drop,m.close,m.wind*s.clothMotion);
        // The leading knee opens out under load. The planted boot does not rotate
        // with the extra bend of the knee, leaving space for the bracing arm.
        float abduction=s.key==2006 ? Lerp(-3,-89,Gate(32,41,53,62,t))-ly : 0;
        if(s.key==2006)abduction*=Gate(29,36,55,64,t);
        a.Foot(0,l,ly,0,left,abduction);
        if(s.key==2006){
            float adjust=Gate(38,44,57,66,t);
            // Open the loaded thigh before the opposite boot comes back.
            // Both planted contact points and the foot angles stay unchanged.
            float clearance=Gate(46,57,57,64,t);
            a.Foot(1,r,ry,66*Gate(34,45,58,66,t),right,-11*adjust+18*clearance,.45f*adjust+.5f*clearance,true);
        }else a.Foot(1,r,ry,0,right);
        if(s.key==2006)a.SupportKnee(1);
        float retreat=s.key==2006 ? Gate(30,41,54,65,t) : 0;
        a.Drape(m.wind*s.clothMotion,0,retreat);
        GuardHands(mode,amount,entering,V.zero,ref arm,ref free,ref d,ref other);
        if(s.key==2007){
            float open=Ease(28,59,t);
            arm.x=Max(arm.x,.295f*open);
            free.x=Min(free.x,-.313f*open);
            arm.z+=.071f*open;free.z+=.061f*open;
        }
        var bendQ=Q.Euler(0,lean.y,0);
        float braceOut=s.key==2004?drop:0;
        var handPlane=s.key==2006 ? V.Slerp(bendQ*(R+.08f*F),-U,Gate(31,45,51,66,t)):bendQ*(R+.08f*F);
        V arc=R*.75f-U*.69f+F*(-.51f+.97f*braceOut);
        if(s.key==2006)arc=V.Lerp(arc,R*1.115f-U*.45f+F*.112f,Gate(26,34,61,70,t));
        V rightPole=bendQ*arc;
        if(s.key==2006) {
            // With weight on the other palm, leave air above the loaded leg.
            // Blend the two directions in the elbow plane to preserve reach.
            float open=Gate(34,46,54,67,t);
            arm+=open*(.075f*U+.128f*F);
            V shoulder=Q.Euler(lean)*new V(.18f,.305f*1.163f,0)+U*.086f;
            V line=(arm-shoulder).normalized;
            V a0=V.ProjectOnPlane(rightPole,line).normalized;
            V a1=V.ProjectOnPlane(.46f*R+U-.6f*F,line).normalized;
            rightPole=V.Lerp(a0,a1,open);
        }
        a.Hand(1,hip+arm,d,bendQ*(-R+.08f*F),rightPole,grip,0,spread);
        V outside=bendQ*(-R*.75f-U*.65f+F*(-.48f+.89f*braceOut));
        a.Hand(0,hip+free,other,handPlane,V.Lerp(outside,-1.42f*R+.113f*F-.06f*U,retreat),grip*.84f,0,spread);
        if(s.key==2006)a.SettleCloth();
        if(s.key==2004){
            a.head.localRotation*=Q.Euler(2,-52*drop,0);
            a.BraceFloor(bend,twist,Ease(57,63,t));
        }
    }
}
public sealed partial class Spell {
    Transform herb;
    partial void LifeProps();
    partial void LifeWork(float f,Cues cues,Performer actor,Studio stage);
    partial void OtherProps(){
        if(score.key>=2008){LifeProps();return;}
        if(score.key==2005){
            herb=Node(weapon,"A pinch of leaves");
            for(int j=0;j<4;j++){
                var leaf=w.Ball(herb,"Leaf",w.Dye(j%2==0?"556331":"899152"),new V((j-1.5f)*.015f,.022f,.003f*(j%2)),new V(.012f,.045f,.005f));
                leaf.localRotation=Q.Euler(19,0,25-j*16);
            }
            w.Ball(herb,"Binding",w.Dye("966E3E"),-U*.011f,new V(.024f,.009f,.014f));
        }
    }
    partial void OtherWork(float f,Cues m,Performer a,Studio stage){
        if(score.key>=2008){LifeWork(f,m,a,stage);return;}
        Anchor=a.Wrist[1];Hit=a.torso.TransformPoint(new V(.046f,.21f,.137f));
        Tip=a.Point;Charge=m.bloom;
        if(herb){
            herb.SetPositionAndRotation(Casting.Grip(a),a.palms[1].rotation);
            herb.localScale=V.one*Gate(20,26,56,67,f);
            Toggle(herb,herb.localScale.x>.002f);
        }
        Light(Hit,Charge*.35f,Anchor,.1f*Charge,"E4DDC9",stage.pass==Version.Composite&&stage.showLight);
    }
}
}
