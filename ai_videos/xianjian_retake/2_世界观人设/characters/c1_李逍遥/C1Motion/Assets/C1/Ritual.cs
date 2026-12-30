using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
public sealed partial class Spell {
    // Fixed reusable geometry for effects. All transform state is determined by sample time.
    public sealed class Lumen {
        public readonly Transform x;
        public readonly Material mat;
        readonly string hue;
        public Lumen(Workshop w,Transform parent,string label,string col,int form){
            hue=col;mat=w.Glow(col,form,0);
            x=w.Quad(parent,label,mat,V.zero,1,1);
        }
        public void Off()=>Toggle(x,false);
        public void Set(V p,Q rot,float width,float length,float value){
            bool on=value>.0001f&&width>.00001f&&length>.00001f;
            Toggle(x,on);if(!on)return;
            x.position=p;x.rotation=rot;x.localScale=new V(width,length,1);
            Intensity(mat,hue,value);
        }
        public void Rim(V p,Camera cam,float width,float length,float value,float roll=0){
            Set(p,cam.transform.rotation*Q.Euler(0,0,roll),width,length,value);
        }
        public void Wake(V p,V dir,Camera cam,float width,float length,float value){
            if(value<.0001f||dir.sqrMagnitude<.000001f){Off();return;}
            Plane(x,p,dir.normalized,cam);
            Set(p,x.rotation,width,length,value);
        }
        public void Ground(V p,float width,float depth,float value,float rotation=0){
            Set(p,Q.Euler(0,rotation,0)*Q.Euler(-90,0,0),width,depth,value);
        }
    }
    Lumen Paint(Transform group,string label,string col,int form=1)=>new Lumen(w,group,label,col,form);
    Lumen[] Wash(Transform group,int count,string label,string col,int form=1){
        Lumen[] list=new Lumen[count];
        for(int i=0;i<count;i++)list[i]=Paint(group,label+" "+(i+1),col,form);
        return list;
    }
    static float Sample(float t,params float[] values){
        int i=FloorToInt(t);if(i<0)return values[0];
        if(i>=values.Length-1)return values[values.Length-1];
        return Lerp(values[i],values[i+1],t-i);
    }
    static V Horizon(float a)=>new V(Cos(a),0,Sin(a));
    Lumen preparation;
    partial void OtherInit(){
        if(score.key>=2000){PropsInit();return;}
        if(score.key<2000)preparation=Paint(source,"Charging near the hands","ABC5D0",3);
        switch(score.key){
            case 1005:case 1017:MoveInit();break;
            case 1007:SealInit();break;
            case 1011:ArcInit();break;
            case 1006:case 1012:FallInit();break;
            case 1004:case 1009:case 1010:case 1008:case 1013:case 1015:BreathInit();break;
            case 1002:RainInit();break;
            case 1003:SpiritInit();break;
            case 1014:if(score.variant!="dry")WineInit();break;
            case 1016:HeavenInit();break;
            default:throw new System.NotImplementedException("Not authored "+score.key);
        }
    }
    partial void OtherAct(float f,Cues cues,Performer actor,Camera cam,Studio stage){
        Anchor=Tip=Hit=V.zero;Charge=0;
        if(score.key>=2000){PropsAct(f,cues,actor,stage);return;}
        if(preparation!=null){
            float v=Gate(score.ready-1,score.ready+3,score.release-6,score.release,f);
            if(score.key!=1002)v=0;
            V p=actor.Wrist[1]+U*.069f-actor.root.right*.058f;
            float d=.31f-.066f*Ease(score.ready,score.release,f);
            preparation.Rim(p,cam,d,d,.32f*v);
        }
        switch(score.key){
            case 1005:case 1017:MoveAct(f,cues,actor,stage);break;
            case 1007:SealAct(f,cues,actor,cam,stage);break;
            case 1011:ArcAct(f,cues,actor,cam,stage);break;
            case 1006:case 1012:FallAct(f,actor,cam,stage);break;
            case 1004:case 1009:case 1010:case 1008:case 1013:case 1015:BreathAct(f,cues,actor,cam,stage);break;
            case 1002:RainAct(f,cam,stage);break;
            case 1003:SpiritAct(f,cues,actor,cam,stage);break;
            case 1014:if(score.variant=="dry"){Anchor=actor.Wrist[1];break;}WineAct(f,cues,actor,cam,stage);break;
            case 1016:HeavenAct(f,cues,actor,cam,stage);break;
        }
    }
}
}
