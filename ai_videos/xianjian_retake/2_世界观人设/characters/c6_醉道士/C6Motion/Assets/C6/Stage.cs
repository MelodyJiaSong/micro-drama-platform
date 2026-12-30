using System;
using System.Collections.Generic;
using UnityEngine;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
using static C6.Math3;
using static C6.Performance;

namespace C6 {
[Serializable] public class Layers {
    public bool body=true, props=true, weapon=true, source=true, paths=true, fx=true, partner=true, response=true, stage=true;
    public bool bare=false,white=false;
    public int seed=43;
    [Range(.65f,1.16f)] public float arcRadius=1;
    [Range(.8f,1.08f)] public float bladeScale=1;
    [Range(0,2)] public float airStrength=1;
    public V handOffset, leftOffset, gazeOffset;
    [Range(0,1)] public float adjustment=0;
    public float offsetTime=2,falloff=.42f;
}
public sealed partial class Stage:IDisposable {
    readonly List<Part> pieces=new List<Part>();
    readonly Part actor,items,weapon,source,arc,partner,ground,air,shadow,echo,feedback;
    readonly Material matte,soft;
    readonly GameObject container;
    public readonly Camera cam;
    readonly Light light;
    public Body b;
    public Layers opt;
    public float t;
    public ActionId id;
    public bool visible,sky;
    public V targetPoint;
    public readonly List<Blade> blades=new List<Blade>(24);
    public int floats;
    public GameObject Root=>container;
    public Stage(Transform parent) {
        container=new GameObject("C6   /   live rig"){hideFlags=HideFlags.DontSave};
        container.transform.SetParent(parent,false);
        var a=Resources.Load<Shader>("C6Studio");
        var z=Resources.Load<Shader>("C6Air");
        if(!a||!z||!a.isSupported||!z.isSupported)throw new InvalidOperationException("C6 material support");
        matte=new Material(a){hideFlags=HideFlags.DontSave};
        soft=new Material(z){hideFlags=HideFlags.DontSave};
        Part Add(string title,bool transparent=false,bool shadows=true) {
            var piece=new Part(container.transform,title,transparent?soft:matte,!transparent&&shadows);
            pieces.Add(piece);return piece;
        }
        actor=Add("01   J43   /   Body");items=Add("02   Props");weapon=Add("03   Physical blade");
        source=Add("04   Origin");arc=Add("05   Flight geometry");partner=Add("06   Stand-ins");
        feedback=Add("07   Contact");ground=Add("08   Floor",false,false);
        shadow=Add("09   Contact shadows",true);air=Add("10   Light and air",true);echo=Add("11   Environment response",true);
        GameObject Child(string title){
            var go=new GameObject(title){hideFlags=HideFlags.DontSave};
            go.transform.SetParent(container.transform,false);return go;
        }
        cam=Child("12   Camera").AddComponent<Camera>();
        cam.clearFlags=CameraClearFlags.SolidColor;cam.nearClipPlane=.024f;cam.farClipPlane=55;
        cam.allowHDR=false;cam.allowMSAA=true;cam.useOcclusionCulling=false;cam.aspect=16f/9;
        light=Child("13   Key").AddComponent<Light>();light.type=LightType.Directional;light.intensity=1.04f;
        light.shadows=LightShadows.Soft;light.shadowStrength=.86f;light.shadowBias=.025f;light.shadowNormalBias=.14f;
        light.transform.rotation=Q.Euler(51,34,0);
    }
    static void Release(UnityEngine.Object o) {
        if(!o)return;
        if(Application.isPlaying)UnityEngine.Object.Destroy(o);else UnityEngine.Object.DestroyImmediate(o);
    }
    public void Dispose() {
        foreach(var p in pieces)Release(p.mesh);
        Release(matte);Release(soft);Release(container);
    }
    // Move an already posed hand, retaining the arm's bend plane and authored contacts.
    // The base solve may have rolled the entire body or pinned a palm to a prop.
    static void ShiftHand(V shoulder,ref V elbow,ref V palm,V delta) {
        if(delta.sqrMagnitude==0f)return;
        V before=palm-shoulder,after=before+delta;
        float length=before.magnitude;
        V axis=Dir(before,F),direction=Dir(after,axis);
        float target=Mathf.Clamp(after.magnitude,Mathf.Min(.0315f,length),Mathf.Max(.667f,length));
        V pole=V.ProjectOnPlane(elbow-shoulder,axis);
        V bend=Q.FromToRotation(axis,direction)*pole;
        palm=shoulder+direction*target;
        elbow=Joint(shoulder,palm,bend,.321f,.352f);
    }
    public static void ApplyEdits(ref Body pose,float time,Layers settings) {
        if(settings.adjustment<=0f)return;
        float radius=Mathf.Max(.04f,settings.falloff);
        float distance=Mathf.Abs(time-settings.offsetTime);
        if(distance>=radius)return;
        float w=E(distance,radius,0f)*Mathf.Clamp01(settings.adjustment);
        if(w<=0f)return;
        ShiftHand(pose.shoulderR,ref pose.elbowR,ref pose.palmR,pose.yaw*(settings.handOffset*w));
        ShiftHand(pose.shoulderL,ref pose.elbowL,ref pose.palmL,pose.yaw*(settings.leftOffset*w));
        if(settings.gazeOffset.sqrMagnitude>0f) {
            pose.face+=w*settings.gazeOffset;
            pose.look=pose.chest*Q.Euler(-pose.face.x,pose.face.y,pose.face.z);
        }
    }
    public void SetPose(ActionId action,int frame,Angle angle,Layers layers) {
        opt=layers;id=action;
        var cue=Score.Cues[(int)id];
        t=Mathf.Clamp(frame,0,cue.frames-1)/(float)Score.FPS;
        b=Evaluate(id,t);
        ApplyEdits(ref b,t,opt);
        visible=id!=ActionId.Rescue || t>=7.165f;
        sky=id==ActionId.Crossing&&InAir(t);
        targetPoint=b.palmR;
        foreach(var p in pieces)p.Reset();
        blades.Clear();floats=0;
        mattes();
        bool sword=id==ActionId.Lesson&&t>=10.55f&&t<11.95f ||id==ActionId.Ritual&&t>=7.42f||id==ActionId.Trance;
        bool point=!sword && b.hand>.67f && (id==ActionId.Lesson||id==ActionId.Hush||id==ActionId.Scent||id==ActionId.Promise||id==ActionId.Crossing);
        bool hem=angle==Angle.Contact&&(id==ActionId.Part||id==ActionId.Promise||id==ActionId.Refuse||id==ActionId.Doubles);
        if(visible)Tailor.Build(actor,b,opt.white||hem,sword,point,id==ActionId.Ask||id==ActionId.Drain&&t<4.57f,id==ActionId.Hush);
        if(visible && id!=ActionId.Lesson && id!=ActionId.Ritual&&id!=ActionId.Trance&&!sky)Props.Wear(items,b);
        if(visible&& !sky) {
            void Contact(V foot) {
                float k=1-E(foot.y,.064f,.46f);
                shadow.Mist(P(foot.x,.003f,foot.z-.028f),b.yaw*X*.135f,b.yaw*Z*.224f,Col(0x14171e,k*.62f));
            }
            Contact(b.rf);Contact(b.lf);
            shadow.Mist(P(b.hips.x,.001f,b.hips.z),X*.74f,Z*.55f,Col(0x171b1d,.32f*(1-.84f*E(b.hips.y,.8f,2))));
        }
        switch(id){
            case ActionId.Lesson: Lesson();break;
            case ActionId.Ritual:case ActionId.Trance: Ritual();break;
            case ActionId.Rescue: Rescue();break;
            case ActionId.Crossing: Crossing();break;
            default:Actions();break;
        }
        ContactRig();
        var fancy=!opt.white&&!opt.bare;
        actor.Draw(opt.body&&visible);
        items.Draw(opt.props);
        weapon.Draw(opt.weapon);
        source.Draw(opt.source&&!opt.bare);
        arc.Draw(opt.paths&&!opt.bare);
        bool transfer=id==ActionId.Wine||id==ActionId.Bestow;
        bool isolate=angle==Angle.Side&&(transfer||id==ActionId.Mediate)||angle==Angle.Detail&&transfer;
        partner.Draw(opt.partner&&!isolate);
        feedback.Draw(opt.response&&!opt.bare);
        ground.Draw(opt.stage);
        shadow.Draw(opt.stage&&opt.body);
        air.Draw(opt.fx&&fancy);
        echo.Draw(opt.response&&fancy);
        Aim(angle);
    }
    void mattes(){
        matte.SetFloat("_White",opt.white?1:0);
        bool snow=(int)id>=16||id==ActionId.Wine||id==ActionId.Doubles||id==ActionId.Breath||id==ActionId.Crossing;
        Color floor=Col(id==ActionId.Lesson?0x162335:id==ActionId.Rescue?0x26342f:id==ActionId.River?0x355b66:snow?0x96a3a6:0x4d4741);
        matte.SetColor("_Ground",floor);
        cam.backgroundColor=opt.white?Col(0xc3c8cc):Col(sky?0x8eafbd:id==ActionId.Lesson?0x14213b:snow?0x516574:0x343d41);
        if(!sky)ground.Quad(P(-30,0,30),P(30,0,30),P(30,0,-30),P(-30,0,-30),floor,-1);
        if(opt.white||opt.bare||!opt.stage)return;
        if(!sky) {
            for(int j=0;j<63;j++){
                float a=TAU*j/63f;
                V dx=Props.V3(a),dz=Props.V3(a+1.57f);
                V o=dx*3.48f+Y*.002f;
                float w=(j%7==0)?.12f:.049f;
                echo.Quad(o+dz*.008f,o-dz*.008f,o+dx*w-dz*.008f,o+dx*w+dz*.008f,Col(0xeed199,.37f));
            }
        }
        if(id==ActionId.Lesson){
            V moon=P(-3.912f,3.795f,9.8f);
            ground.Ell(moon,P(.547f,.547f,.51f),Col(0xc9e3e2),Q.identity,40,24,3);
            air.Mist(moon,X*1.52f,Y*1.52f,Col(0xb3ceec,.37f),36);
            for(int k=0;k<3;k++){
                V last=P();float z=15-2*k;
                for(int j=0;j<90;j++) {
                    float x=(j-45)*.55f;
                    V p=P(x,1.88f-.5f*k+S(x*.73f+k)*.57f+.98f*R(j+k*31),z);
                    if(j>0)ground.Quad(last,p,P(x,0,z),P(last.x,0,z),Col(k==0?0x344b63:k==1?0x263a50:0x1d3042),3);
                    last=p;
                }
            }
        }
        if(snow &&!sky) {
            for(int j=0;j<70;j++){
                float x=R(j+opt.seed)*7-3.5f, y=Frac(R(700+j)-.135f*t)*4,z=R(245+j)*5-1.6f;
                V p=P(x+.106f*t,y,z);
                air.Streak(p,p+P(-.012f,.026f),X*.004f,Col(0xfaffff,.53f));
            }
        }
    }
    public void Aim(Angle a) {
        Cue cue=Score.Cues[(int)id];V aim=cue.target,eye=cue.eye;
        float lens=cue.lens;V up=Y;
        if(a==Angle.Detail) {
            aim=b.head-b.look*P(0,.039f,.026f);
            eye=aim+b.look*P(-.44f,.022f,-.91f);lens=30;
            if(id==ActionId.Trance||id==ActionId.Ritual&&t>31.33f) {
                aim=b.head-P(0,.043f);eye=aim+P(.39f,.27f,-.918f);lens=31;
            }
            if(id==ActionId.Bead) {aim=b.head*.61f+.39f*targetPoint;eye=aim+b.yaw*P(-.85f,.075f,-.68f);lens=37;}
            if(id==ActionId.Hush) {aim=b.head+b.look*P(0,-.059f,-.088f);eye=aim+b.look*P(-.658f,.01f,-.726f);}
        } else if(a==Angle.Contact){
            aim=targetPoint;
            if(id==ActionId.Doubles)aim=(b.rf+b.lf)*.5f+Y*.175f;
            if(id==ActionId.Crossing&&sky)aim=(b.rf+b.lf)*.5f;
            eye=aim+b.yaw*P(-.67f,.224f,-1.58f);lens=32;
            if(id==ActionId.Promise) {aim=P(-.349f,.177f,-.185f);eye=aim+P(-.53f,.52f,-1.61f);lens=33;}
            if(id==ActionId.Bestow||id==ActionId.Wine) {eye=aim+P(.21f,.67f,-1.325f);lens=29;}
            if(id==ActionId.Mediate) {aim=b.hips+Y*.35f;eye=aim+P(.02f,.69f,-2.45f);lens=35;}
            if(id==ActionId.Lesson&&t>=12.614f&&t<15.53f) {aim=P(0,2.234f,-.15f);eye=aim+P(-1.44f,-1.05f,-3.637f);lens=42;}
            if(id==ActionId.Rescue&&t>6.96f) {aim=P(-.16f,.532f,-.059f);eye=aim+P(-.65f,.91f,-2.32f);lens=35;}
            if(id==ActionId.Part||id==ActionId.Refuse) {aim=(b.rf+b.lf)*.5f+Y*.198f;eye=aim+P(-.655f,.39f,-1.72f);lens=34;}
        } else if(a!=Angle.Master) {
            float d=(eye-aim).magnitude;
            if(id==ActionId.Crossing){aim=Fly(t)+P(0,.974f);d=9.45f;}
            if(id==ActionId.Ritual)d=5.11f;
            V v=a==Angle.Front?P(0,.045f,-1):a==Angle.Side?P(-1,.08f):a==Angle.Back?P(0,.092f,1):P(-.77f,.207f,-1);
            if(a==Angle.Top){v=Y;up=Z;d=id==ActionId.Lesson?10.33f:id==ActionId.Crossing?11.44f:id==ActionId.Rescue?7.5f:5.8f;aim.y=0;}
            eye=aim+v.normalized*d;
        }
        cam.transform.SetPositionAndRotation(eye,Q.LookRotation(aim-eye,up));
        cam.fieldOfView=lens;
    }
    readonly List<V> scratch=new List<V>(32768);
    public string ScreenBox() {
        string Box(bool actorOnly){
            float l=2,r=-2,under=2,over=-2;
            void Add(V p){
                V uv=cam.WorldToViewportPoint(p);
                l=Mathf.Min(l,uv.x);r=Mathf.Max(r,uv.x);
                under=Mathf.Min(under,uv.y);over=Mathf.Max(over,uv.y);
            }
            if(actorOnly) {
                if(!visible)return ",,,";
                actor.mesh.GetVertices(scratch);
                for(int j=0;j<scratch.Count;j+=4)Add(scratch[j]);
            }else{
                if(blades.Count==0)return ",,,";
                foreach(var g in blades){Add(g.tip);Add(g.pommel);}
            }
            return string.Format(System.Globalization.CultureInfo.InvariantCulture,"{0:F4},{1:F4},{2:F4},{3:F4}",l,under,r,over);
        }
        return Box(true)+","+Box(false);
    }
    void Sword(Blade g,bool flying=false,bool glow=false,bool origin=false) {
        if(g.size<.003f)return;
        g.size*=opt.bladeScale;
        blades.Add(g);g.Build(origin?source:flying?arc:weapon,glow);
        if(glow&&!opt.white){
            V side=Dir(V.Cross(g.axis,F),X);
            air.Mist(V.Lerp(g.grip,g.tip,.54f),side*.121f*g.size,g.axis*.731f*g.size,Col(0x5caef8,.55f*opt.airStrength));
        }
    }
    void Spray(V p,float u,int num,float radius,Color c) {
        if(u<=0||u>=1||opt.white)return;
        for(int i=0;i<num;i++){
            var dir=Props.V3(i*2.4f+opt.seed);
            float a=R(i+opt.seed)*.75f+.25f;
            V o=p+radius*a*(u*dir+Y*(4*u*(1-u)*R(i+13)*.45f));
            var tint=c;tint.a*=1-u;
            echo.Streak(o,o-dir*.067f-Y*.11f*(.5f-u),Y*.013f,tint);
        }
    }
}
}
