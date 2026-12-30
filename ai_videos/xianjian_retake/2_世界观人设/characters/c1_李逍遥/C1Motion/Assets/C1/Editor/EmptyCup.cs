using UnityEngine;
using UnityEditor;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1.Ed {
public static partial class Author {
    // Discrete no-wine outcome. The message belongs to the game recording, not to the character.
    static void EmptyCup(Score s,AnimationClip c){
        Timing(s,"酒神","wine_34_empty",370,82570,117,64,119,137,142,
            "库存无酒|仍可确认|进身|双臂近脸右指抬起|报错开始|提示已全|中止蓄势|停留|字退|落手|退步|回稳",
            new[]{8,19,33,40,41,51,64,108,119,125,131,137},3,40,39);
        s.variant="dry";
        s.origin=new V(1.52f,0,-.37f);s.mark=new V(-2.21f,0,-.47f);
        s.support=new[]{new V(-1.46f,0,.86f),new V(-.51f,0,1.54f)};
        s.emergence=V.up*1.3f;s.crossing=V.zero;
        s.frameCentre=new V(-.09f,1.08f,.07f);s.verticalSpan=2.97f;
        s.heroCamera=new V(-.61f,1.45f,-2.34f);s.heroAim=new V(1.045f,1.10f,-.36f);s.heroFov=40;
        s.stepLength=.267f;
        Track(c,"travel",0,0,25,0,32,.64f,41,1,120,1,128,.53f,136,0,s.end,0);
        Track(c,"rightStep",0,0,25,0,33,1,128,1,137,0,s.end,0);
        Track(c,"leftStep",0,0,31,0,40,1,120,1,130,0,s.end,0);
        Track(c,"rightLift",0,0,25,0,29,1,34,0,128,0,132,.66f,137,0,s.end,0);
        Track(c,"leftLift",0,0,31,0,35,.83f,40,0,120,0,125,.62f,130,0,s.end,0);
        Track(c,"gather",0,0,29,.041f,39,.98f,44,1,69,.975f,99,.967f,118,.97f,126,.279f,133,0,s.end,0);
        Track(c,"send",0,0,s.end,0);
        Track(c,"transfer",0,0,24,.09f,35,.34f,43,.084f,53,.12f,93,.115f,119,.079f,127,.14f,136,0,s.end,0);
        Track(c,"turn",0,0,31,6,41,17,50,16.5f,108,15.5f,119,15,133,-4,s.end,0);
        Track(c,"bow",0,0,29,2.9f,41,-1.8f,53,-1,73,.24f,117,.42f,128,3,138,.2f,s.end,0);
        Track(c,"breath",0,-.43f,27,.11f,41,.68f,55,.71f,86,-.71f,120,.1f,133,-.32f,s.end,0);
        Track(c,"follow",0,0,32,-.47f,41,.25f,61,-.06f,116,.09f,125,.42f,137,-.17f,s.end,0);
        Track(c,"wind",0,0,34,.05f,42,.18f,67,.03f,115,.015f,125,.13f,135,.05f,s.end,0);
        Track(c,"reaction",0,0,s.end,0);
        Track(c,"wrist",0,0,s.end,0);
    }
}
}
