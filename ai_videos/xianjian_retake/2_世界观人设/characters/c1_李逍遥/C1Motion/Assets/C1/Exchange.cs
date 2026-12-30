using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
public partial class Casting {
    // Keep the thumb on the blade side of the grip. No parenting to a world-space sword.
    static void SwordArm(Performer a,V wrist,V axis){
        axis.Normalize();
        var normal=V.ProjectOnPlane(-R,axis).normalized;
        a.Hand(1,wrist,V.Cross(normal,-axis),normal,R*.86f-U*.67f-F*.21f,.97f,0);
    }
    public static V Grip(Performer a)=>a.palms[1].TransformPoint(new V(0,.059f,.031f));
    public static V Edge(Performer a)=>-a.palms[1].right;
    static partial void CustomPose(Performer actor,Score s,Cues m,float t,Transition join,ref bool handled){
        if(s.key<2000)return;
        handled=true;
        if(s.key>2003){OffDuty(actor,s,m,t,join);return;}
        Q face=Q.LookRotation(s.CastFace,U);
        bool slash=s.key==2001,ward=s.key==2002;
        float cut=m.send,load=m.gather,recoil=slash?0:m.reaction,lag=m.follow;
        V l=new V(-.149f,0,-.211f+m.leftStep*s.stepLength*(slash?.79f:-1));
        V r=new V(.143f,0,.208f+m.rightStep*s.stepLength);
        float bias=s.stepLength*m.travel;
        V hip=new V(.021f+.024f*load,.871f+.006f*m.breath-.061f*load-.053f*recoil-(slash?.056f*cut:0),.022f+bias);
        V spin=new V(0,slash?-12+22*load-15*cut-21*lag:-13-6*load+16*recoil,-2*load);
        V lean=new V(7+load*6+(slash?8*cut:0)-26*recoil,spin.y+(slash?14*load-9*cut-12*lag:8*recoil),3*load-5*recoil);
        float lw=m.leftLift,rw=m.rightLift;
        float amount=join.Weight(s,t,out LinkPose mode,out bool entering);
        Load(mode,amount,entering,ref hip,ref l,ref r,ref lean,ref spin,ref lw,ref rw);
        Ground(ref hip,spin,l,r,lw,rw);
        actor.Body(s.origin,face,hip,lean,spin,s.mark+U*(1.465f-.174f*recoil),m.focus,lag-recoil,
            Gate(s.impact+.6f,s.impact+2,s.impact+3,s.impact+6,t)*(slash?.12f:.93f),m.wind*s.clothMotion);
        actor.Foot(0,l,-33+(slash?14*m.leftStep:0),0,lw);
        actor.Foot(1,r,6-5*load,0,rw);
        actor.Drape(m.wind*s.clothMotion);
        V h=new V(.198f,.234f,.367f);
        V axis=new V(.265f,.89f,.50f);
        V left=new V(-.195f,.23f,.258f);
        if(slash){
            h=V.Lerp(h,new V(.484f,.524f,.144f),load);
            axis=V.Slerp(axis,new V(.87f,.51f,-.15f),load);
            h=V.Lerp(h,new V(.11f,.364f,.584f),cut);
            axis=V.Slerp(axis,new V(-.156f,-.037f,.987f),cut);
            // The last few degrees clear the receiving shoulder on the near side, without a second blow.
            h+=new V(-.21f,-.107f,-.064f)*lag;
            axis=V.Slerp(axis,new V(-.74f,-.352f,.574f),lag);
            left=V.Lerp(left,new V(-.136f,.389f,.481f),load);
            left=V.Lerp(left,new V(-.42f,.21f,-.152f),cut*.91f);
        }else{
            var high=ward?new V(.072f,.352f,.431f):new V(.14f,.297f,.398f);
            h=V.Lerp(h,high,load)+new V(.124f,-.117f,-.214f)*recoil;
            axis=V.Slerp(axis,ward?new V(-.495f,.712f,.42f):new V(.227f,.894f,.38f),load);
            axis=V.Slerp(axis,new V(.71f,.34f,.59f),recoil*.72f);
            left=V.Lerp(left,new V(-.123f,.328f,.342f),load);
            left+=new V(-.19f,.053f,-.16f)*recoil;
        }
        if(amount>0){
            var assist=F;
            GuardHands(mode,amount,entering,V.zero,ref h,ref left,ref axis,ref assist);
            // Jogging with a blade needs a neutral high carry, not an empty hand swinging past the thigh.
            if(mode==LinkPose.Run){
                h=V.Lerp(h,new V(.271f,.26f,.257f),amount);
                axis=V.Slerp(axis,new V(.18f,.84f,.49f),amount);
            }
        }
        SwordArm(actor,hip+h,axis);
        actor.Hand(0,hip+left,F*.58f+U*.74f,R,-R*.79f-U*.61f-F*.34f,.52f+.19f*load,0,.04f);
    }
    static partial void OffDuty(Performer a,Score s,Cues m,float t,Transition join);

