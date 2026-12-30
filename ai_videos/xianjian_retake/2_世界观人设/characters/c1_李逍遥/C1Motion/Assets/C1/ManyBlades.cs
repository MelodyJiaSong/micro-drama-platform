using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
public sealed partial class Spell {
    Blade firstSword;
    Blade[] blades;
    Lumen upward,slip,ice,gold;
    Lumen[] steel,tracer,fracture,ground,wink,chips;
    V RainSlot(V pixel){
        // Only ordering is observed. Depth is an adaptation. Keep a clear corridor around each practice target.
        V p=score.MoveField+new V(-1.32f+(pixel.x-90)*.027f*score.fieldScale,0, .29f+(84-pixel.y)*.041f*score.depthScale);
        for(int i=0;i<score.targetCount;i++){
            V at=score.Station(i);
            V v=p-at;
            if(v.magnitude<.399f)p=at+new V(v.x,0,v.z<0?-.42f:.42f);
        }
        return p;
    }
    // First visible positions of the falling columns. A column may contain two swords at different depths.
    static readonly float[] entry={107.5f,107.5f,107.5f,110,110,112.5f,112.5f,115,115,115,117.5f,117.5f,120,117.5f,120,122.5f,125,125,127.5f,127.5f};
    void RainInit(){
        firstSword=new Blade(w,source,"The rising blade",.84f,true);
        upward=Paint(path,"Upright wake","C5E9F8",2);
        slip=Paint(film,"Lifted snow","87D4FE",2);
        ice=Paint(film,"Departure glint","D7FAFF");
        gold=Paint(film,"Sun on the guard","FFB674");
        int n=score.grid.Length;
        blades=new Blade[n];steel=Wash(core,n,"Bright spinal line","E2F4FF",2);
        tracer=Wash(path,n,"Air streak","8FBFD9",2);
        fracture=Wash(atmosphere,n,"Contact fan","B1D1E0",1);
        ground=Wash(atmosphere,n,"Ground echo","83D2F4",3);
        wink=Wash(film,n,"Light catching the hilt","FFDF9A",1);
        chips=Wash(atmosphere,n*5,"Frost chip","D6EBF4",5);
        Material pins=w.Dye("DFB867",2,.57f),lane=w.Glow("91DEF1",0,.36f);
        for(int j=0;j<n;j++){
            V slot=RainSlot(score.grid[j]);
            blades[j]=new Blade(w,weapon,"Sword "+(j+1)+" • F"+score.grid[j].z.ToString("0.0"),.788f);
            w.Ball(guide,"Lane "+j,pins,slot+U*.014f,V.one*.033f);
            w.Tube(guide,"Vertical "+j,lane,.0027f,.0027f,slot,slot+U*2.81f);

        }
    }
    void RainAct(float f,Camera cam,Studio stage){
        var c=score;
        float fx=c.flare;
        V a=Anchor=c.origin+c.emergence;
        float lift=Sample((f-c.release)/2.5f,0,3,7,14,23,36,53,76,109,150,197,275,342,417,489);
        float speed=Ease(c.release+5,c.release+26,f);
        var center=a+U*(lift*.0191f);
        V dir=-U;
        Toggle(firstSword.root,f>=c.release&&f<c.release+32.5f&&stage.showWeapon);
        firstSword.Aim(center,dir,new V(.38f,0,-1),c.bladeScale);
        Tip=firstSword.point.position;
        float up=Gate(c.release-1,c.release+.05f,c.release+27,c.release+32.5f,f);
        float lg=.81f+2.72f*speed;
        center.y-=.035f*Max(0,f-c.release-19);
        upward.Wake(center-U*(lg*.40f),U,cam,.060f,lg,1.27f*up);
        slip.Wake(center-U*(lg*.48f),U,cam,.24f,lg*1.43f,.21f*fx*up);
        ice.Rim(center,cam,1.14f,1.56f,.22f*up*fx,0);
        gold.Rim(center+U*.28f,cam,.093f,.69f,.94f*up*fx,67);
        float acc=0;V mean=V.zero;
        for(int j=0;j<blades.Length;j++){
            V pix=c.grid[j];
            V site=RainSlot(pix);float distance=f-pix.z;
            float age=distance*.02f;
            float embedded=.154f+.044f*Cos(j*3.7f);
            float enter=entry[j%entry.Length];
            float above=Max(0,-distance)*2.95f/Max(3,pix.z-enter+.50f);
            bool arrived=f>=enter-.02f;
            V mid=site+U*(above+.566f*blades[j].nominal*c.bladeScale-embedded);
            float roll=1.19f*j+.87f;
            float stop=age<0?0:Exp(-age*18)*Sin(age*103);
            V aim=new V(.016f*stop,-1,.011f*stop).normalized;
            blades[j].Aim(mid,aim,Horizon(roll),c.bladeScale);
            Toggle(blades[j].root,arrived&&above<4.42f);
            if(j==1){
                Hit=site;if(f>=c.release+37.5f)Tip=blades[j].point.position;
            }
            float cutting=arrived?Gate(-13.6f,-9.5f,-.15f,1.3f,distance):0;
            steel[j].Wake(mid+U*.33f,-U,cam,.048f,1.6f,cutting*1.46f);
            tracer[j].Wake(mid+U*.98f,-U,cam,.108f,3.41f,cutting*.57f);
            float pulse=Gate(-.7f,.2f,1.1f,6.4f,distance);
            float etch=Gate(-.1f,.6f,2,12,distance);
            float gl=Gate(-2.1f,-1.1f,0,5,distance);
            V ring=site+U*(.006f+.001f*(j%4));
            ground[j].Ground(ring,.10f+.038f*distance,.10f+.038f*distance,.31f*fx*etch);
            fracture[j].Rim(site+U*.069f,cam,1.2f,.49f,1.42f*fx*pulse);
            wink[j].Rim(mid+U*.265f,cam,.071f,.88f,.91f*fx*gl,81-.93f*j);
            acc+=pulse;mean+=site*pulse;
            for(int k=0;k<5;k++){
                int i=j*5+k;
                float seed=3.141f*j+2.3999f*i;
                float life=.132f+.035f*((i*31)%5);
                if(age<=0||age>=life){chips[i].Off();continue;}
                V velocity=Horizon(seed)*(.39f+.18f*k)+U*(1.1f+.13f*(i%6));
                V pos=ring+age*velocity-.5f*9.81f*age*age*U;
                chips[i].Wake(pos,velocity-U*9.81f*age,cam,.012f,.03f+.013f*(k%4),fx*Sin(PI*age/life));
            }
        }
        V bloom=acc>.005f?mean/acc+U*.16f:c.mark;
        float burst=Min(.47f,.135f*acc);
        bool light=stage.pass==Version.Composite&&stage.showLight;
        Light(center,.35f*up,bloom,burst,"A1D4EF",light);
        // F151: numbers on normal bodies. F152: one 40 ms interval of simultaneous whitening. F153: gone.
        float echo=Gate(c.impact-.72f,c.impact-.02f,c.impact+1.03f,c.impact+1.99f,f);
        bool visible=stage.pass!=Version.Body&&stage.showCore&&stage.showTarget;
        foreach(var t in stage.targets)t.Answer(visible?.409f*echo:0);
        Charge=Max(burst,echo);
    }
}
}
