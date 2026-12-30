using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {

public enum LinkPose { Original, Run, Sidestep, Guard, Clinch }
[System.Serializable]
public sealed class Transition {
    public LinkPose incoming=LinkPose.Original,outgoing=LinkPose.Original;
    [Min(0)]public int cutIn;
    [Tooltip("0 = end of clip")] public int cutOut;
    [Range(4,36)]public int blendFrames=20;
    [Range(.20f,2.5f)]public float tempo=1;
    public Vector3 shift;
    [Range(-180,180)]public float heading;
    public bool trackCamera=true;
    public int Last(Score s)=>cutOut<=0?s.end:Clamp(cutOut,0,s.end);
    public int First(Score s)=>Min(Last(s),Max(0,cutIn));
    public int Length(Score s)=>CeilToInt((Last(s)-First(s))/Max(.2f,tempo))+1;
    public float Sample(Score s,float outputIndex)=>Min(Last(s),First(s)+Max(0,outputIndex)*tempo);
    public Q Rotation=>Q.Euler(0,heading,0);
    public V Point(V local)=>shift+Rotation*local;
    public V Unmap(V world)=>Q.Inverse(Rotation)*(world-shift);
    public float Weight(Score s,float f,out LinkPose source,out bool entry){
        float a=First(s),b=Last(s),span=Max(1,Min((b-a)*.5f,blendFrames));
        entry=f<=(a+b)*.5f;
        source=entry?incoming:outgoing;
        float progress=entry?(f-a)/span:(b-f)/span;
        return source==LinkPose.Original?0:1-Ease(0,1,progress);
    }
}
// These are editable transition handles, not claims that the PAL player could cast while running.
// Positions are character-relative, before IK. Joint length and pole constraints still apply.
public partial class Casting {
    static void Load(LinkPose state,float u,bool enter,ref V pelvis,ref V l,ref V r,ref V spine,ref V hips,
            ref float left,ref float right){
        if(u<.0001f)return;
        float sign=enter?-1:1;
        if(state==LinkPose.Run){
            // Inbound: left foot is planted while right swings down. Outbound: right supports the push-off.
            var line=enter?-F:F;
            pelvis+=line*(.29f*u)+U*(-.039f*u+.018f*Sin(u*PI));
            if(enter){r-=F*(.775f*u);right+=.126f*u+.036f*Sin(u*PI);}
            else{l+=F*(.764f*u);left+=.13f*u+.04f*Sin(u*PI);}
            spine=V.Lerp(spine,new V(18,sign*17,3),u);hips.y+=sign*6*u;
        }else if(state==LinkPose.Sidestep){
            pelvis+=new V(sign*.206f,-.107f,0)*u;
            if(enter){l.x-=.32f*u;left+=.05f*Sin(u*PI);}
            else{r.x+=.32f*u;right+=.05f*Sin(u*PI);}
            spine=V.Lerp(spine,new V(14,sign*19,-sign*13),u);hips.z-=7*sign*u;
        }else{
            bool high=state==LinkPose.Guard;
            pelvis+=new V(high?.028f:-.012f,high?-.061f:-.092f,high?-.049f:.113f)*u;
            spine=V.Lerp(spine,high?new V(7,14,9):new V(16,-28,6),u);
            hips.y+=(high?13:-11)*u;
        }
        // Keep both hip-to-ankle reaches inside the analytical solver.
        for(int i=0;i<2;i++){
            V foot=i==0?l:r;
            V head=Q.Euler(hips)*new V(i==0?-.094f:.094f,0,0);
            V delta=pelvis+head-foot;
            float h2=.851f*.851f-delta.x*delta.x-delta.z*delta.z;
            pelvis.y=Min(pelvis.y,.092f+(i==0?left:right)+Sqrt(Max(.01f,h2))-head.y);
        }
    }
    static void GuardHands(LinkPose state,float u,bool enter,V hip,ref V r,ref V l,ref V d,ref V o){
        if(u<.0001f)return;
        V a=new V(.123f,.525f,.338f),b=new V(-.16f,.454f,.421f);
        V aim=U+.21f*F,away=U+.46f*F;
        if(state==LinkPose.Run){
            V behind=new V(.265f,.02f,-.087f),front=new V(.169f,.398f,.468f);
            a=enter?front:behind;b=enter?behind:front;b.x=-b.x;
            aim=enter?F+.25f*U:F-.54f*U;away=enter?F-.54f*U:F+.25f*U;
        }else if(state==LinkPose.Sidestep){
            b=new V(-.272f,.17f,.33f);a=new V(.113f,.417f,.355f);
            aim=F+U*.61f;away=-R+F;
        }else if(state==LinkPose.Clinch){
            b=new V(-.098f,.394f,.28f);a=new V(.17f,.362f,.55f);
            aim=F+U*.13f;away=F+.38f*U;
        }
        r=V.Lerp(r,hip+a,u);l=V.Lerp(l,hip+b,u);
        d=V.Slerp(d,aim,u);o=V.Slerp(o,away,u);
    }
}
public partial class Studio {
    public Transition join=new Transition();
    public void SeekOutput(float outputIndex)=>Evaluate(join.Sample(score,outputIndex));
    public V FloorTarget=>join.Point(score.mark);
    public void PlaceTarget(V world){
        V to=join.Unmap(world);to.y=0;
        if((to-score.origin).sqrMagnitude<.04f)throw new System.ArgumentOutOfRangeException("Target coincides with body");
        score.mark=to;
    }
    public void World(bool apply){
        var rot=apply?join.Rotation:Q.identity;var pos=apply?join.shift:V.zero;
        art.root.SetPositionAndRotation(pos,rot);
        if(cameras.Length>0&&cameras[0]&&cameras[0].transform.parent){
            var rack=cameras[0].transform.parent;
            rack.SetPositionAndRotation(join.trackCamera?pos:V.zero,join.trackCamera?rot:Q.identity);
        }
        if(!apply||pass!=Version.Composite||(pos==V.zero&&rot==Q.identity))return;
        foreach(string key in new[]{"_C1Glow","_C1Glint"}){
            Vector4 v=Shader.GetGlobalVector(key);V p=join.Point(v);
            Shader.SetGlobalVector(key,new Vector4(p.x,p.y,p.z,v.w));
        }
    }
}
}