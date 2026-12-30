using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;
using Object=UnityEngine.Object;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;

namespace C1 {
// Local metre-scale meshes. No imported meshes, cached poses, absolute paths or remote dependencies.
public sealed class Workshop : IDisposable {
    internal List<Object> made=new List<Object>();
    readonly Dictionary<string,Material> surface=new Dictionary<string,Material>();
    public readonly Transform root;
    readonly Mesh sphere,plane;
    public static readonly V U=V.up, R=V.right, F=V.forward;
    public static Color Hex(string x){Color col; if(!ColorUtility.TryParseHtmlString("#"+x,out col))throw new Exception(x);return col.linear;}
    public static void Destroy(Object o){if(!o)return;if(Application.isPlaying) Object.Destroy(o);else Object.DestroyImmediate(o);}
    public Workshop(Transform owner) {
        root=Node(owner,"Live • C1");
        sphere=Lathe("oval",Ellipsoid(),24);
        plane=new Mesh{name="UV plane",hideFlags=HideFlags.HideAndDontSave};
        made.Add(plane);
        plane.vertices=new V[]{new V(-.5f,-.5f),new V(.5f,-.5f),new V(.5f,.5f),new V(-.5f,.5f)};
        plane.uv=new Vector2[]{new Vector2(0,0),new Vector2(1,0),new Vector2(1,1),new Vector2(0,1)};
        plane.triangles=new int[]{0,1,2,0,2,3};plane.RecalculateNormals();
    }
    int mode=-1;
    public void Materials(bool matte){
        int desired=matte?1:0;
        if(mode==desired)return;
        mode=desired;
        foreach(var obj in made)if(obj is Material m && m.HasProperty("_Matte"))m.SetFloat("_Matte",desired);
    }
    public void Dispose(){if(root)Destroy(root.gameObject);foreach(var o in made)Destroy(o);made.Clear();}
    public static Transform Node(Transform parent,string name,V p=default){
        var t=new GameObject(name){hideFlags=HideFlags.DontSave}.transform;
        t.SetParent(parent,false);t.localPosition=p;return t;
    }
    public Material Make(string shader,string name) {
        var sh=Shader.Find("C1/"+shader);if(!sh)throw new Exception("Missing C1/"+shader);
        var m=new Material(sh){name=name,hideFlags=HideFlags.HideAndDontSave};made.Add(m);return m;
    }
    public Material Dye(string hex,int finish=1,float shine=0){
        string key=hex+"/"+finish+"/"+shine;
        if(surface.TryGetValue(key,out Material mat))return mat;
        mat=Make("Studio","C1 • "+key);mat.SetVector("_Pigment",Hex(hex));mat.SetFloat("_Finish",finish);mat.SetFloat("_Radiance",shine);
        surface.Add(key,mat);return mat;
    }
    public Material Glow(string col,int form,float amount=1){
        var m=Make("Light","Light "+col);
        m.SetFloat("_Form",form);Intensity(m,col,amount);return m;
    }
    public static void Intensity(Material m,string col,float amount){
        Color tint=Hex(col);tint.a=amount;m.SetVector("_Pigment",tint);
    }
    public Transform Put(Transform p,string nm,Mesh mesh,Material mat,V at=default,bool shadow=true) {
        var t=Node(p,nm,at);var obj=t.gameObject;
        obj.AddComponent<MeshFilter>().sharedMesh=mesh;
        var mr=obj.AddComponent<MeshRenderer>();mr.sharedMaterial=mat;
        mr.receiveShadows=shadow;
        mr.shadowCastingMode=shadow?ShadowCastingMode.TwoSided:ShadowCastingMode.Off;
        mr.lightProbeUsage=LightProbeUsage.Off;mr.reflectionProbeUsage=ReflectionProbeUsage.Off;
        return t;
    }
    public struct Section {
        public float y,rx,rz,x,z;
        public Section(float h,float a,float b=0,float forward=0,float side=0){y=h;rx=a;rz=b==0?a:b;x=side;z=forward;}
    }
    public static Section S(float h,float x,float z=0,float dz=0,float dx=0)=>new Section(h,x,z,dz,dx);
    static Section[] Ellipsoid(){
        var parts=new Section[17];for(int j=0;j<=16;j++){var a=(j/16f-.5f)*PI;parts[j]=S(Sin(a),Max(.0001f,Cos(a)));}return parts;
    }
    public Mesh Surface(string name,int rings,int edges,Func<int,int,V> sample,bool closed=true) {
        int count=closed?edges:edges+1;
        var verts=new V[rings*count];var uv=new Vector2[verts.Length];var tris=new int[6*(rings-1)*edges];
        int h=0;
        for(int j=0;j<rings;j++) for (int i=0;i<count;i++) {
            int k=j*count+i;verts[k]=sample(j,i);uv[k]=new Vector2((float)i/edges,(float)j/(rings-1));
            if(j==rings-1||i>=edges)continue;
            int e=j*count+(i+1)%count;
            tris[h++]=k;tris[h++]=e;tris[h++]=k+count;
            tris[h++]=e;tris[h++]=e+count;tris[h++]=k+count;
        }
        var mesh=new Mesh{name=name,hideFlags=HideFlags.HideAndDontSave};
        made.Add(mesh);mesh.vertices=verts;mesh.uv=uv;mesh.triangles=tris;mesh.RecalculateNormals();mesh.RecalculateBounds();return mesh;
    }
    public Mesh Lathe(string key,Section[] rings,int edges=36,int pleat=0,float depth=0) {
        return Surface(key,rings.Length,edges,(j,i)=>{
            Section s=rings[j];float a=2*PI*i/edges;float t=j/(float)(rings.Length-1);
            float k=1+depth*(Sin(pleat*a+.75f*t)+.33f*Sin((pleat*2+1)*a-.64f*t));
            return new V(s.x+Sin(a)*s.rx*k,s.y,s.z+Cos(a)*s.rz*k);
        });
    }
    public Transform Shape(Transform p,string name,Material mat,params Section[] sections)=>Put(p,name,Lathe(name,sections),mat);
    public Transform Tunic(Transform p,string name,Material mat,int pleats,float depth,params Section[] sections)=>Put(p,name,Lathe(name,sections,56,pleats,depth),mat);
    public Transform Ball(Transform p,string name,Material mat,V at,V radii){
        var b=Put(p,name,sphere,mat,at);b.localScale=radii;return b;
    }
    public Transform Quad(Transform p,string name,Material mat,V at,float width,float height) {
        var q=Put(p,name,plane,mat,at,false);q.localScale=new V(width,height,1);return q;
    }
    public Transform Tube(Transform p,string name,Material mat,float start,float end,params V[] anchors) {
        int n=anchors.Length;int sides=8;
        var axis=new V[n];var ortho=new V[n];
        for(int j=0;j<n;j++) {
            var d=(anchors[Min(n-1,j+1)]-anchors[Max(0,j-1)]).normalized;
            var refAxis=j==0?(Abs(d.z)<.88f?F:R):ortho[j-1];
            axis[j]=V.Cross(d,refAxis).normalized;ortho[j]=V.Cross(axis[j],d).normalized;
        }
        var mesh=Surface(name,n,sides,(j,i)=>{
            float a=2*PI*i/sides;
            return anchors[j]+(Sin(a)*axis[j]+Cos(a)*ortho[j])*Lerp(start,end,(float)j/(n-1));
        });
        return Put(p,name,mesh,mat);
    }
    public Transform Band(Transform p,string key,Material mat,float width,params V[] anchors){
        var mesh=Surface(key,anchors.Length,4,(j,i)=>{
            var d=anchors[Min(anchors.Length-1,j+1)]-anchors[Max(0,j-1)];
            var side=V.Cross(d,F).normalized;float f=i*.5f-1;
            return anchors[j]+side*(width*.5f*f)+F*(width*(1-f*f)*.085f);
        },false);
        return Put(p,key,mesh,mat);
    }
    public Transform Shadow(Transform p,V at,float width,float depth,float amount=.6f){
        Transform s=Quad(p,"Contact",Glow("000000",4,amount),at,width,depth);
        s.localRotation=Q.Euler(90,0,0);return s;
    }
    public static void Span(Transform part,V a,V b,V pole){
        V axis=(b-a);part.position=a;
        V facing=V.ProjectOnPlane(pole,axis);if(facing.sqrMagnitude<.00001f)facing=V.ProjectOnPlane(R,axis);
        part.rotation=Q.LookRotation(facing.normalized,axis.normalized);
        part.localScale=new V(1,axis.magnitude,1);
    }
    public static V Joint(V root,V goal,float a,float b,V pole) {
        V aim=goal-root;float dist=Clamp(aim.magnitude,Abs(a-b)+.001f,a+b-.0001f);
        float x=(a*a-b*b+dist*dist)/(2*dist);
        V side=V.ProjectOnPlane(pole,aim).normalized;
        return root+aim.normalized*x+side*Sqrt(Max(0,a*a-x*x));
    }
    public static float Ease(float a,float b,float t)=>SmoothStep(0,1,InverseLerp(a,b,t));
    public static float Gate(float a,float b,float c,float d,float t)=>Ease(a,b,t)*(1-Ease(c,d,t));
    public static V Blend(V a,V b,float from,float to,float t)=>V.Lerp(a,b,Ease(from,to,t));
    public static void Toggle(Transform t,bool state){if(t&&t.gameObject.activeSelf!=state)t.gameObject.SetActive(state);}
}
}