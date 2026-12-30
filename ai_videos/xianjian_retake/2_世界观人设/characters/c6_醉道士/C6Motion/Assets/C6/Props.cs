using UnityEngine;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
using static C6.Math3;

namespace C6 {
public struct Blade {
    public V grip,axis;
    public float size,angle;
    public Blade(V origin,V dir,float k=1,float roll=0){grip=origin;axis=Dir(dir,Y);size=k;angle=roll;}
    public V tip=>grip+axis*(.90f*size);
    public V pommel=>grip-axis*(.149f*size);
    public void Build(Part m,bool arc=false) {
        if(size<.003f)return;
        var q=Axis(axis)*Q.Euler(0,angle,0);
        V side=q*X*size,w=side*(arc?.036f:.028f),n=q*Z*(size*.012f);
        V root=grip+axis*(.116f*size);
        var glint=arc?Col(0xe2faff):Col(0xdeedf1);
        m.Rod(pommel,root,.017f*size,.015f*size,Tea,9,1,.59f);
        m.Box(pommel,P(.058f,.03f,.043f)*size,Brass,q,2,.71f);
        for(int j=0;j<3;j++)
            m.Rod(grip+axis*((.047f*j-.091f)*size),grip+axis*((.047f*j-.079f)*size),.018f*size,.018f*size,Brass,8,2,.63f);
        m.Box(root-axis*(.014f*size),P(.175f,.026f,.059f)*size,Brass,q,2,.65f);
        m.Box(root,P(.072f,.05f,.041f)*size,Brass,q,2,.66f);
        for(int i=-1;i<=1;i+=2) {
            m.Rod(root+side*(i*.06f),root+side*(i*.092f)-axis*(.031f*size),.02f*size,.006f*size,Brass,7,2,.67f);
            V a=root+n*i,d=V.Lerp(tip,root,.186f)+n*i*.66f;
            for(int j=-1;j<=1;j+=2){
                V k=root+w*j,h=V.Lerp(tip,root,.186f)+w*(.78f*j);
                var c=i==j?glint:(arc?Col(0x78c8ea):Col(0x92b3c9));
                m.Quad(k,h,d,a,c,arc?3:2,.88f+(j==1?.1f:-.01f));
                m.Quad(d,h,tip,tip,c,arc?3:2,.95f);
            }
        }
        m.Rod(root,tip,.006f*size,.0016f*size,Steel,6,2);
    }
}
public static class Props {
    public static void Flask(Part m,V neck,Q r,float k=1,bool tie=true) {
        V O(float y)=>neck+r*P(0,y*k);
        m.Ell(O(-.107f),P(.051f,.052f,.051f)*k,Pith,r,16,10,1,.78f);
        m.Ell(O(-.046f),P(.035f,.037f,.035f)*k,Col(0xb65e34),r,14,8,1,.8f);
        m.Rod(O(-.063f),O(-.073f),.028f*k,.032f*k,Tea,12);
        m.Rod(O(-.029f),O(.009f),.018f*k,.01f*k,Pith,11);
        m.Rod(O(-.002f),O(.008f),.018f*k,.018f*k,Brass,11,2);
        m.Rod(O(.008f),O(.016f),.009f*k,.010f*k,Tea,10);
        if(tie)m.Thread(O(-.072f)+r*X*.03f*k,O(-.119f)+r*X*.073f*k,O(-.143f)+r*X*.049f*k,.004f*k,.0019f*k,Cord);
    }
    public static void Wear(Part m,Body b) {
        V a=b.hips+b.yaw*P(.192f,.024f,-.104f);
        V shoulder=b.top+b.chest*P(.131f,.046f,-.01f);
        V front=b.top+b.chest*P(.166f,-.021f,-.127f),rear=b.top+b.chest*P(.15f,-.014f,.121f);
        m.Thread(a,front-.021f*Y,front,.008f,.009f,Cord);
        m.Thread(front,shoulder+b.chest*P(.006f,.059f,0),rear,.009f,.008f,Cord);
        V tail=b.hips+b.yaw*P(.175f,.056f,.081f);
        m.Thread(rear,b.hips+b.chest*P(.211f,.238f,.13f),tail,.008f,.008f,Cord);
        m.Thread(tail,b.hips+b.yaw*P(.229f,-.023f,-.018f),a,.008f,.008f,Cord);
        m.Ball(a,.018f,Cord);
        Flask(m,a,b.yaw*Q.Euler(8+4*S(b.time*4),5,9+6*S(b.time*2)),1.1f);
    }
    public static void Held(Part m,Body b,float sip,float rest=0) {
        V mouth=b.head+b.look*P(.013f,-.059f,-.098f);
        V top=b.palmL+b.look*Y*.021f;
        top=V.Lerp(top,mouth,sip);
        Q rot=Q.Slerp(b.yaw*Q.Euler(5,0,-12+11*S(b.time)),b.look*Q.Euler(114,-27,4),sip);
        rot=Q.Slerp(rot,b.yaw*Q.Euler(90,0,0),rest);
        Flask(m,top,rot,1.33f);
        m.Thread(top,top+b.yaw*P(.106f,-.21f+.189f*rest,.031f),top+b.yaw*P(.108f,-.244f+.184f*rest,-.103f),.006f,.003f,Cord);
    }
    public static void WhitePot(Part m,Body b,V handle,float tip) {
        var color=Col(0xf9f1de);
        var q=b.yaw*Q.Euler(0,-49*tip,-38*tip);
        var center=handle+q*P(.076f,-.033f,0);
        V O(float x,float y,float z=0)=>center+q*P(x,y,z);
        m.Ell(center,P(.074f,.079f,.068f),color,q,19,12);
        m.Rod(O(0,.035f),O(0,.099f),.044f,.024f,color,15);
        m.Rod(O(0,.09f),O(0,.103f),.035f,.035f,Brass,16,2);
        m.Ell(O(0,.104f),P(.035f,.012f,.035f),color,q);
        m.Rod(O(0,-.057f),O(0,-.083f),.036f,.049f,color,17);
        m.Thread(O(-.052f,-.016f),O(-.153f,.015f),O(-.024f,.073f),.01f,.01f,color,11);
        m.Thread(O(.045f,.005f),O(.102f,.044f),O(.105f,.081f),.018f,.012f,color,8);
        m.Rod(O(.105f,.081f),O(.105f,.076f),.008f,.008f,Tea);
        m.Thread(O(-.01f,-.02f,-.066f),O(.014f,.013f,-.082f),O(.033f,.032f,-.058f),.003f,.002f,Pith);
    }
    public static void Crock(Part m,V p,float k=1) {
        var o=p-.078f*Y*k;
        m.Ell(o,P(.077f,.081f,.077f)*k,Col(0x86421d),Q.identity,15,9,1,.78f);
        m.Rod(o+.055f*Y*k,p+.004f*Y*k,.038f*k,.042f*k,Tea,14,1,.73f);
        m.Ell(p,P(.05f,.017f,.05f)*k,Col(0xb04728),Q.identity,12,7,1,.77f);
        m.Rod(p-Y*.01f*k,p-Y*.02f*k,.045f*k,.045f*k,Bone,12);
    }
    public static void Transfer(Part m,V left,V right,V center,float crouch,float pitch,V trayForward=default) {
        var cloth=Col(0x356776);
        V hip=center+Y*(.913f-.334f*crouch);
        V shoulder=hip+P(.109f+.133f*pitch,.445f-.051f*pitch-.134f*crouch);
        V skull=shoulder+P(.055f+.044f*pitch,.206f-.036f*crouch);
        m.Rod(hip,shoulder,.158f,.176f,cloth,16,1,.67f);
        m.Ell(hip,P(.158f,.124f,.168f),cloth,Q.identity);
        m.Ell(shoulder,P(.142f,.101f,.193f),cloth,Q.identity);
        m.Rod(shoulder,skull,.074f,.075f,Skin,10,0,.77f);
        m.Ell(skull,P(.11f,.14f,.094f),Skin,Q.identity);
        m.Ell(skull+P(-.047f,.057f),P(.094f,.115f,.099f),Hair,Q.identity);
        m.Ball(skull+P(.101f,-.007f),.017f,Skin);
        for(int side=-1;side<=1;side+=2){
            V foot=center+P(side*.045f,.076f,side*.168f);
            V upper=hip+Z*(side*.092f);
            V knee=Joint(upper,foot,P(1,.02f,side*.28f),.451f,.449f);
            m.Rod(upper,knee,.112f,.086f,cloth,12,1,.67f);
            m.Ball(knee,.083f,cloth);
            m.Rod(knee,foot,.076f,.055f,Ink,12,1,.71f);
            m.Ell(foot+P(.046f,-.021f),P(.129f,.058f,.062f),Ink,Q.identity);
            V origin=shoulder+Z*(side*.161f);
            V p=side>0?left:right;
            V elbow=Joint(origin,p,P(-.155f,-1,side*.47f),.326f,.354f);
            V d=Dir(elbow-p,-X);
            m.Ball(origin,.083f,cloth);
            TakeHand(m,p,d,elbow,origin,trayForward);
        }
    }
    static void TakeHand(Part m,V p,V d,V elbow,V origin,V trayForward=default) {
        m.Rod(origin,elbow,.079f,.085f,Col(0x215862),12,1,.67f);
        m.Ball(elbow,.085f,Col(0x215862),0,.69f);
        m.Rod(elbow,p+d*.096f,.087f,.071f,Col(0x427582),12,1,.7f);
        m.Rod(p+d*.136f,p+d*.051f,.066f,.048f,Bone,12,1,.83f);
        if(trayForward.sqrMagnitude>.5f) {
            Q frame=Q.LookRotation(trayForward,Y);
            m.Ell(p,P(.035f,.025f,.041f),Palm,frame,12,7,0,.83f);
            for(int j=0;j<4;j++){
                V basept=p+frame*X*((j-1.5f)*.015f);
                m.Thread(basept+trayForward*.019f,basept+trayForward*.035f+.008f*Y,basept+trayForward*.05f+.015f*Y,.009f,.007f,Palm);
            }
            return;
        }
        m.Ell(p,P(.04f,.065f,.031f),Palm,Axis(d),11,6,0,.83f);
        var side=Dir(V.Cross(Y,d),Z);
        for(int i=-1;i<3;i++){
            V a=p+side*(i*.016f-.008f);
            m.Thread(a,a-d*.071f,a-d*.076f+Y*.022f,.01f,.007f,Palm);
        }
    }
    public static void Altar(Part m,Part glow,float t,bool plain) {
        V center=P(-.283f,0,-.399f);
        var cloth=Col(0xdeb341);
        m.Disk(center,.325f,.095f,Tea,.7f);
        m.Rod(center+.071f*Y,center+.797f*Y,.146f,.196f,Tea,19,1,.72f);
        m.Disk(center+.759f*Y,.493f,.066f,cloth,.83f);
        V o=center+Y*.828f;
        for(int i=0;i<2;i++){
            for(int j=0;j<54;j++){
                float v=TAU*j/54;
                var p=V3(v)*(.483f+i*(.025f+.016f*S(v*13)));
                m.Vertex(o+p-i*Y*(.34f+.041f*S(5*v)+.018f*S(v*13+t*4)),cloth,1,.81f);
            }
        }
        m.Stitch(54);
        var hub=o+P(-.25f,0,-.135f);
        m.Ell(hub+Y*.045f,P(.107f,.058f,.107f),Col(0x87663b),Q.identity,16,9,2,.63f);
        for(int j=-1;j<=1;j++){
            V end=hub+P(j*.028f,.285f,.021f);
            m.Stick(hub+P(j*.019f,.05f,.0f),end,.0037f,Tea,.66f);
            if(!plain)for(int k=0;k<11;k++) {
                float u=k/11f;
                glow.Mist(end+P(u*(.082f+.026f*S(t*3+3*u)),.35f*u),X*(.013f+.031f*u),Y*.097f,Col(0xcfdae0,.17f*(1-u)),8);
            }
        }
        foreach(var p in new[]{o+P(-.034f,0,-.386f),o+P(-.397f,0,.073f)}){
            m.Rod(p,p+Y*.178f,.023f,.022f,Rust,11,0,.7f);
            m.Ell(p+Y*.197f,P(.011f,.033f,.011f),Col(0xffd38a),Q.identity,9,6,3);
            if(!plain)glow.Mist(p+Y*.2f,X*.14f,Y*.135f,Col(0xffbe74,.42f));
        }
        m.Box(o+P(-.183f,.002f,.121f),P(.12f,.005f,.206f),Bone,Q.Euler(0,22,0));
        for(int j=0;j<3;j++)m.Ball(o+P(.08f*j-.203f,.042f,-.268f+.013f*j),.042f,Col(0xd57431),0,.68f);
    }
    public static V V3(float a)=>X*C(a)+Z*S(a);
}
}
