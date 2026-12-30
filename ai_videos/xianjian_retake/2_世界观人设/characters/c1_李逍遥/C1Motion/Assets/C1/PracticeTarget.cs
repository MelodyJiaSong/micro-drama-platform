using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {

// This neutral receiver shares joint lengths and IK with the caster. Its stance is solved at unit
// scale, then placed in field space. It is not a second character, or an approved enemy likeness.
public sealed class PracticeTarget {
    public readonly Transform root,chest,head,body,shadow;
    public readonly Performer rig;
    public Vector3 mark;
    public readonly int id;
    public V lookAt;
    public float stature=1;
    Renderer[] illuminated;
    MaterialPropertyBlock shade;
    public void Answer(float flash){
        if(illuminated==null){
            var lit=new System.Collections.Generic.List<Renderer>();
            foreach(var r in body.GetComponentsInChildren<Renderer>(true))
                if(r.sharedMaterial.HasProperty("_Answer"))lit.Add(r);
            illuminated=lit.ToArray();shade=new MaterialPropertyBlock();
        }
        shade.SetFloat("_Answer",flash);
        foreach(var mr in illuminated)mr.SetPropertyBlock(shade);
    }
    public void Depart(float fraction,float flash){
        // Keep the figure at its original scale through the removal. No body shrinking.
        Answer(flash);
        shade.SetFloat("_Leaving",fraction);
        foreach(var mr in illuminated)mr.SetPropertyBlock(shade);
        Toggle(root,fraction<.9999f);
        Toggle(shadow,fraction<.65f);
    }
    public V contact=>chest.TransformPoint(new V(.036f,.191f,.112f));
    public PracticeTarget(Workshop w,Transform parent,V at,int index,float width=1){
        mark=at;id=index;lookAt=new V(1.56f,0,-.33f);
        root=Node(parent,"Receiver "+index,at);
        body=Node(root,"Neutral partner");
        shadow=w.Shadow(root,U*.0026f,1.30f,1.31f,.51f);
        rig=new Performer(w,body,true);chest=rig.torso;head=rig.head;
        stature=1-index*.014f;
    }
    public void Attend(float frail,float breath,float delay){
        root.SetPositionAndRotation(V.zero,Q.identity);root.localScale=V.one;body.localScale=V.one;
        Toggle(root,true);
        // In the low-HP take the companion remains down until the number has cleared.
        float y=.839f-.316f*frail+.004f*breath+.018f*delay;
        float z=.017f-.142f*frail-.013f*delay;
        V pelvis=new V(-.054f*frail,y,z);
        rig.Body(V.zero,Q.identity,pelvis,new V(8.9f+32*frail-4.7f*delay,-15,1+5*frail),
            new V(0,-7,-4*frail),new V(0,1.30f-1.35f*frail,2.3f),.61f,delay*.28f,.6f*delay,.061f*delay);
        rig.Foot(0,new V(-.171f,0,-.238f),-31);
        rig.Foot(1,new V(.161f,0,.227f),8);
        rig.Drape(.14f*delay);
        for(int i=0;i<2;i++){
            int side=i*2-1;
            V wrist=pelvis+V.Lerp(new V(side*.202f,(i==0?.29f:.405f)+.027f*delay,i==0?.36f:.493f),
                i==0?new V(-.19f,.122f,.339f):new V(.197f,-.102f,.536f),frail);
            rig.Hand(i,wrist,V.Slerp(F+U,V.down+F*.55f,frail),-side*R+U*.123f,
                side*R-U*.98f-F*.36f,.61f-.38f*frail,0,.06f+.16f*frail);
        }
        V front=V.ProjectOnPlane(lookAt-mark,U).normalized;
        root.SetPositionAndRotation(mark,Q.LookRotation(front.sqrMagnitude>.001f?front:-R,U));
        root.localScale=V.one*stature;
    }
    public void Act(float hit,float breathe,float loss){
        root.SetPositionAndRotation(V.zero,Q.identity);root.localScale=V.one;
        body.localScale=V.one;
        int side=(id&1)==0?1:-1;
        float sink=.854f+.004f*breathe-.056f*hit;
        float z=.032f+side*.014f-.13f*hit;
        V hip=new V(-.022f*hit*side,sink,z);
        rig.Body(V.zero,Q.identity,hip,new V(8-21*hit+breathe,side*(-12+13*hit),-side*(3+6*hit)),
            new V(0,side*(-9+6*hit),-side*3*hit),new V(.1f,1.39f+.85f*hit,3),.58f,
            .58f*hit,.58f*hit,.38f*hit);
        // Feet never move in response to an airborne strike. Pelvis recoils between the two soles.
        rig.Foot(0,new V(-.198f,0,.18f*side),-23+12*side);
        rig.Foot(1,new V(.197f,0,-.18f*side),22+13*side);
        rig.Drape(.43f*hit);
        for(int i=0;i<2;i++){
            int s=i*2-1;
            bool lead=side*s<0;
            V wrist=new V(s*(.17f+.168f*hit),sink+(lead?.44f:.34f)+.112f*hit,z+(lead?.479f:.345f)-.13f*hit);
            rig.Hand(i,wrist,U*.93f+F*.41f-s*.15f*R,-s*R+U*.21f,
                s*.86f*R-U*.74f-F*.49f,.73f-.43f*hit,0,.07f+.28f*hit);
        }
        var f=V.ProjectOnPlane(lookAt-mark,U);
        root.SetPositionAndRotation(mark,Q.LookRotation(f.sqrMagnitude>.0001f?f:R,U));
        root.localScale=V.one*stature;
        body.localScale=V.one*Max(.0001f,1-loss);
        Toggle(root,loss<.996f);
    }
}
public sealed class Blade {
    public readonly Transform hilt,point,root;
    public readonly float nominal;
    public Blade(Workshop w,Transform parent,string title,float size=1,bool bright=false){
        root=Node(parent,title);nominal=size;
        var edge=w.Dye(bright?"E0F6FF":"DAEAF2",2,bright?.53f:.23f);
        var fuller=w.Dye(bright?"809CA7":"829BAF",2,bright?.31f:.1f);
        var gilt=w.Dye("AF7A3D",2);var leather=w.Dye("422D29");
        float[] y={.018f,.161f,.628f,.798f,.886f},a={.026f,.025f,.021f,.016f,.0003f};
        for(int j=0;j<4;j++){
            int side=j%2==0?1:-1, up=j<2?1:-1;
            var m=w.Surface("Bevel",5,1,(row,col)=>new V(col*a[row]*side,y[row],(1-col)*.007f*up),false);
            w.Put(root,"Ridge "+j,m,side==up?edge:fuller);
        }
        w.Shape(root,"Guard",gilt,S(-.032f,.024f,.021f),S(-.013f,.093f,.02f),S(.004f,.088f,.018f),S(.025f,.026f,.014f));
        w.Shape(root,"Grip",leather,S(-.225f,.016f),S(-.036f,.016f),S(-.012f,.018f));
        for(int n=0;n<10;n++){
            float y0=-.212f+n*.017f;
            w.Shape(root,"Leather cord "+n,n==0||n==9?gilt:leather,S(y0,.016f),S(y0+.006f,.0176f),S(y0+.014f,.0162f));
        }
        w.Shape(root,"Pommel",gilt,S(-.246f,.009f),S(-.231f,.026f),S(-.212f,.02f),S(-.209f,.014f));
        hilt=Node(root,"Palm anchor",-U*.122f);
        point=Node(root,"Point",U*.886f);root.localScale=V.one*size;
    }
    public void Aim(V center,V axis,V normal,float scale=1){
        root.rotation=Q.LookRotation(V.ProjectOnPlane(normal,axis),axis);
        root.localScale=V.one*nominal*scale;
        root.position=center-axis.normalized*.32f*nominal*scale;
    }
}
}