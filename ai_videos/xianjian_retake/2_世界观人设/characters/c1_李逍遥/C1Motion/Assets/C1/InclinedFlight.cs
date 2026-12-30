using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
public sealed partial class Spell {
    // Two independent moving bodies. The previous body is still available on the Body-only pass.
    sealed class Veil {
        readonly Renderer[] surface;
        readonly Transform rig;
        readonly UnityEngine.Rendering.ShadowCastingMode[] mode;
        readonly bool[] lit;
        readonly MaterialPropertyBlock block=new MaterialPropertyBlock();
        int prior=-1;
        public Veil(Transform group,bool guest=false){
            block.SetFloat("_InvertScreen",guest?1:0);
            rig=group;surface=group.GetComponentsInChildren<Renderer>(true);
            mode=new UnityEngine.Rendering.ShadowCastingMode[surface.Length];lit=new bool[surface.Length];
            for(int i=0;i<surface.Length;i++){
                mode[i]=surface[i].shadowCastingMode;
                lit[i]=surface[i].sharedMaterial.shader.name=="C1/Studio";
            }
        }
        public void Sample(float density,bool allow=true){
            density=Clamp01(density);Toggle(rig,allow&&density>.003f);
            int code=RoundToInt(density*10000);
            if(prior==code)return; prior=code;
            block.SetFloat("_Pale",1-density);
            for(int i=0;i<surface.Length;i++){
                if(lit[i]){
                    surface[i].SetPropertyBlock(block);
                    surface[i].shadowCastingMode=density>.57f?mode[i]:UnityEngine.Rendering.ShadowCastingMode.Off;
                }else surface[i].enabled=density>.49f;
            }
        }
    }
    WhiteSpirit deity;
    Veil young,figure;
    Blade[] travellers;
    Lumen[] ray,edgeFrost,windTear,resolveFlash;
    Lumen appear,reflectGod,cyanBase,handBreath;
    void SpiritInit(){
        deity=new WhiteSpirit(w,core);
        figure=new Veil(deity.root,true);
        int n=score.grid.Length;
        travellers=new Blade[n];
        ray=Wash(path,n,"Inclined wake","B6DAFB",2);
        edgeFrost=Wash(film,n,"Moon on the ridge","F9FFFF",1);
        windTear=Wash(film,n,"Condensation","8CB6DD",2);
        resolveFlash=Wash(atmosphere,score.targetCount,"Single settlement","F2F3FF",1);
        appear=Paint(film,"Pearl veil","CDDFEC");
        reflectGod=Paint(film,"Curtain of light","9BC1E2");
        cyanBase=Paint(source,"Cool shadow under the robe","72EBD1");
        handBreath=Paint(film,"Air pressed by both arms","E4FBFF",2);
        var marker=w.Glow("AEEBEC",0,.41f);
        for(int j=0;j<n;j++){
            travellers[j]=new Blade(w,weapon,"Flight "+(j+1),.86f);
            V p=U*score.grid[j].x+F*score.grid[j].y;
            w.Tube(guide,"Plane "+j,marker,.0031f,.0031f,p+R*3.4f-U*1.7f,p-R*3.4f+U*1.7f);
        }
    }
    void Cross(float f,Cues c,Performer a,Camera cam,Studio stage,Transform guest){
        if(young==null)young=new Veil(a.root.parent);
        if(figure==null)figure=new Veil(guest,true);
        bool show=stage.pass!=Version.Body&&stage.showCore;
        young.Sample(show?c.focus:1,stage.showActor);
        figure.Sample(c.bloom,show);
    }
    void SpiritAct(float f,Cues c,Performer a,Camera cam,Studio stage){
        V mark=score.origin+score.emergence;
        float cloth=c.resolve*score.clothMotion;
        deity.Pose(f,c.accent,cloth,mark,1.946f*score.spiritScale);
        Cross(f,c,a,cam,stage,deity.root);
        Anchor=deity.HandPoint;
        Hit=score.mark+score.crossing;
        float glow=score.flare;
        float visible=c.bloom;
        float fade=4*visible*(1-visible);
        float replace=4*c.focus*(1-c.focus);
        appear.Rim(mark+U*1.6f+F*.84f,cam,3.9f,5.8f,(.20f*visible+.46f*fade)*glow);
        reflectGod.Rim(mark+U*1.55f-F*.73f,cam,2.86f,4.68f,fade*.19f*glow);
        cyanBase.Ground(mark+U*.014f,2.40f,3.20f,fade*.47f+visible*.19f);
        float stretch=Gate(128,133,135,151,f);
        handBreath.Wake(Anchor+.23f*R,new V(-1,.345f,0),cam,.44f,1.20f,stretch*.74f*glow);
        float pitch=f-score.release-.3f;
        bool shoot=pitch>=-.001f&&pitch<94;
        V direction=new V(-1,.49f,.025f).normalized;
        for(int j=0;j<travellers.Length;j++){
            var s=travellers[j];
            V data=score.grid[j];
            float q=Repeat(pitch/32f+data.z,1);
            float x=(.50f-q)*8.42f*score.fieldScale;
            V p=score.MoveField+new V(x,data.x-.49f*x,data.y*score.depthScale+.025f*(4.21f-x));
            bool on=shoot&&p.y>.032f;
            if(!on){
                Toggle(s.root,false);edgeFrost[j].Off();ray[j].Off();windTear[j].Off();continue;
            }
            Toggle(s.root,true);
            s.Aim(p,direction,new V(.13f*Sin(2.4f*j),.32f*Cos(j),-1),score.bladeScale);
            if(j==0||Tip==V.zero)Tip=s.point.position;
            float glowPhase=.5f+.5f*Sin(q*12f+j*1.17f);
            float edge=Gate(0,.03f,.967f,1,q);
            ray[j].Wake(p-direction*.285f,direction,cam,.034f,1.12f,.47f*edge);
            edgeFrost[j].Rim(p-direction*.282f-F*.01f,cam,.079f,.48f,.99f*edge*glow*Pow(glowPhase,2f),61);
            windTear[j].Wake(p-direction*.42f,direction,cam,.157f,1.81f,glow*.36f*edge);
        }
        float hit=Gate(225.3f,227,230,235,f);
        for(int i=0;i<resolveFlash.Length;i++){
            V p=stage.targets[i].contact;
            resolveFlash[i].Rim(p-F*.22f,cam,1.38f,1.91f,glow*.47f*hit);
        }
        float kick=shoot?(.14f+.06f*Cos(pitch*.39f)):0;
        Charge=hit;
        Light(mark+U*1.39f,.38f*fade+.30f*replace+kick,Hit,.32f*hit+kick,"BEDFFF",stage.pass==Version.Composite&&stage.showLight);
    }
}
}
