using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
public sealed partial class Spell {
    // Guard paths expressed in the original front-row 320×200 frame. Exact raster phases:
    // U82.5 (F136), 90+2.5*i (F137+i). Individual identity between frames is an interpretation.
    // The spectral swords are visual echoes, independent of the single-target resolution.
    sealed class Impression {
        public Blade body;
        public Lumen edge,glow,trail;
        public float at,z;
        public V[] guard;
        public float Until=>at+guard.Length*2.5f;
        public V SampleAt(float f){
            float frame=Clamp((f-at)/2.5f,0,guard.Length-1);
            int i=FloorToInt(frame);
            return V.Lerp(guard[i],guard[Min(guard.Length-1,i+1)],frame-i);
        }
    }
    Impression[] slash;
    Lumen firstTrace,airCut,ping,targetFlare;
    void CutInit(){
        int index=0;
        Impression Shadow(float t,float depth,params float[] vals){
            int i=++index;
            var act=new Impression{at=t,z=depth,guard=new V[vals.Length/2]};
            for(int k=0;k<act.guard.Length;k++)act.guard[k]=new V(vals[2*k],vals[2*k+1],0);
            act.body=new Blade(w,core,"Afterimage "+i,.789f,true);
            act.edge=Paint(core,"Edge "+i,"F5FCFF",2);
            act.glow=Paint(film,"Reflection "+i,"8ECDF7",1);
            act.trail=Paint(path,"Slip "+i,"A8DCFF",2);
            return act;
        }
        slash=new[]{
            Shadow(90,-.15f,105,42,81,66,49,98,41,106),
            Shadow(95,.135f,105,34,81,50,57,74,41,90),
            Shadow(95,-.30f,113,42,105,66,81,90,65,106),
            Shadow(100,-.01f,105,42,81,66,49,98),
            Shadow(102.5f,.10f,105,26,89,42,65,66,41,90),
            Shadow(102.5f,-.22f,113,50,97,66,73,90,49,114),
            Shadow(107.5f,-.33f,113,34,97,50,73,74,49,98),
            Shadow(110,-.049f,105,34,89,42,57,66,33,90),
            Shadow(110,.115f,121,34,105,50,81,74,57,98),
            Shadow(115,-.26f,97,42,81,58,57,82,33,106)
        };
        firstTrace=Paint(path,"Last visible hilt","D7F2FF",2);
        airCut=Paint(film,"Last refraction","87C9FB",1);
        ping=Paint(film,"Late white response","E7F9FF");
        targetFlare=Paint(film,"Steel on shoulder","D7F4FF");
    }
    V GuardPosition(V p,V origin,float z){
        float sx=.02045f*score.fieldScale;
        return origin+new V((p.x-121)*sx,(26-p.y)*sx,z*score.depthScale);
    }
    void Flight(float f,Camera cam,V a,V b,V axis,out V center,out V dir,out float u){
        float start=score.release;
        float t=f-start+60;
        float turn=Clamp((t-60)/2.5f,0,9);
        dir=Q.AngleAxis(-45*turn,F)*-U;
        V refPoint=a+new V(.70710678f,.70710678f,0)*(.32f*.83f*score.bladeScale);
        center=a+F*(.058f*Sin(PI*turn/4.5f));
        if(t>115){
            V pixel=new V(Sample((t-115)/2.5f,121,113,97,73,72),Sample((t-115)/2.5f,26,34,50,74,75));
            center=GuardPosition(pixel,refPoint,-.057f*Ease(115,119,t))+dir*(.32f*.83f*score.bladeScale);
        }
        sword.Aim(center,dir,new V(.075f,.104f,-1),score.bladeScale);
        Tip=sword.point.position;
        Toggle(sword.root,t>=60&&t<124.5f);
        u=Ease(115,123,t);
        float motion=Gate(114,118.2f,122.5f,124.5f,t);
        firstTrace.Wake(center-dir*.21f,dir,cam,.084f,.94f,motion*.95f);
        airCut.Rim(center,cam,1.17f,1.04f,motion*.4f*score.flare);
        for(int j=0;j<slash.Length;j++){
            Impression k=slash[j];
            bool on=t>=k.at&&t<Min(124.5f,k.Until);
            Toggle(k.body.root,on);
            if(!on){k.edge.Off();k.glow.Off();k.trail.Off();continue;}
            var p=k.SampleAt(t);
            var blade=(new V(-1,-1,Sin(j*1.45f)*.13f)).normalized;
            var at=GuardPosition(p,refPoint,k.z);
            V mid=at+blade*(.32f*.789f*score.bladeScale);
            k.body.Aim(mid,blade,new V(.29f*Sin(j*2.399f),0,-1),score.bladeScale);
            float edge=Gate(k.at-.25f,k.at+.60f,k.Until-1.35f,k.Until,t);
            k.edge.Wake(mid+blade*.078f,blade,cam,.041f,.69f,edge*.92f);
            k.trail.Wake(mid-blade*.19f,blade,cam,.101f,1.29f,edge*.68f);
            k.glow.Rim(at-F*.014f,cam,.074f,.38f,edge*.49f*score.flare,136);
        }
        float hit=Gate(124,126,127,131,t);
        ping.Rim(b-F*.209f,cam,1.51f,1.87f,hit*.97f*score.flare);
        targetFlare.Rim(b+U*.25f-F*.22f,cam,.053f,.99f,hit*1.01f*score.flare,63);
    }
}
}
