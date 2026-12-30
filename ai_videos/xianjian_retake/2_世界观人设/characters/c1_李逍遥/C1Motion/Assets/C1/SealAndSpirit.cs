using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
public sealed partial class Spell {
    // The paper appears in front of one target. No prop ever travels out of the caster's palm.
    Transform sealPage,sealCircle;
    Transform[,] sealArc;
    Lumen[] sealEdge;
    Lumen sealLustre,sealReflection;
    Material paperFace,stroke;
    V Rice(float fx,float fy){
        return new V(.411f*fx+.038f*fy,1.023f*fy,.025f*Sin(fy*5.3f+.13f)+.019f*fx*fx-.058f*fx*fy);
    }
    void SealInit(){
        sealPage=Node(core,"Sunlit mulberry fibre");
        sealCircle=Node(path,"Discontinuous red bands");
        paperFace=w.Make("Studio","Ochre to white • front face");paperFace.SetFloat("_Finish",5);
        stroke=w.Make("Studio","Ink glints");stroke.SetFloat("_Finish",4);
        var leaf=w.Surface("Folded fibre",27,13,(i,j)=>Rice(j/13f-.5f,i/26f-.5f),false);
        w.Put(sealPage,"Single paper",leaf,paperFace);
        // Fine pressure marks. Deliberately disconnected, no claimed transcription of illegible writing.
        for(int i=0;i<2;i++){
            float x=(i==0?-1:1)*.435f;
            V[] trace=new V[17];for(int j=0;j<trace.Length;j++)trace[j]=Rice(x,-.46f+j*.0575f)-F*.004f;
            w.Tube(sealPage,"Pressed selvedge",stroke,.0042f,.0021f,trace);
        }
        for(int i=0;i<7;i++){
            V[] trace=new V[9];
            for(int j=0;j<9;j++)
                trace[j]=Rice((j-4)*(.027f+.012f*Sin(3.7f*i))+.091f*Sin(i*7.71f+j*.611f),.388f-i*.118f+.036f*Cos(j*.684f+i-1))-.008f*F;
            w.Tube(sealPage,"Fragment "+i,stroke,.009f,.0033f,trace);
        }
        sealArc=new Transform[3,4];sealEdge=Wash(film,12,"Earth edge","FFB777",1);
        for(int j=0;j<3;j++)for(int i=0;i<4;i++){
            var arc=sealArc[j,i]=Node(sealCircle,"Band "+j+" • quarter "+i);
            float z=j==0?.047f:.013f;
            V[] lng=new V[37],rim=new V[37];
            for(int k=0;k<37;k++){
                float deg=(5.1f+79.8f*k/36f)*Deg2Rad;
                var dir=R*Cos(deg)+U*Sin(deg);
                lng[k]=dir+F*(.012f*Sin(4*deg));rim[k]=lng[k]*(1-z*.786f)-F*z*.58f;
            }
            w.Tube(arc,"Russet",w.Dye(j==0?"91402D":"AD6143",2,.24f),z*.91f,z,lng);
            w.Tube(arc,"Copper bead",w.Dye("E99858",2,.35f),z*.195f,z*.156f,rim);
        }
        sealLustre=Paint(film,"Honey on paper","FFBD5A");
        sealReflection=Paint(atmosphere,"Reflection","F09435",1);
    }
    void SealAct(float f,Cues m,Performer a,Camera cam,Studio stage){
        var subject=stage.targets[0];
        V p=score.mark+score.crossing;float q=m.bloom;
        bool active=f>=60&&f<99.5f;
        float radius=score.fieldScale*(.624f+.677f*q);
        float turn=-7-178*m.accent;
        // A plane roughly perpendicular to the original game observer with a small tilt for parallax.
        var tilt=Q.Euler(-3.2f,-10.8f,0);
        sealPage.SetPositionAndRotation(p,tilt*Q.Euler(.9f*Sin(f*.4f),2.3f*Sin(f*.29f),-2.6f));
        sealCircle.SetPositionAndRotation(p+tilt*F*.147f,tilt);
        Toggle(sealPage,active);Toggle(sealCircle,active);
        float rise=Ease(59,97.5f,f);
        paperFace.SetVector("_Pigment",Color.Lerp(Hex("B37016"),Hex("FFF2B6"),rise));
        paperFace.SetFloat("_Radiance",.15f+1.09f*rise);
        stroke.SetVector("_Pigment",Color.Lerp(Hex("741B0A"),Hex("B75325"),rise*.81f));
        for(int j=0;j<3;j++)for(int i=0;i<4;i++){
            float delay=j==1?87.5f:92.5f;
            float shown=j==0?1:Ease(delay,delay+4,f);
            float phase=turn+90*i+(j==0?0:3.15f*j);
            float radial=radius*(1-.071f*j);
            Transform chunk=sealArc[j,i];Toggle(chunk,shown>.01f);
            chunk.localRotation=Q.Euler(0,0,phase);
            chunk.localScale=V.one*radial;chunk.localPosition=F*.015f*j;
            V spoke=chunk.rotation*Q.Euler(0,0,5f+40*shown)*R;
            sealEdge[4*j+i].Wake(chunk.position+radial*spoke-F*.056f,V.Cross(F,spoke),cam,.142f,.43f,active?.14f*shown*score.flare:0);
        }
        float light=active?(.161f+.42f*rise)*score.flare:0;
        sealLustre.Rim(p-.09f*F,cam,.764f,1.52f,light*.86f);
        sealReflection.Ground(score.mark+.013f*U,2.36f,1.73f,light*.38f);
        subject.Answer(.88f*Gate(101.3f,101.7f,102.4f,103.8f,f));
        Anchor=p;Tip=active?sealCircle.position+tilt*Q.Euler(0,0,turn+6)*R*radius:p;
        Hit=subject.contact;Charge=light;
        Light(p,light,score.mark+U*.43f,.29f*light,"FFCD7C",stage.pass==Version.Composite&&stage.showLight);
    }