    // The other actor is a spacing double. Solve the lunge locally, with the target's root still at its mark.
    public static void Receive(PracticeTarget q,Score s,Cues m,float t,V guard){
        bool duel=s.key==2002;
        var a=q.rig;
        float l=m.send, back=Ease(s.impact+1,s.impact+15,t),enter=Ease(s.impact-12,s.impact,t);
        float reach=enter*(1-back);
        var rot=Q.LookRotation(-s.CastFace,U);
        var p=new V(.008f,.861f-.124f*l,.023f+(duel?.38f:.796f)*l);
        var stop=new V(0,-24*l-4,0);
        // The back leg releases after toe-off. The loaded foot does not slide during contact.
        float step=Ease(s.impact-26,s.impact-7,t)*(1-Ease(s.impact+11,s.impact+28,t));
        float follow=Ease(s.impact-17,s.impact-3,t)*(1-Ease(s.impact+5,s.impact+18,t));
        if(!duel){
            step=Ease(12,31,t)*(1-Ease(60,73,t));
            follow=Ease(21,35,t)*(1-Ease(58,69,t));
        }
        var front=new V(.14f,0,.204f+step*(duel?.563f:.912f));
        var rear=new V(-.126f,0,-.181f+follow*(duel?.089f:.438f));
        float rAir=Sin(PI*step)*.124f, lAir=Sin(PI*follow)*.05f;
        Ground(ref p,stop,rear,front,lAir,rAir);
        q.root.SetPositionAndRotation(V.zero,Q.identity);
        a.Body(V.zero,Q.identity,p,new V(8+14*l,-12-27*l,-4*l),stop,F*2.4f+U*1.301f,.87f,0,0,l*.6f);
        a.Foot(0,rear,-28,0,lAir);a.Foot(1,front,8,0,rAir);a.Drape(l*.51f);
        if(!duel){
            // The enemy drinks first, moves the jar clear and expels a short white spray.
            float drink=Gate(10,25,29,36,t),sweep=Gate(29,38,53,71,t);
            a.head.localRotation*=Q.Euler(-25f*drink+7f*sweep,0,0);
            var faceCover=a.head.Find("Lower face cloth");
            if(faceCover!=null) Toggle(faceCover,false);
            V jaw=a.head.TransformPoint(new V(0,-.061f,.121f));
            V goal=jaw+new V(.071f,.061f,.072f);
            V wrist=V.Lerp(p+new V(.237f,.26f,.317f),goal,drink);
            wrist=V.Lerp(wrist,p+new V(.485f,.433f,-.139f),sweep);
            V e=V.Slerp(U+F*.29f,jaw-wrist,drink);
            V axis=V.Slerp(e,U*.62f-R*.21f-F*.31f,sweep);
            SwordArm(a,wrist,axis);
            if(drink>0)SwordArm(a,wrist+(goal-Grip(a))*(drink*(1-sweep)),axis);
            a.Hand(0,p+new V(-.26f-.086f*l,.305f-.07f*l,.343f-.35f*l),F+U*.47f,R,-R-U-F*.2f,.72f,0);
            q.root.SetPositionAndRotation(s.mark,rot);
            q.root.localScale=V.one;
            return;
        }
        V right=p+V.Lerp(new V(.224f,.29f,.36f),new V(.366f,.58f,.33f),l);
        right=V.Lerp(right,p+new V(.059f,.401f,.611f),reach);
        V dir=V.Slerp(new V(.28f,.85f,.4f),new V(.35f,.85f,-.31f),l);
        V around=Q.Inverse(rot)*(guard-s.mark);
        // Aim the contact plane with the distal end. Rotate clear while retracting, never turn a miss into a second attack.
        V line=(around-right).normalized;
        dir=V.Slerp(dir,line,reach);
        for(int j=0;j<2;j++){
            var normal=V.ProjectOnPlane(-R,dir).normalized;
            var grip=right+V.Cross(normal,-dir.normalized)*.059f+normal*.031f;
            dir=V.Slerp(dir,(around-grip).normalized,reach);
        }
        SwordArm(a,right,dir);
        a.Hand(0,p+new V(-.24f-.095f*l,.31f-.06f*l,.29f-.38f*l),F+U*.6f,R,-R-U-F*.26f,.73f,0);
        q.root.SetPositionAndRotation(s.mark,rot);
        q.root.localScale=V.one;
    }
}
public sealed partial class Spell {
    Blade fieldSword,otherSteel;
    Transform jar;
    Transform[] spray;
    public V Mouth{get;private set;}
    public V Front{get;private set;}
    void PropsInit(){
        if(score.key>2003){OtherProps();return;}
        fieldSword=new Blade(w,weapon,"Right • practice sword",1);
        if(score.key==2002)otherSteel=new Blade(w,weapon,"Partner • practice sword",1);
        if(score.key==2003){
            jar=Node(weapon,"Red clay flask • held away from the recipient");
            w.Shape(jar,"Glazed belly",w.Dye("913A20"),S(-.183f,.008f),S(-.178f,.065f),S(-.113f,.099f),S(-.044f,.093f),S(-.009f,.041f),S(.08f,.03f),S(.09f,.036f));
            w.Shape(jar,"Rim",w.Dye("632210"),S(.085f,.041f),S(.103f,.041f),S(.104f,.03f));
            w.Shape(jar,"Dark opening",w.Dye("35120C"),S(.091f,.029f),S(.092f,.001f));
            spray=new Transform[78];
            for(int j=0;j<spray.Length;j++)
                spray[j]=w.Ball(core,"Breath • particle "+j,w.Dye(j%2==0?"F2FCFF":"BDD7ED",2),V.zero,V.one);
        }
        w.Ball(guide,"Witness plane",w.Dye("EAAD46",2),V.zero,V.one*.026f);
    }
    partial void OtherProps();
    partial void OtherWork(float f,Cues cues,Performer actor,Studio stage);
    static void Fit(Blade b,Performer a,float scale){
        V grip=Casting.Grip(a),axis=Casting.Edge(a);
        b.Aim(grip+axis*(.442f*scale),axis,a.palms[1].forward,scale);
    }
    void PropsAct(float f,Cues m,Performer a,Studio stage){
        if(score.key>2003){OtherWork(f,m,a,stage);return;}
        Fit(fieldSword,a,score.bladeScale);
        var q=stage.targets[0];
        Anchor=fieldSword.hilt.position;
        Tip=fieldSword.point.position;
        Hit=q.contact;
        if(score.key==2001){
            q.Answer(stage.pass==Version.Composite?.57f*Gate(38,39,41,43,f):0);
        }else{
            Hit=score.key==2002?Vector3.Lerp(Anchor,Tip,.335f):a.torso.TransformPoint(new V(-.056f,.163f,.151f));
            Casting.Receive(q,score,m,f,Hit);
            if(otherSteel!=null){
                Fit(otherSteel,q.rig,.82f);
                Toggle(otherSteel.root,stage.showTarget);
            }else{
                Mouth=q.rig.head.TransformPoint(new V(0,-.061f,.123f));
                float drink=Gate(10,25,29,36,f);
                V handle=Casting.Grip(q.rig);
                V axis=V.Slerp(Casting.Edge(q.rig),(Mouth-handle).normalized,drink);
                jar.SetPositionAndRotation(handle,Q.LookRotation(V.ProjectOnPlane(q.rig.palms[1].forward,axis).normalized,axis));
                Toggle(jar,stage.showTarget);
                V target=V.Lerp(a.Wrist[0],Hit,.26f);
                V attack=(target-Mouth).normalized;
                V across=V.Cross(attack,U).normalized;
                Hit=target-attack*.049f;
                float time=Clamp01((f-score.impact+3.0f)/3f);
                Front=V.Lerp(Mouth,Hit,time);
                float strength=Gate(34,36,47,53,f);
                for(int j=0;j<spray.Length;j++){
                    var drop=spray[j];
                    float d=Repeat(j*.618034f+(f-score.impact)*.202f,1f);
                    bool flying=stage.showTarget && strength>0 && d<=time && d>=Clamp01((f-48)/5f);
                    Toggle(drop,flying);
                    if(!flying)continue;
                    float theta=j*2.3999632f;
                    float radius=(.006f+d*.075f)*(.17f+.83f*Repeat(j*.413f,1));
                    V offset=(across*Cos(theta)+U*Sin(theta))*radius+U*(.065f*d*(1-d));
                    drop.SetPositionAndRotation(V.Lerp(Mouth,Hit,d)+offset,Q.LookRotation(attack,U));
                    drop.localScale=new V(.006f,.006f,.011f+.014f*(j%3))*strength;
                }
            }
        }
        Charge=m.send;guide.GetChild(0).position=Hit;
    }
}
}
