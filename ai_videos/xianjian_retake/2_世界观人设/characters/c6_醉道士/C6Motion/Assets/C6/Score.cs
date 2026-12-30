using System;
using UnityEngine;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
using static C6.Math3;

namespace C6 {
public enum ActionId {
    Lesson, Ritual, Rescue, Crossing, Wine, Doubles, Breath,
    Ask, Drain, Promise, Refuse, River, Scent, Trance,
    Bead, Vow, Hush, Praise, Mediate, Bestow, Part
}
public enum Angle { Master, Front, Side, Back, ThreeQuarter, Top, Detail, Contact }
public sealed class Cue {
    public readonly string key,title,slug;
    public readonly int frames,peak;
    public readonly int[] beats;
    public readonly V target,eye;
    public readonly float lens;
    public Cue(string id,string name,string label,float secs,float time,V aim,V camera,float field,params float[] times) {
        key=id;title=name;slug=label;frames=Mathf.RoundToInt(secs*Score.FPS);peak=Mathf.RoundToInt(time*Score.FPS);
        beats=Array.ConvertAll(times,v=>Mathf.Clamp(Mathf.RoundToInt(v*Score.FPS),0,frames-1));target=aim;eye=camera;lens=field;
    }
}
public static class Score {
    public const int FPS=30;
    static Cue Small(int id,string name,string label,float secs,float moment,float x,float y,float yaw,float distance,params float[] f){
        var aim=P(x,y,0);
        return new Cue(id<=7?"k"+(6000+id):"a"+(600+id),name,label,secs,moment,aim,aim+Q.Euler(0,yaw,0)*P(0,.31f,-distance),30,f);
    }
    public static readonly Cue[] Cues={
      new Cue("k6001","御剑术","lesson",24.8f,14.28f,P(0,1.77f,0),P(-.47f,2.13f,-8.67f),30.1f,
        .3f,.66f,.93f,1.28f,1.53f,1.73f,2.27f,2.5f,3.48f,4.87f,4.99f,5.4f,6.42f,7.68f,8.15f,9.13f,10.13f,10.24f,10.57f,10.74f,11.04f,11.56f,11.78f,12.35f,12.68f,12.91f,14.28f,15.04f,15.62f,16.37f,16.65f,17.78f,18.07f,18.54f,19.05f,19.6f,20.56f,21.26f,21.75f,22.33f,22.73f,23.1f,23.43f,23.78f,24.58f),
      new Cue("k6002","醉仙封魔大法","ritual",35.4f,17.35f,P(-.1f,1.16f,0),P(1.72f,1.75f,-4.62f),31.4f,
        .2f,2.75f,5.8f,7.15f,9.5f,12.4f,14.6f,16.3f,17.35f,19.48f,20.3f,20.78f,22.3f,22.5f,24.8f,24.86f,26.85f,27.43f,29.42f,30.84f,31.91f,32.25f,33.3f,35.3f),
      new Cue("k6003","空中落剑救场","rescue",11.8f,8.34f,P(-.09f,1.79f,0),P(1.45f,2.59f,-7.27f),31.5f,
        .12f,.91f,1.99f,2.51f,3.22f,3.94f,4.31f,5.68f,6.69f,7.13f,7.17f,7.27f,7.44f,7.64f,7.83f,8.09f,8.34f,8.65f,9.24f,9.61f,10.23f,11.7f),
      new Cue("k6004","飞仙术","crossing",23.6f,9.6f,P(0,1.86f,0),P(-.82f,2.97f,-8.76f),29,
        .5f,1.8f,2.93f,4.15f,6,9.6f,12.8f,15.2f,18.7f,20.32f,21.13f,21.6f,21.64f,22.4f,23.51f),
      Small(5,"酒神 · 戒酒与传法","wine",8.6f,4.53f,-.08f,.91f,-15,4.13f, .3f,1.9f,3.20f,4.53f,5.53f,5.86f,6.5f,7.0f,7.32f,7.97f,8.48f),
      Small(6,"醉仙望月步 · 传法试步","doubles",6.4f,2.6f,0,.9f,14,4.2f,.15f,1.26f,2.06f,2.6f,3.31f,3.98f,4.61f,5.58f,6.37f),
      Small(7,"仙风云体术 · 提沉示意","breath",7.2f,4.08f,0,.93f,22,4.13f,.2f,1.5f,2.87f,3.33f,4.08f,4.94f,6.04f,7.15f),
      Small(11,"门柱边讨一口","ask",5.8f,2.21f,-.24f,.65f,22,3.46f,.16f,1.18f,2.21f,3.29f,4.44f,5.75f),
      Small(12,"接壶饮尽，起身一次","drain",6.6f,2.91f,-.23f,.9f,20,4.26f,.08f,.95f,1.72f,2.91f,3.91f,4.52f,5.24f,6.53f),
      Small(13,"收笑约剑，跨槛离去","promise",6.2f,4.92f,-.04f,.96f,25,4.73f,.1f,1.26f,2.11f,3.67f,4.39f,4.92f,5.44f,5.70f,5.80f,6.15f),
      Small(14,"谢绝拜师，拂袖离庙","refuse",6.1f,3.32f,-.2f,.95f,15,4.7f,.2f,1.4f,2.32f,3.32f,4.38f,5.34f,6.04f),
      Small(15,"河上浮睡与上岸醒转","river",7.2f,4.35f,-.16f,.91f,3,4.6f,.13f,1.25f,2.34f,3.23f,4.35f,5.62f,7.12f),
      Small(16,"闻香辨气，点齐四物","scent",6.6f,2.49f,0,.94f,14,4.08f,.2f,1.5f,2.49f,3.34f,4.45f,5.82f,6.54f),
      Small(17,"伏案不应","trance",4.4f,2.24f,0,.73f,-33,3.8f,.17f,1.12f,2.24f,3.35f,4.35f),
      Small(18,"近身察看雷灵珠","bead",5.8f,3.31f,-.1f,.91f,18,4.2f,.08f,1,1.57f,1.9f,2.51f,3.31f,4.0f,4.39f,5.73f),
      Small(19,"化蝶后反省旧誓","vow",7.1f,4.17f,0,.94f,-18,4.1f,.12f,1.44f,2.65f,4.17f,5.45f,7.04f),
      Small(20,"门前压低声音","hush",5.5f,2.31f,-.25f,.94f,6,4.2f,.09f,1.05f,2.31f,3.41f,4.22f,5.4f),
      Small(21,"笑荐门人","praise",4.8f,2.19f,.02f,.94f,12,4.2f,.11f,1.02f,2.19f,3,3.89f,4.74f),
      Small(22,"平息争执，劝阻入塔","mediate",7.4f,3.73f,0,.94f,0,4.86f,.1f,1.47f,2.68f,3.73f,4.86f,5.89f,7.33f),
      Small(23,"雪地交物，认下师徒","bestow",8.7f,4.79f,-.06f,.95f,-20,4.46f,.12f,1.69f,2.92f,4.04f,4.79f,5.49f,5.96f,6.7f,6.91f,8.57f),
      Small(24,"背身叹别与再问","part",8.4f,3.27f,.08f,.94f,-36,4.37f,.11f,1.02f,2.18f,3.27f,4.19f,5.44f,5.5f,5.94f,6.39f,6.84f,7.26f,7.78f,8.35f)
    };
}
public struct Body {
    public V hips,rot,face,rh,lh,rf,lf;
    public float splay,lean,hand,grip,blink,mouth,wind;
    public V ankleR,ankleL,hipR,hipL,kneeR,kneeL,shoulderR,shoulderL,elbowR,elbowL,palmR,palmL,head,top,neck;
    public Q yaw,chest,look;
    public float time;
    public float reachError,flip,tray;
    public bool jars,onDeck;
    public float press;
    public V Root(V v)=>hips+yaw*v;
    public void Solve(float t) {
        time=t;
        float shift=S(t*2.03f+.44f);
        rot+=P(.51f*shift,.53f*S(2.19f*t),.34f*S(1.64f*t));
        yaw=Q.Euler(0,rot.y,0);chest=yaw*Q.Euler(-rot.x,lean,rot.z);
        look=chest*Q.Euler(-face.x,face.y,face.z);
        // Keep the soles on their keyed supports. Lower the pelvis on longer strides.
        float LimitY(V foot,float x){
            V d=foot-x*X;
            return d.y+Mathf.Sqrt(Mathf.Max(.0004f,.895f*.895f-d.x*d.x-d.z*d.z));
        }
        float limit=Mathf.Min(LimitY(Q.Inverse(yaw)*(rf-hips),-.096f),LimitY(Q.Inverse(yaw)*(lf-hips),.096f));
        if(rf.y<hips.y-.36f&&lf.y<hips.y-.36f)hips.y+=Mathf.Min(0,limit);
        hipR=Root(P(-.096f,0,0));hipL=Root(P(.096f,0,0));
        ankleR=rf;ankleL=lf;
        kneeR=Joint(hipR,rf,yaw*P(-.23f,.08f,-1),.452f,.444f);
        kneeL=Joint(hipL,lf,yaw*P(.23f,.08f,-1),.452f,.444f);
        top=hips+chest*P(0,.457f+.005f*shift,-.012f);
        neck=top+chest*P(0,.092f,-.006f);
        head=neck+look*P(0,.103f,-.019f);
        shoulderR=top-chest*X*.177f;shoulderL=top+chest*X*.177f;
        var torso=chest;
        float flare=splay;
        void Arm(int sign,V target,V start,out V elbow,out V palm) {
            V v=target-start;
            palm=start+ClampLen(v,.667f);
            Vector3 plane=torso*P(sign*(.59f+flare),-.79f,.49f);
            elbow=Joint(start,palm,plane,.321f,.352f);
        }
        Arm(-1,Root(rh),shoulderR,out elbowR,out palmR);
        Arm(1,Root(lh),shoulderL,out elbowL,out palmL);
        reachError=Mathf.Max((Root(rh)-palmR).magnitude,(Root(lh)-palmL).magnitude);
        if(flip>0){
            var pivot=hips;
            var roll=yaw*Q.Euler(-flip,0,0)*Q.Inverse(yaw);
            V Move(V v)=>pivot+roll*(v-pivot);
            hipR=Move(hipR);hipL=Move(hipL);
            ankleR=rf=Move(rf);ankleL=lf=Move(lf);
            kneeR=Move(kneeR);kneeL=Move(kneeL);
            shoulderR=Move(shoulderR);shoulderL=Move(shoulderL);
            elbowR=Move(elbowR);elbowL=Move(elbowL);
            palmR=Move(palmR);palmL=Move(palmL);
            head=Move(head);top=Move(top);neck=Move(neck);
            yaw=roll*yaw;chest=roll*chest;look=roll*look;
        }
    }
}
}