    // Pale peach shape. A gathered root, two visible slots, one rounded head and no homing return.
    const int Ribs=23;
    Transform[,] fibre;
    Transform arcHead,arcSeed;
    Lumen[] arcRadiance;
    Lumen arcVeil,arcSoil;
    void ArcInit(){
        arcHead=w.Ball(core,"Collected head",w.Dye("F7B18B",5,.91f),V.zero,V.one*.1f);
        arcSeed=w.Ball(source,"Small apricot projection",w.Dye("F4B180",5,.85f),V.zero,V.one*.1f);
        fibre=new Transform[3,Ribs];
        for(int i=0;i<3;i++){
            var col=w.Dye(i==0?"F1B790":i==1?"FFD0A7":"E59975",5,i==1?.94f:.66f);
            var hub=Node(path,"Fold "+i);
            for(int j=0;j<Ribs;j++)
                fibre[i,j]=w.Shape(hub,"Link "+j,col,S(-.103f,.69f,.56f),S(.5f,1,.7f),S(1.106f,.76f,.58f));
        }
        arcRadiance=Wash(film,13,"Vapor","FFBA87",1);
        arcVeil=Paint(film,"Fresnel","FFB88B");
        arcSoil=Paint(atmosphere,"Reflected amber","E49563");
    }
    V Tendril(float f,float u,int lane,V root,V end,float split){
        V a=V.Lerp(root,end,u);
        float curve=Sin(u*PI);
        V delta=(end-root);
        V flank=V.Cross(delta,-F);
        if(flank.sqrMagnitude<.004f)flank=R;
        float k=(lane-1);
        float bow=Ease(90,117.5f,f)*(1-Ease(124,143,f));
        return a+score.fieldScale*curve*(R*(.15f+.414f*bow)+U*(.061f+.11f*bow)+
                flank.normalized*(split*k)+F*(.032f*Sin(5*u)+.052f*k)*score.depthScale);
    }
    void ArcAct(float f,Cues m,Performer a,Camera cam,Studio stage){
        var sub=stage.targets[0];
        bool active=f>=69&&f<157.5f;
        float split=.044f+.091f*Ease(72,99,f);
        float flare=m.accent,detach=m.resolve;
        float snap=Gate(68,77,146,157.6f,f);
        var p=score.mark+score.crossing;
        float right=.252f*Ease(69,85,f)+.181f*Ease(88,104,f)-.985f*Ease(104,127,f);
        float height=.091f*Ease(68,79,f)+.29f*Ease(84,96,f)+1.32f*Ease(92,113,f)+.396f*Ease(104,128,f);
        V head=p+score.fieldScale*new V(right,height,.153f*Sin(f*.071f)*score.depthScale);
        V tip=V.Lerp(head,p+new V(-.58f,2.115f,.032f)*score.fieldScale,Ease(122,139,f));
        float size=snap*(.081f+.153f*Ease(119,139,f));
        arcHead.position=tip;arcHead.localScale=new V(size*1.01f,size*.91f,size*.744f);
        arcSeed.position=p;arcSeed.localScale=new V(.21f,.121f,.084f)*Gate(69,80,93,111,f);
        Toggle(arcHead,active);Toggle(arcSeed,f>=69&&f<111);
        for(int i=0;i<3;i++){
            V AnchorAt(float u)=>Tendril(f,Lerp(detach,1,u),i,p,tip,split);
            V start=AnchorAt(0);
            for(int j=0;j<Ribs;j++){
                float s=(float)(j+1)/Ribs;
                V b=AnchorAt(s);
                var z=fibre[i,j];
                float width=(.031f+.022f*flare)*(i==1?.86f:1)*(.19f+.81f*Ease(0,.64f,s))*snap*(1-.74f*detach);
                bool on=active&&width>.0004f&&detach<.995f&&(b-start).sqrMagnitude>.00000002f;
                Toggle(z,on);
                if(on){Span(z,start,b,F);z.localScale=new V(width,z.localScale.y,width);}
                start=b;
            }
        }
        for(int i=0;i<13;i++){
            float s=Lerp(detach,1,i/12f);
            V p0=Tendril(f,s,1,p,tip,split);
            arcRadiance[i].Rim(p0,cam,.34f,.387f,.046f*score.flare*flare*(1-detach));
        }
        arcVeil.Rim(tip-.052f*F,cam,.82f,.714f,snap*score.flare*(.092f+.22f*detach));
        arcSoil.Ground(score.mark+U*.016f,1.94f,1.47f,snap*.104f*(1-detach));
        Anchor=p;Hit=sub.contact;Tip=active?tip:sub.contact;Charge=snap;
        Light(tip,.227f*snap,p,.09f*snap*(1-detach),"FFBD94",stage.pass==Version.Composite&&stage.showLight);
    }
}
}
