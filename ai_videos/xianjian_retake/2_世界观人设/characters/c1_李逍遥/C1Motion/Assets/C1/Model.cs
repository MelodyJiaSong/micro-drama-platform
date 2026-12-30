using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {

// Refine silhouette without changing the animation or depending on external textures.
public sealed partial class Performer {
    static float Pad(float x,float center,float radius){float u=(x-center)/radius;return Exp(-u*u);}
    // Closed, overlapping layers on forearm and calf. Radius is evaluated at each row instead
    // of rotating a loose ring around the elbow. All section distances are joint fractions.
    void Binding(Transform bone,bool leg,Material dye,int hand){
        float from=leg?.191f:.35f,to=leg?.892f:.986f;
        float begin=leg?.0795f:.058f,end=leg?.0518f:.0341f;
        int turns=leg?6:7;
        var mesh=w.Surface("Woven wraps",turns*9+1,42,(row,i)=>{
            float u=row/(turns*9f),a=i*2*PI/42f;
            float progress=u+.027f*Sin(a*hand+u*5)*Sin(PI*u)+.008f*Sin(3*a+7*u);
            float h=Lerp(from,to,progress);
            float lip=(row%9)/9f;
            float lift=.0022f*Pow(lip,1.45f)+.00075f*Cos(17*a-32*u)+.0008f*Sin(4*a+22*u);
            float r=Lerp(begin,end,progress)+lift;
            return new V(r*Sin(a),h,r*Cos(a));
        });
        w.Put(bone,leg?"Soft leg bindings":"Cloth bracer",mesh,dye);
    }
    static float Hermite(float[] p,int k,float f){
        float a=p[Max(0,k-1)],b=p[k],c=p[k+1],d=p[Min(k+2,p.Length-1)];
        return .5f*(2*b+f*(c-a+(2*a-5*b+4*c-d)*f+(-a+3*b-3*c+d)*f*f));
    }
    void Sculpture(){
        // Width, depth and forward bias at successive vertical levels through the cranium.
        float[] level={-.115f,-.112f,-.104f,-.09f,-.069f,-.043f,-.023f,-.008f,.006f,.018f,.035f,.052f,.073f,.092f,.111f,.125f,.134f};
        float[] rx={.001f,.022f,.039f,.054f,.069f,.074f,.081f,.082f,.082f,.082f,.083f,.082f,.078f,.073f,.059f,.037f,.001f};
        float[] rz={.001f,.025f,.046f,.063f,.077f,.087f,.092f,.095f,.096f,.099f,.099f,.097f,.094f,.086f,.072f,.056f,.002f};
        float[] oz={.054f,.05f,.035f,.018f,.01f,.005f,.002f,-.002f,-.003f,-.003f,-.003f,-.005f,-.006f,-.009f,-.012f,-.015f,-.016f};
        var face=w.Surface("Facial planes",95,112,(j,i)=>{
            float a=i*2*PI/112f, y=Lerp(level[0],level[level.Length-1],j/94f);
            int k=0;while(k<level.Length-2&&y>level[k+1])k++;
            float f=InverseLerp(level[k],level[k+1],y);
            float x=Sin(a)*Hermite(rx,k,f);
            float p=Abs(x);
            float z=Hermite(oz,k,f)+Cos(a)*Hermite(rz,k,f);
            if(Cos(a)>0){
                // Canthus and mid-cheek, glabella, the bridge, tip, alae and nasolabial plane.
                z+=.0065f*Pad(p,.046f,.024f)*Pad(y,-.025f,.019f);
                z-=.0028f*Pad(p,.033f,.016f)*Pad(y,-.003f,.011f);
                z+=.0032f*Pad(p,.031f,.025f)*Pad(y,.013f,.011f);
                z+=.013f*Pad(p,0,.009f)*Pad(y,-.016f,.024f);
                z+=.0164f*Pad(p,0,.011f)*Pad(y,-.032f,.009f);
                z+=.0097f*Pad(p,.012f,.007f)*Pad(y,-.036f,.006f);
                z+=.0038f*Pad(p,0,.021f)*Pad(y,-.058f,.011f);
                z-=.0028f*Pad(p,.003f,.015f)*Pad(y,-.074f,.0057f);
                z+=.0041f*Pad(p,.002f,.021f)*Pad(y,-.091f,.012f);
            }
            return new V(x,y,z);
        });
        w.Put(head,"Face",face,skin);
        for(int j=0;j<2;j++){
            float s=2*j-1;
            w.Ball(head,"Ala shadow",shade,new V(.0103f*s,-.0401f,.1003f),new V(.0037f,.0012f,.0026f));
            w.Tube(head,"Lower lid",skin,.0021f,.0011f,new V(s*.016f,-.0059f,.092f),new V(s*.032f,-.008f,.091f),new V(s*.042f,-.0065f,.085f),new V(s*.052f,-.0038f,.077f));
        }
        w.Tube(head,"Cupid bow",w.Dye("9D5D4A",0),.002f,.0015f,new V(-.023f,-.059f,.085f),new V(-.009f,-.058f,.093f),new V(0,-.059f,.093f),new V(.012f,-.058f,.092f),new V(.023f,-.059f,.085f));
        jaw=w.Ball(head,"Lip",w.Dye("C7826C",0),new V(0,-.063f,.089f),new V(.019f,.0035f,.005f));
    }
    void Lock(Transform parent,string part,Material mat,float start,float end,params V[] knots){
        var curve=new V[(knots.Length-1)*5+1];
        for(int j=0;j<curve.Length;j++){
            int i=Min(knots.Length-2,j/5);
            float u=j*.2f-i;
            V a=knots[Max(0,i-1)],b=knots[i],c=knots[i+1],d=knots[Min(knots.Length-1,i+2)];
            curve[j]=.5f*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u*u*u);
        }
        w.Tube(parent,part,mat,start,end,curve);
    }
}
}