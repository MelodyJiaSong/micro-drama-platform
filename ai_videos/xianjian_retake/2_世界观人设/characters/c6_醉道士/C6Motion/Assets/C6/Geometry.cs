using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;

namespace C6 {
public static class Math3 {
    public const float TAU=Mathf.PI*2;
    public static V X=V.right,Y=V.up,Z=V.forward,F=V.back;
    public static V P(float x=0,float y=0,float z=0)=>new V(x,y,z);
    public static float S(float x)=>Mathf.Sin(x);
    public static float C(float x)=>Mathf.Cos(x);
    public static float U(float t,float a,float b)=>Mathf.Clamp01((t-a)/(b-a));
    public static float E(float t,float a,float b){float u=U(t,a,b);return u*u*(3-2*u);}
    public static float Arc(float t,float a,float b){float u=U(t,a,b);return u*(1-u)*4;}
    public static float L(float a,float b,float u)=>Mathf.LerpUnclamped(a,b,u);
    public static float Frac(float v)=>v-Mathf.Floor(v);
    public static float R(int i){uint n=(uint)i;n=((n>>16)^n)*0x45d9f3bu;n=((n>>16)^n)*0x45d9f3bu;return ((n>>16)^n)%65521/65521f;}
    public static Color Col(int rgb,float a=1)=>new Color(((rgb>>16)&255)/255f,((rgb>>8)&255)/255f,(rgb&255)/255f,a);
    public static V Dir(V v,V backup)=>v.sqrMagnitude<1e-8f?backup:v.normalized;
    public static Q Axis(V v){
        var up=Dir(v,Y);
        var right=Dir(V.ProjectOnPlane(X,up),Z);
        return Q.LookRotation(V.Cross(right,up),up);
    }
    public static V Joint(V start,V end,V pole,float l1,float l2) {
        V dir=Dir(end-start,Y);
        var guide=Dir(V.ProjectOnPlane(pole,dir),X);
        float d=Mathf.Clamp((end-start).magnitude,Mathf.Abs(l1-l2)+.0005f,l1+l2-.0002f);
        float a=(d*d+l1*l1-l2*l2)/(2*d);
        return start+dir*a+guide*Mathf.Sqrt(Mathf.Max(0,l1*l1-a*a));
    }
    public static V ClampLen(V v,float max)=>V.ClampMagnitude(v,max);
    public static V B(V a,V b,V c,float u)=>V.Lerp(V.Lerp(a,b,u),V.Lerp(b,c,u),u);
    public static float Blink(float t)=>1-.96f*E(Mathf.Abs(Frac((t+.55f)/3.45f)-.5f),.029f,.001f);
    public static readonly Color Hair=Col(0x231c1d), Ink=Col(0x252630), Ash=Col(0x46525a), Robe=Col(0x495258),
        Rust=Col(0x803622), Brass=Col(0xc9914c), Skin=Col(0xc58460), Palm=Col(0xd39773),
        Bone=Col(0xe1d6bd), Steel=Col(0xb2cddc), Pith=Col(0xad5428), Cord=Col(0x8c3726), Tea=Col(0x5c3724),
        Ice=Col(0xb4ecff), Iris=Col(0x3a4e9d);
}
public sealed class Part {
    readonly List<V> pts=new List<V>(1024);
    readonly List<Color32> colors=new List<Color32>(1024);
    readonly List<Vector2> uv=new List<Vector2>(1024);
    readonly List<int> faces=new List<int>(4096);
    public Mesh mesh;
    public MeshRenderer renderer;
    public int Count=>pts.Count;
    static readonly Dictionary<int,Vector2[]> unit=new Dictionary<int,Vector2[]>();
    public Part(Transform root,string name,Material mat,bool shadow=true) {
        var go=new GameObject(name){hideFlags=HideFlags.DontSave};
        go.transform.SetParent(root,false);
        mesh=new Mesh{name=name,indexFormat=IndexFormat.UInt32,hideFlags=HideFlags.DontSave};
        mesh.MarkDynamic();
        go.AddComponent<MeshFilter>().sharedMesh=mesh;
        renderer=go.AddComponent<MeshRenderer>();
        renderer.sharedMaterial=mat;
        renderer.shadowCastingMode=shadow?ShadowCastingMode.TwoSided:ShadowCastingMode.Off;
        renderer.receiveShadows=true;
        renderer.lightProbeUsage=LightProbeUsage.Off;
        renderer.reflectionProbeUsage=ReflectionProbeUsage.Off;
        renderer.motionVectorGenerationMode=MotionVectorGenerationMode.ForceNoMotion;
    }
    public void Reset(){pts.Clear();colors.Clear();uv.Clear();faces.Clear();}
    public void Draw(bool visible=true) {
        renderer.enabled=visible && pts.Count>0;
        if(!renderer.enabled)return;
        mesh.Clear();
        mesh.SetVertices(pts);mesh.SetColors(colors);mesh.SetUVs(0,uv);mesh.SetTriangles(faces,0,false);
        mesh.RecalculateNormals();mesh.RecalculateBounds();
    }
    public void Vertex(V p,Color c,float mat=0,float tone=1) {
        pts.Add(p);colors.Add(c);uv.Add(new Vector2(mat,tone));
    }
    void Tri(int a,int b,int c){faces.Add(a);faces.Add(b);faces.Add(c);}
    public void Quad(V a,V b,V c,V d,Color color,float mat=0,float tone=1) {
        int k=Count;Vertex(a,color,mat,tone);Vertex(b,color,mat,tone);Vertex(c,color,mat,tone);Vertex(d,color,mat,tone);
        Tri(k,k+1,k+2);Tri(k,k+2,k+3);
    }
    static Vector2[] Circle(int n) {
        if(!unit.TryGetValue(n,out var u)) {
            u=new Vector2[n];
            for(int i=0;i<n;i++){float a=i*Math3.TAU/n;u[i]=new Vector2(Math3.C(a),Math3.S(a));}
            unit.Add(n,u);
        }
        return u;
    }
    public void Stitch(int n,bool wrap=true) {
        int k=Count-2*n;
        for(int j=0;j<(wrap?n:n-1);j++){
            int a=k+j,b=k+(j+1)%n;
            Tri(a,a+n,b);Tri(b,a+n,b+n);
        }
    }
    public void Ring(V center,V x,V z,int n,Color c,float mat=0,float tone=1) {
        var circle=Circle(n);
        for(int j=0;j<n;j++) Vertex(center+x*circle[j].x+z*circle[j].y,c,mat,tone);
    }
    public void Ell(V center,V scale,Color c,Q rot,int n=12,int div=8,float mat=0,float tone=1) {
        var a=rot*V.right*scale.x;var b=rot*V.up*scale.y;var d=rot*V.forward*scale.z;
        for(int i=0;i<=div;i++){
            float alpha=(i/(float)div-.5f)*Mathf.PI;
            float r=Mathf.Max(.001f,Mathf.Cos(alpha));
            Ring(center+b*Mathf.Sin(alpha),a*r,d*r,n,c,mat,tone);
            if(i>0)Stitch(n);
        }
    }
    public void Ball(V o,float r,Color c,float mat=0,float tone=1,int n=10)=>Ell(o,V.one*r,c,Q.identity,n,n/2+1,mat,tone);
    public void Rod(V a,V b,float r0,float r1,Color c,int n=9,float mat=0,float tone=1) {
        if((a-b).sqrMagnitude<.000000001f)return;
        var q=Math3.Axis(b-a);V x=q*V.right,z=q*V.forward;
        Ring(a,x*r0,z*r0,n,c,mat,tone);Ring(b,x*r1,z*r1,n,c,mat,tone);Stitch(n);
    }
    public void Stick(V a,V b,float r,Color c,float tone=1,int n=8)=>Rod(a,b,r,r,c,n,0,tone);
    public void Thread(V a,V b,V d,float r,float end,Color c,int count=7,int n=6,float tone=1) {
        V side=V.right;
        for(int j=0;j<=count;j++) {
            float u=(float)j/count;
            V mid=V.Lerp(a,b,u),tip=V.Lerp(b,d,u),up=Math3.Dir(tip-mid,V.up);
            side=Math3.Dir(V.ProjectOnPlane(side,up),Math3.Axis(up)*V.forward);
            float width=Math3.L(r,end,u);
            Ring(V.Lerp(mid,tip,u),side*width,V.Cross(side,up)*width,n,c,0,tone);
            if(j>0)Stitch(n);
        }
    }
    public void Box(V o,V size,Color c,Q q,float mat=0,float tone=1) {
        V x=q*V.right*size.x*.5f,y=q*V.up*size.y*.5f,z=q*V.forward*size.z*.5f;
        void Face(V cx,V right,V up) {Quad(cx-right-up,cx+right-up,cx+right+up,cx-right+up,c,mat,tone);}
        Face(o+z,x,y);Face(o-z,-x,y);Face(o+x,-z,y);Face(o-x,z,y);Face(o+y,x,-z);Face(o-y,x,z);
    }
    public void Disk(V o,float r,float height,Color c,float tone=1) {
        const int n=36;
        Ring(o,V.zero,V.zero,n,c,0,tone);
        Ring(o,V.right*r,V.forward*r,n,c,0,tone);Stitch(n);
        Ring(o+height*V.up,V.right*r,V.forward*r,n,c,0,tone);Stitch(n);
        Ring(o+height*V.up,V.zero,V.zero,n,c,0,tone);Stitch(n);
    }
    public void Mist(V o,V u,V v,Color color,int n=20) {
        int k=Count;Vertex(o,color);
        color.a=0;
        Ring(o,u,v,n,color);
        for(int i=0;i<n;i++)Tri(k,k+i+1,k+1+(i+1)%n);
    }
    public void Streak(V p,V d,V side,Color tint) {
        int k=Count;
        Vertex(p-side,tint);Vertex(p+side,tint);
        tint.a=0;
        Vertex(d,tint);Tri(k,k+1,k+2);
    }
    public void Stroke(V o,V x,V z,float a0,float a1,float w,Color color,int n=36,float lift=0){
        for(int i=0;i<=n;i++){
            float u=i/(float)n,v=Math3.L(a0,a1,u),b=w*Math3.S(Mathf.PI*u);
            V c=o+Math3.C(v)*x+Math3.S(v)*z+V.up*lift*u;
            var cv=color;cv.a*=Math3.S(Mathf.PI*u);
            Vertex(c-V.up*b,cv);Vertex(c+V.up*b,cv);
            if(i>0)Stitch(2,false);
        }
    }
}
}
