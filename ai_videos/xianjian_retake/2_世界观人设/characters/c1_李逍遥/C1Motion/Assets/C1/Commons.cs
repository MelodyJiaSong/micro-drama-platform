using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
public partial class Casting {
    public const float Tread=.389f, Riser=.142f, First=-1.5f*Tread;
    public static float Level(bool up,float i)=>(up?i:3-i)*Riser;
    // A single swing at a time. Lift clears the loaded tread first, then the
    // sole travels between planted centres. Last swing closes the trailing foot.
    static V WalkStep(bool isRight,bool up,float phase,out float lift){
        int step=Min(3,FloorToInt(phase));
        bool active=(step%2==0)==isRight;
        float u=Clamp01(phase-step);
        int from=Max(0,step-1),to=Min(3,step+1);
        float side=isRight?1:-1;
        float level=Level(up,step),run=step;lift=0;
        if(active){
            float lateral=up?Ease(.25f,.892f,u):Ease(.103f,.735f,u);
            float y0=Level(up,from),y1=Level(up,to),apex=Max(y0,y1)+.069f;
            float on=up?.46f:.27f,off=up?.784f:.51f;
            float y=Lerp(y0,apex,Ease(0,on,u));
            y=Lerp(y,y1,Ease(off,1,u));
            run=Lerp(from,to,lateral);
            level=Lerp(y0,y1,lateral);
            lift=Max(0,y-level);
        }
        return new V(.119f*side,level,First+Tread*run-.064f+side*.012f);
    }
    // The three changes of facing are deliberate pivots. Each short
    // footfall has a different instant of support and its own sole lift.
    static V PivotSole(bool right,float t,float k,out float angle,out float lift){
        bool outward=t>=63&&t<109;
        float phase=4*(outward?1-k:k);
        int step=Min(3,FloorToInt(phase));
        bool active=(step%2==0)==(outward?right:!right);
        float u=phase-step;
        float sector=active?Lerp(Max(0,step-1),Min(3,step+1),Ease(.063f,.938f,u)):step;
        float yaw=42*(outward?sector:3-sector);
        lift=active?.058f*Sin(PI*u):0;
        angle=yaw+(right?6:-6);
        return Q.Euler(0,yaw,0)*new V(right?.141f:-.141f,0,right?.024f:-.024f);
    }
    public static V Placed(Score s)=>new V(.015f,.799f,.736f+s.stepLength-.132f);
    static partial void Extended(Performer a,Score s,Cues m,float t,Transition join);
    static partial void Commons(Performer a,Score s,Cues m,float t,Transition join){
        if(s.key>2018){Extended(a,s,m,t,join);return;}
        float b=m.bow,g=m.gather,e=m.send,k=m.turn,j=m.reaction;
        V l=new V(-.115f,0,-.091f),r=new V(.112f,0,.091f);
        float la=m.leftLift,ra=m.rightLift,ly=-9,ry=7;
        Q face=Q.LookRotation(s.CastFace,U);
        float breathe=m.breath;
        V hip=new V(.007f,.894f-.029f*b+.006f*breathe,s.stepLength*m.travel);
        V spin=new V(0,-4,0),lean=new V(3+6*b,-3,-1.5f);
        V arm=new V(.262f,-.091f,.122f),left=new V(-.26f,-.085f,.13f);
        V dir=-U+F*.15f,ldir=-U+F*.114f;
        V aim=-R,laim=R;
        V pole=R*.761f-U*.512f-F*.604f,lpole=-R*.716f-U*.571f-F*.63f;
        float grip=.206f,open=.206f,fold=.261f;
        V look=s.origin+face*new V(0,1.55f,1.81f);
        float focus=m.focus;
        bool steps=s.key==2013||s.key==2014;
        bool load=s.key==2014 || s.key==2015;
        switch(s.key){
        case 2012:{
            // Keep the nearer foot planted as the shoulders open to the stairwell.
            float p=Ease(41,54,t),q=Ease(54,67,t);
            l+=new V(-.049f,0,.116f)*p;
            r+=new V(.029f,0,-.163f)*q;
            ly-=57*p;ry-=53*q;
            hip.x+=.04f*Sin(2*PI*p)-.039f*Sin(q*PI);
            hip.z-=.038f*k;
            spin=new V(0,-44*k,2*b);lean=new V(4+8*b,-63*k-8*e,-5*g);
            look=s.origin+face*Q.Euler(0,-75*k-14*e,0)*new V(.093f,1.52f-.23f*b,1.472f);
            Q body=Q.Euler(0,lean.y,0);
            arm=body*V.Lerp(arm,new V(.156f,.146f,.287f),g);
            left=body*V.Lerp(left,new V(-.177f,.098f,.21f),g);
            dir=body*V.Slerp(dir,-R+F*.32f,g);ldir=body*V.Slerp(ldir,F+.47f*R,g);
            aim=body*V.Slerp(aim,U,g);laim=body*laim;
            pole=body*pole;lpole=body*lpole;
            grip=.249f+.17f*g;
            break;}
        case 2013:case 2014:{
            bool up=s.key==2014;
            float phase=Clamp(m.travel,0,4);
            l=WalkStep(false,up,phase,out la);r=WalkStep(true,up,phase,out ra);
            float sweep=Sin(PI*phase)*Gate(0,.15f,3.86f,4,phase);
            float point=Clamp(phase-.5f,0,3);
            float lift=Level(up,point);
            hip=new V(-.058f*sweep,.867f+lift+.008f*breathe-.024f*b-.014f*Cos(2*PI*phase),
                            First+Tread*point-.02f+(s.stepLength-.132f)*.8f+.023f*b);
            ly=-3;ry=3;
            spin=new V(0,-6*sweep-9*k,1.24f*sweep);
            lean=new V((up?7:3)+b*7,8*sweep-21*k,2*sweep);
            look=s.origin+face*(hip+Q.Euler(0,-63*k,0)*new V(.1f,Lerp(.54f,-.76f,g),1.33f));
            focus=.62f*m.focus;
            if(!up){
                float stride=Sin(PI*(phase-.43f))*Gate(0,.53f,3.44f,4,phase);
                arm.z+=.24f*stride;
                left.z-=.234f*stride;
                arm.y+=.109f*Abs(stride);left.y+=.118f*Abs(stride);
                dir+=F*.72f*stride;ldir-=F*.753f*stride;
                arm=Q.Euler(0,-22*k,0)*arm;left=Q.Euler(0,-22*k,0)*left;
            }
            break;}
        case 2015:
            spin=new V(0,3*k,0);
            hip.y-=.104f*b;
            hip.z-=.029f*b;
            lean=new V(4+32*b,8*k-2*g,1*b);
            look=s.origin+face*V.Lerp(new V(.19f,1.27f,1.12f),new V(.03f,.798f,.69f),g);
            look=V.Lerp(look,s.origin+face*new V(.81f,1.555f,1.31f),k);
            focus=m.focus*(1-.46f*b);
            break;
        case 2016:{
            float give=m.transfer;
            spin=new V(0,6*e,-1.3f*j);
            lean=new V(3+15*b,9*e-7*j,4*g-3*give);
            look=s.origin+face*new V(.04f,Lerp(.741f,1.581f,k)-.138f*j,.95f);
            arm=V.Lerp(arm,new V(.157f,.136f,.377f),g);
            arm=V.Lerp(arm,new V(.184f,.141f+.067f*k+.071f*j,.511f+.078f*b),e);
            left=V.Lerp(left,new V(-.145f,.162f,.226f),g);
            left=V.Lerp(left,new V(-.227f,.24f,.419f),.82f*j);
            dir=V.Slerp(dir,F-.24f*R+.128f*U,Max(e,g*.821f));
            ldir=V.Slerp(ldir,F+.571f*R+.18f*U,Max(g,j));
            aim=V.Slerp(aim,U,e*(1-j*.853f));
            laim=V.Slerp(laim,U,.59f*g);
            grip=.104f+.38f*g*(1-give);
            open=.1f+.382f*give;
            break;}
        case 2017:{
            // First he turns to the promise, dismisses it, faces away again.
            // No reach for the man as he leaves. Only then does he look back.
            float off=1-Clamp01(k),sweep=m.transfer;
            float search=Ease(121,143,t);
            l=PivotSole(false,t,k,out ly,out la);r=PivotSole(true,t,k,out ry,out ra);
            float yaw=146*off+5*e-7*sweep;
            spin=new V(0,126*off,2*b);
            lean=new V(2+13*b,yaw,-2*e);
            look=s.origin+face*Q.Euler(0,163*off+8*search+5*e,0)*new V(.031f,1.58f-.218f*j,1.55f);
            Q body=Q.Euler(0,yaw,0);
            arm=body*V.Lerp(arm,new V(.13f+.242f*sweep,.315f,.355f-.062f*sweep),e);
            left=body*V.Lerp(left,new V(-.18f,.117f,.234f),g);
            dir=body*V.Slerp(dir,U+F*.24f+R*(sweep-.5f),e);
            ldir=body*V.Slerp(ldir,F+.619f*R+.215f*U,g);
            aim=body*V.Slerp(aim,F,e);laim=body*laim;
            pole=body*pole;lpole=body*lpole;
            open=.28f+.363f*e;grip=.28f-.23f*e;
            break;}
        case 2018:{
            float away=1-m.transfer;
            hip.x+=Lerp(-.056f,.038f,g);
            spin=new V(0,4*e+36*away,-2+2*g);
            lean=new V(4+4.2f*b,9*k+4*e+74*away,2.8f*g-2.1f*b);
            look=s.origin+face*Q.Euler(0,91*away,0)*new V(k*1.11f,1.49f+.095f*e-.51f*b,1.098f);
            arm=V.Lerp(arm,new V(.244f,.105f,.244f),g);
            left.x-=.012f*b;left.y+=.043f*g;
            dir=V.Slerp(dir,F+.156f*U-.385f*R,e);
            Q body=Q.Euler(0,72*away,0);
            arm=body*arm;left=body*left;
            dir=body*dir;ldir=body*ldir;aim=body*aim;laim=body*laim;
            pole=body*pole;lpole=body*lpole;
            grip=.36f-.269f*g;fold=.35f-.155f*g;
            break;}
        }
        float weight=join.Weight(s,t,out LinkPose mode,out bool entering);
        if(s.key==2017&&entering){
            // Match the incoming pose to the opening direction before blending.
            Q start=Q.Euler(0,126,0);
            Q undo=Q.Inverse(start);
            hip=undo*hip;l=undo*l;r=undo*r;
            spin.y-=126;lean.y-=126;
            Load(mode,weight,true,ref hip,ref l,ref r,ref lean,ref spin,ref la,ref ra);
            hip=start*hip;l=start*l;r=start*r;
            spin.y+=126;lean.y+=126;
        }else if(steps){
            float platform=entering?l.y:r.y;
            // Transitions are made on a landing. In flight the timing curves own the feet.
            if(m.travel>.001f&&m.travel<3.999f)weight=0;
            hip.y-=platform;l.y-=platform;r.y-=platform;
            Load(mode,weight,entering,ref hip,ref l,ref r,ref lean,ref spin,ref la,ref ra);
            hip.y+=platform;l.y+=platform;r.y+=platform;
        }else Load(mode,weight,entering,ref hip,ref l,ref r,ref lean,ref spin,ref la,ref ra);
        Ground(ref hip,spin,l,r,la+l.y,ra+r.y);
        a.Body(s.origin,face,hip,lean,spin,look,focus,.49f*e-.26f*b+.1f*breathe,m.close,m.wind*s.clothMotion);
        a.Foot(0,l,ly,0,la);a.Foot(1,r,ry,0,ra);
        if(steps){
            for(int j0=0;j0<2;j0++){
                var ankle=a.ankles[j0];
                var shadow=ankle.Find("Contact");
                V pos=shadow.position;pos.y=(j0==0?l.y:r.y)+.0028f;
                shadow.position=pos;
            }
        }
        a.Drape(m.wind*s.clothMotion);
        if(load){
            float put=s.key==2015?e:0;
            float clear=s.key==2015?m.transfer:0;
            V carry=new V(.011f,.20f-.023f*b,.461f+.021f*g);
            V tray=V.Lerp(carry,Placed(s)-hip,put);
            V lower=tray+U*.04f-F*.118f;
            float widen=.116f*Ease(.02f,.48f,clear);
            float back=.218f*Ease(.278f,.908f,clear);
            V hand=lower+new V(0,.04f*clear,-back);
            arm=V.Lerp(hand+R*(.26f+widen),arm,Ease(.52f,1,clear));
            left=V.Lerp(hand-R*(.26f+widen),left,Ease(.52f,1,clear));
            float release=Ease(.48f,1,clear);
            dir=V.Slerp(F-.112f*R,dir,release);ldir=V.Slerp(F+.112f*R,ldir,release);
            aim=V.Slerp(U,aim,release);laim=V.Slerp(U,laim,release);
            pole=R*.828f-U*.95f-F*.577f;lpole=-R*.82f-U*.922f-F*.559f;
            grip=fold=.173f-.104f*clear;
            if(clear>.5f)GuardHands(mode,weight,entering,V.zero,ref arm,ref left,ref dir,ref ldir);
        }else if(s.key==2017&&entering){
            Q start=Q.Euler(0,126,0);
            Q undo=Q.Inverse(start);
            arm=undo*arm;left=undo*left;dir=undo*dir;ldir=undo*ldir;
            GuardHands(mode,weight,true,V.zero,ref arm,ref left,ref dir,ref ldir);
            arm=start*arm;left=start*left;dir=start*dir;ldir=start*ldir;
        }else GuardHands(mode,weight,entering,V.zero,ref arm,ref left,ref dir,ref ldir);
        a.Hand(1,hip+arm,dir,aim,pole,grip,0,open);
        a.Hand(0,hip+left,ldir,laim,lpole,fold,0,open);
    }
}
public sealed partial class Spell {
    Transform platter,commonSpace;
    public V CueOne,CueTwo;
    partial void LaterProps();
    partial void LaterWork(float f,Cues m,Performer actor,Studio stage);
    void Timber(Transform parent,string label,Material paint,V pos,V size){
        var shelf=Board(parent,label,paint,pos,size);
        var box=shelf.gameObject.AddComponent<BoxCollider>();
        box.center=V.zero;box.size=size;
    }
    partial void CommonProps(){
        if(score.key>2018){LaterProps();return;}
        commonSpace=Node(weapon,"Inn • rehearsal reference");
        commonSpace.SetPositionAndRotation(score.origin,Q.LookRotation(score.CastFace,U));
        if(score.key==2013||score.key==2014){
            bool climb=score.key==2014;
            var oak=w.Dye("704731");var edge=w.Dye("996044");var grey=w.Dye("565E62");
            for(int i=0;i<=3;i++){
                float top=Casting.Level(climb,i);
                float length=Casting.Tread+(i==0||i==3?.494f:0);
                float pos=Casting.First+Casting.Tread*i+(i==0?-.247f:i==3?.247f:0);
                Timber(commonSpace,"Tread "+i,top<.001f?grey:oak,new V(0,top*.5f-.022f,pos),new V(1.18f,top+.044f,length));
                if(top>.001f)Board(commonSpace,"Oak nosing "+i,edge,new V(0,top-.015f,pos+(climb?-1:1)*(length*.5f+.002f)),new V(1.184f,.031f,.009f));
            }
        }
        if(score.key==2015){
            var wood=w.Dye("744028");
            Timber(commonSpace,"Table plane",wood,new V(0,.757f,.957f),new V(1.297f,.084f,.791f));
            for(int i=0;i<4;i++)Timber(commonSpace,"Leg "+i,wood,
                new V((i%2==0?-1:1)*.528f,.3575f,.962f+(i<2?-.289f:.289f)),new V(.067f,.715f,.067f));
        }
        if(score.key==2014 || score.key==2015){
            platter=Node(commonSpace,"Platter");
            var red=w.Dye("923C21");var rim=w.Dye("AD673C");var white=w.Dye("DFDFCD");
            Board(platter,"Base",red,new V(0,.012f,0),new V(.432f,.024f,.313f));
            for(int i=-1;i<=1;i+=2){
                Board(platter,"Side",red,new V(.209f*i,.048f,0),new V(.016f,.052f,.31f));
                Board(platter,"Rim",rim,new V(0,.049f,.148f*i),new V(.426f,.052f,.018f));
                Board(platter,"Handle",rim,new V(.252f*i,.077f,-.015f),new V(.091f,.022f,.085f));
            }
            var tea=w.Dye("597776");
            var bottle=w.Shape(platter,"Stoneware flask",tea,S(.024f,.036f),S(.062f,.061f),S(.129f,.057f),S(.181f,.018f),S(.212f,.018f),S(.221f,.025f));
            bottle.localPosition=new V(-.113f,0,.035f);
            for(int k=0;k<2;k++){
                var bowl=w.Shape(platter,"Rice bowl",white,S(.024f,.031f),S(.035f,.036f),S(.077f,.063f),S(.091f,.068f));
                bowl.localPosition=new V(.022f+.111f*k,0,-.061f+.119f*k);
                w.Ball(bowl,"Food",w.Dye(k==0?"DCC392":"9A5C34"),new V(0,.087f,0),new V(.063f,.014f,.062f));
            }
        }
    }
    partial void CommonWork(float f,Cues m,Performer a,Studio stage){
        if(score.key>2018){LaterWork(f,m,a,stage);return;}
        Anchor=a.Wrist[1];Tip=a.Point;Hit=a.head.position;Charge=0;
        CueOne=a.ankles[0].position;CueTwo=a.ankles[1].position;
        if(platter){
            V centre=(a.Wrist[1]+a.Wrist[0])*.5f;
            V bottom=centre+commonSpace.forward*.118f-U*.04f;
            if(score.key==2015 && m.send>=.99999f)bottom=commonSpace.TransformPoint(Casting.Placed(score));
            platter.position=bottom;
            CueOne=platter.TransformPoint(new V(-.252f,.066f,-.015f));
            CueTwo=platter.TransformPoint(new V(.252f,.066f,-.015f));
            Hit=bottom;
        }
    }
}
}
