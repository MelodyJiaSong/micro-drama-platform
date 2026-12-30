using UnityEngine;
using static UnityEngine.Mathf;
using static C1.Workshop;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1 {
// Apparition layer specific to k1003. Separate scale, joints, dress and timing. It never replaces the young performer's rig.
public sealed class WhiteSpirit {
    readonly Workshop w;
    public readonly Transform root,spine,head,mantle,headTail;
    readonly Transform[] elbow=new Transform[2],upper=new Transform[2],cuff=new Transform[2],fore=new Transform[2],palm=new Transform[2],foot=new Transform[2];
    readonly Transform[] leg=new Transform[2],shin=new Transform[2],knees=new Transform[2];
    readonly Transform[] locks=new Transform[13],ribbons=new Transform[2],lap=new Transform[2];
    readonly Mesh skirt;
    readonly V[] verts;
    readonly Material ash,pearl,white,linen,hair,skin,rust,reed;
    public V HandPoint=>palm[0].TransformPoint(new V(0,0,.169f));
    public WhiteSpirit(Workshop kit,Transform parent){
        w=kit;root=Node(parent,"白衣显形 • 独立于施术者");spine=Node(root,"肩腰");
        pearl=w.Dye("E2E4E1",5,.07f);white=w.Dye("FFFBEC",5,.18f);linen=w.Dye("D1D6D8",1,.105f);
        ash=w.Dye("79818D",5,.04f);skin=w.Dye("D88F6B",0,.054f);hair=w.Dye("E8EEF0",3,.159f);
        rust=w.Dye("AE3030",5,.047f);reed=w.Dye("AFB9BE",3,.125f);
        head=Node(spine,"鬓与束发",new V(0,.491f,.031f));
        var jacket=w.Tunic(spine,"对襟袍",pearl,11,.037f,S(-.071f,.175f,.131f),S(0,.182f,.143f),S(.067f,.164f,.132f),S(.18f,.193f,.134f),S(.29f,.235f,.143f,-.018f),S(.333f,.216f,.118f),S(.361f,.117f,.087f),S(.367f,.065f));
        w.Shape(spine,"灰缎",ash,S(-.016f,.231f,.196f),S(.022f,.223f,.192f),S(.051f,.198f,.171f));
        w.Shape(spine,"腰线",white,S(.027f,.224f,.193f),S(.031f,.223f,.193f));
        w.Band(spine,"外襟",white,.058f,new V(-.063f,.366f,.032f),new V(-.071f,.32f,.105f),new V(.002f,.208f,.151f),new V(.118f,.087f,.118f),new V(.164f,.05f,.073f));
        w.Band(spine,"内襟",white,.051f,new V(.063f,.366f,.031f),new V(.071f,.32f,.104f),new V(.001f,.209f,.143f));
        w.Shape(spine,"颈",skin,S(.336f,.065f,.061f,.013f),S(.465f,.067f,.064f,.027f));
        w.Shape(head,"面",skin,S(-.103f,.027f,.033f,.055f),S(-.073f,.071f,.078f,.032f),S(-.026f,.092f,.102f,.009f),S(.031f,.097f,.108f),S(.088f,.082f,.088f),S(.118f,.041f,.05f));
        w.Tube(head,"鼻梁",skin,.012f,.018f,new V(0,.016f,.104f),new V(0,-.038f,.13f));
        w.Tube(head,"唇",w.Dye("93463D",0),.004f,.003f,new V(-.024f,-.062f,.104f),new V(0,-.061f,.112f),new V(.024f,-.062f,.104f));
        Material dark=w.Dye("392D2B",3), iris=w.Dye("2D2624",0);
        w.Tunic(head,"白发",hair,14,.021f,S(-.087f,.078f,.069f,-.070f),S(-.024f,.104f,.085f,-.047f),S(.048f,.111f,.122f,-.021f),S(.082f,.108f,.13f,-.019f),S(.125f,.078f,.082f,-.039f),S(.137f,.028f,.034f,-.024f),S(.14f,.0001f));
        headTail=Node(head,"低束",new V(0,-.038f,-.138f));
        w.Ball(headTail,"红发绳",rust,V.zero,new V(.071f,.029f,.064f));
        for(int j=0;j<locks.Length;j++){
            float x=(j-6)*.0087f,l=.227f+.11f*Cos(j*.72f);
            float v=.043f*Sin(1.72f*j);
            locks[j]=Node(headTail,"发束 "+j,new V(x,.002f,.012f*Cos(j*1.84f)));
            w.Tube(locks[j],"尾",j%3!=2?hair:reed,.029f,.002f,V.zero,new V(.21f*x,-.076f,-.024f),new V(.64f*x,-.175f,-.072f),new V(1.06f*x,-.248f,-.106f),new V(x*2f+v,-.182f-l*.74f,-.147f-l*.39f),new V(x*1.8f+v,-.209f-l,-.162f-l*.59f));
        }
        for(int j=0;j<2;j++){
            float side=j*2-1;
            V eye=new V(.036f*side,-.002f,.103f);
            for(int k=0;k<3;k++){
                float e=.008f*k;
                w.Tube(head,"霜髯",k==1?reed:hair,.0068f,.0004f,new V((.009f+e)*side,-.047f,.116f),new V((.018f+e)*side,-.052f,.119f),new V((.035f+e)*side,-.075f,.113f),new V((.043f+e)*side,-.098f-e,.09f));
                w.Tube(head,"颌",k==2?reed:hair,.011f,.0002f,new V(e*side,-.079f,.109f),new V(e*side,-.103f,.107f),new V(e*side*1.4f,-.151f+e,.088f));
            }
            w.Ball(head,"眼白",white,eye,new V(.016f,.0043f,.003f));
            w.Ball(head,"视线",iris,eye+F*.0025f,new V(.006f,.005f,.003f));
            w.Tube(head,"目",dark,.0026f,.0017f,new V(.019f*side,-.002f,.107f),new V(.036f*side,.003f,.105f),new V(.062f*side,.006f,.092f));
            w.Tube(head,"眉",hair,.0073f,.0005f,new V(.012f*side,.011f,.11f),new V(.046f*side,.023f,.102f),new V(.089f*side,.029f,.076f),new V(.105f*side,.026f,.015f));
            w.Ball(head,"耳",skin,new V(.094f*side,-.018f,.008f),new V(.016f,.029f,.021f));
            w.Tube(head,"鬓",hair,.020f,.0003f,new V(.078f*side,.071f,.042f),new V(.089f*side,.012f,.045f),new V(.079f*side,-.073f,.043f),new V(.053f*side,-.094f,.082f));
            for(int k=0;k<4;k++){
                float z=k*.012f;
                w.Tube(head,"银线",k%2==0?white:reed,.0052f,.0003f,new V((.067f-z)*side,.064f+z,.083f),new V((.093f-z)*side,.081f+z,.017f),new V((.093f-z)*side,.062f+z,-.078f),new V((.081f-z)*side,.022f,-.123f),new V((.043f-z)*side,-.037f,-.144f));
            }
            ribbons[j]=Node(headTail,"细带",R*.031f*side);
            w.Band(ribbons[j],"细带垂缘",rust,.015f,V.zero,new V(.042f*side,-.052f,-.041f),new V(.028f*side,-.144f,-.078f),new V(.049f*side,-.27f,-.13f-.055f*j));
            upper[j]=w.Tunic(root,"落肩",white,7,.053f,S(-.12f,.084f),S(.012f,.126f),S(.32f,.133f,.121f),S(.66f,.115f,.114f),S(1.04f,.103f,.091f));
            elbow[j]=w.Ball(root,"肘",pearl,V.zero,V.one*.104f);
            fore[j]=w.Shape(root,"前臂",skin,S(0,.056f),S(.46f,.059f),S(.76f,.044f),S(1,.034f));
            cuff[j]=Node(root,"云袖");
            // Sleeve cloth hangs from the bent arm. Local z is along the forearm.
            var mesh=w.Surface("覆袖",22,38,(r,i)=>{
                float t=r/21f,a=PI*2*i/38;
                float puff=1+.062f*Sin(8*a+2.4f*t)+.032f*Sin(14*a-4.2f*t);
                float drop=.091f+.154f*t;
                float height=drop*Cos(a)*puff+.089f-drop;
                float flare=Pow(Clamp01((1-Cos(a))*.5f),2f);
                return new V((.111f+.023f*t)*Sin(a)*puff,height,-.144f+t*.301f-.33f*flare*(.41f+.59f*t));
            });
            w.Put(cuff[j],"大袖",mesh,pearl);
            var hem=new V[39];for(int i=0;i<=38;i++)hem[i]=mesh.vertices[21*38+i%38];
            w.Tube(cuff[j],"银边",white,.011f,.011f,hem);
            palm[j]=Node(root,"显形手");
            w.Ball(palm[j],"掌",skin,F*.032f,new V(.043f,.021f,.069f));
            for(int k=0;k<4;k++){
                float u=(k-1.5f)*.019f*side;
                float l=k==0?.088f:k==1?.096f:k==2?.061f:.05f;
                V a=new V(u,0,.076f);
                w.Tube(palm[j],"指节",skin,.011f,.006f,a,a+new V(.12f*u,-.002f,l*.53f),a+new V(.18f*u,k<2?.001f:-.022f,l));
            }
            w.Tube(palm[j],"拇指",skin,.016f,.009f,new V(-.033f*side,0,.012f),new V(-.053f*side,-.007f,.048f),new V(-.047f*side,-.01f,.073f));
            leg[j]=w.Tunic(root,"内袍下摆·腿",linen,6,.021f,S(-.06f,.083f),S(.27f,.104f),S(1.03f,.072f));
            shin[j]=w.Shape(root,"内袍下摆·踝",ash,S(-.02f,.069f),S(.29f,.073f),S(.87f,.045f),S(1.06f,.042f));
            knees[j]=w.Ball(root,"膝",linen,V.zero,V.one*.072f);
            foot[j]=w.Ball(root,"履",w.Dye("33393D",5),V.zero,new V(.074f,.048f,.173f));
        }
        mantle=Node(root,"下摆");
        skirt=w.Surface("裹袍",30,64,(r,i)=>Robe(r,i,0,0));verts=skirt.vertices;
        w.Put(mantle,"月白",skirt,linen);
    }
    V Robe(int r,int i,float reach,float swing){
        float a=PI*2*i/64,t=r/29f;
        float h=Lerp(.946f,.746f,reach);
        float folds=1+.065f*Sin(9*a+2.91f*t-1.7f*reach)+.033f*Cos(17*a+6.1f*t)+.025f*swing*Sin(5*a+t);
        float radius=Lerp(.284f,.174f,t)+.038f*reach*(1-t);
        float front=Lerp(.296f+.367f*reach,.143f,t);
        float y=.033f+h*t+.011f*Sin(4*a-1.3f*t)*(1-t);
        float z=.011f+.112f*reach*t+.011f*reach*(1-t)+.068f*reach*Sin(t*PI)-swing*.036f*(1-t);
        return new V(radius*Sin(a)*folds,y,z+front*Cos(a)*folds);
    }
    public void Pose(float frame,float reach,float silk,Vector3 point,float scale){
        root.position=point;root.rotation=Q.Euler(0,-77,0);root.localScale=V.one*scale;
        float g=Clamp01(reach),s=Sin(.048f*frame);
        spine.localPosition=new V(0,.934f-.20f*g+.006f*s,.025f+.106f*g);
        spine.localRotation=Q.Euler(2+11*reach,-13+10*g,1.2f*s);
        head.localRotation=Q.Euler(-4-19*reach,6-7*g,2);
        for(int j=0;j<13;j++)locks[j].localRotation=Q.Euler(4+silk*(32+7*Sin(j*.9f+.117f*frame)),2*Sin(j*.81f+frame*.064f),3*Cos(frame*.1f+j));
        for(int r=0;r<30;r++)for(int i=0;i<64;i++)verts[r*64+i]=Robe(r,i,g,silk);
        skirt.vertices=verts;skirt.RecalculateNormals();skirt.RecalculateBounds();
        for(int j=0;j<2;j++){
            float side=j*2-1;
            ribbons[j].localRotation=Q.Euler(18+silk*58,0,8*side);
            float step=g;
            foot[j].localPosition=new V(side*.121f,.049f+.069f*Sin(PI*step),.037f+side*Lerp(.115f,.402f,step));
            foot[j].localRotation=Q.Euler(0,j==1?6:-44,0);
            V hip=spine.TransformPoint(new V(.093f*side,-.019f,-.024f));
            V ankle=foot[j].TransformPoint(new V(0,.035f,-.036f));
            V knee=Joint(hip,ankle,.441f*scale,.432f*scale,root.rotation*(F+.08f*side*R));
            knees[j].position=knee;
            Span(leg[j],hip,knee,root.forward);Span(shin[j],knee,ankle,root.forward);
            leg[j].localScale=new V(1,V.Distance(hip,knee)/scale,1);
            shin[j].localScale=new V(1,V.Distance(knee,ankle)/scale,1);
            V shoulder=spine.TransformPoint(new V(.19f*side,.28f,0));
            V rest=j==0?new V(-.24f,1.006f,.526f):new V(.25f,1.04f,.392f);
            V push=new V(.138f*side,1.194f+.044f*side,.798f+.023f*side);
            V wrist=root.TransformPoint(V.Lerp(rest,push,g));
            wrist=shoulder+V.ClampMagnitude(wrist-shoulder,.613f*scale);
            V joint=Joint(shoulder,wrist,.327f*scale,.287f*scale,root.rotation*(side*R*.5f-U*.74f));
            elbow[j].position=joint;
            Span(upper[j],shoulder,joint,root.forward);Span(fore[j],joint,wrist,root.right);
            upper[j].localScale=new V(1,V.Distance(shoulder,joint)/scale,1);
            fore[j].localScale=new V(1,V.Distance(joint,wrist)/scale,1);
            palm[j].position=wrist;palm[j].localRotation=Q.Euler(-3-16*g,4*side*(1-g),-11*side);
            cuff[j].position=joint;
            V axis=wrist-joint;
            cuff[j].rotation=Q.LookRotation(axis.normalized,U);
        }
    }
}
}
