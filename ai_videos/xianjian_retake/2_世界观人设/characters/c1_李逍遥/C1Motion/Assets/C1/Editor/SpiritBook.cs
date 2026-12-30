using UnityEngine;
using UnityEditor;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1.Ed {
public static partial class Author {
    static void SpiritStep(Score s,AnimationClip clip){
        // The young man initiates and dissolves at a raised hand. The figure taking over has its own channels.
        float e=s.end;
        Track(clip,"travel",0,0,25,0,32,.56f,41,.98f,50,1,76,1,124,.83f,206,.72f,241,.4f,272,0,e,0);
        Track(clip,"rightStep",0,0,25,0,34,1,145,1,158,0,e,0);
        Track(clip,"leftStep",0,0,31,0,41,1,216,1,228,0,e,0);
        Track(clip,"rightLift",0,0,25,0,29,1,34,0,145,0,151,.8f,158,0,e,0);
        Track(clip,"leftLift",0,0,31,0,36,.82f,41,0,216,0,222,.71f,228,0,e,0);
        Track(clip,"gather",0,0,30,.05f,39,.95f,45,1,100,1,147,.96f,205,.49f,231,.07f,242,0,e,0);
        Track(clip,"send",0,0,41,0,53,.024f,69,.06f,193,.04f,218,0,e,0);
        Track(clip,"transfer",0,0,24,.084f,35,.34f,42,.127f,64,.18f,128,.13f,160,.21f,238,.04f,283,0,e,0);
        Track(clip,"turn",0,0,32,7,39,15,54,18,112,16,183,10,223,-6,266,1,e,0);
        Track(clip,"bow",0,0,29,3.4f,41,-2,59,-4,97,-2,148,1,224,2,261,.4f,e,0);
        Track(clip,"breath",0,-.43f,28,.15f,41,.72f,60,.95f,124,.51f,138,-.64f,199,-.37f,222,.14f,265,-.51f,284,.14f,e,0);
        Track(clip,"follow",0,0,32,-.47f,41,.25f,61,-.06f,80,.22f,103,0,171,-.32f,215,.66f,263,-.19f,293,.16f,e,0);
        Track(clip,"wind",0,0,35,.1f,65,.43f,122,.56f,139,1,204,.82f,243,.56f,268,.43f,282,.096f,e,0);
        Track(clip,"reaction",0,0,s.impact-.6f,0,s.impact+1.9f,.48f,s.impact+5,.11f,s.impact+9,.31f,s.impact+12,.09f,s.impact+17,0,e,0);
        Track(clip,"wrist",0,0,49,.021f,191,.013f,228,0,e,0);
        Track(clip,"focus",0,1,43,1,54,.66f,62,.35f,70,.07f,81,0,244,0,259,.2f,276,.54f,295,.88f,301,1,e,1);
        Track(clip,"bloom",0,0,58,0,63,.16f,74,.49f,98,.89f,117,1,244,1,260,.68f,278,.31f,299,0,e,0);
    }
    static void ComposeSwordSpirit(Score s,AnimationClip clip){
        Timing(s,"剑神","shen_base",363,2130,226,147,244,301,314,
            "进身前|接近|起式|退白|交接|显形|长发与衣袖|站定|蓄势|压低前送|第一组|第二组|第三组|末剑|三敌应招|余力|撤去|本人回位|回稳",
            new[]{9,33,43,54,63,75,103,117,128,133,147,179,211,224,228,240,267,301,312},3,132,42);
        s.mark=new V(-2.25f,0,-.74f);
        s.support=new[]{new V(-1.63f,0,.52f),new V(-.81f,0,1.47f)};
        s.origin=new V(1.51f,0,-.36f);
        s.emergence=new V(.58f,0,.34f);s.crossing=new V(.34f,1.08f,.32f);
        s.frameCentre=new V(-.02f,1.57f,.22f);s.verticalSpan=4.45f;
        s.heroCamera=new V(-3.71f,4.2f,-7.36f);s.heroAim=new V(.18f,1.38f,.25f);s.heroFov=34;
        // Vertical intercept, depth plane and phase (a negative value means the sword begins inside the frame).
        s.grid=new[]{new V(.48f,-.98f,.07f),new V(1.58f,.40f,.13f),
            new V(2.42f,1.19f,.03f),new V(.20f,.47f,.31f),new V(1.14f,-.82f,.25f),
            new V(2.12f,2.01f,.37f),new V(2.70f,-.06f,.48f),new V(1.29f,2.02f,.51f),
            new V(.55f,.91f,.62f),new V(1.95f,-1.17f,.71f),new V(.83f,1.50f,.82f),
            new V(2.17f,.15f,.89f),new V(1.53f,-.31f,.95f),new V(.38f,2.34f,.91f),
            new V(1.15f,1.22f,.04f),new V(1.62f,1.64f,.59f)};
        SpiritStep(s,clip);
        Track(clip,"accent",0,0,118,0,127,.015f,130,.18f,132.3f,1,135,1.045f,140,1,244,1,287,.93f,s.end,.96f);
        Track(clip,"resolve",0,0,65,0,95,.11f,117,-.04f,129,-.15f,138,.96f,145,.54f,160,.89f,173,.52f,189,.78f,205,.59f,220,.83f,246,.56f,278,.31f,s.end,0);
    }
}
}
