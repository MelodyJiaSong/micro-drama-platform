using UnityEngine;
using V=UnityEngine.Vector3;
namespace C1.Ed {
public static partial class Author {
    // Relative to THIS performance.  A PAL sprite jump is timed separately on the evidence strip.
    static void SceneWork(Score s,AnimationClip clip){
        s.origin=new V(1.155f,0,-.157f);s.mark=new V(-1.155f,0,.157f);
        s.frameCentre=new V(0,.948f,0);s.verticalSpan=2.582f;s.wideFocalLength=48;
        s.heroCamera=new V(-1.43f,1.21f,-3.865f);s.heroAim=new V(0,1.09f,0);s.heroFov=36;
        s.crossing=new V(0,1.23f,1.03f);s.bladeScale=.825f;s.stepLength=.345f;
        void Key(string field,params float[] values){Track(clip,field,values);}
        if(s.key>=2004){Consequence(s,clip);}
        else switch(s.key){
        case 2001:
            Timing(s,"拔步平斩","strike128_a",0,4110,38,38,58,81,92,
                "持剑审距|压后腿|蹬离|前脚踏实|剑尖掠衣|余锋|一人受击|收肘留锋|前脚回撤|收步|戒备",
                new[]{2,15,26,35,38,40,45,52,63,76,90},1,26,15);
            s.stepLength=.728f;s.crossing=new V(0,1.16f,1.94f);
            Key("travel",0,0,10,0,16,-.062f,26,.49f,34,.93f,40,1,45,.99f,53,.84f,61,.53f,76,.06f,84,0,92,0);
            Key("rightStep",0,0,14,0,23,.34f,34,1,52,1,62,.39f,70,0,92,0);
            Key("leftStep",0,0,22,0,32,.88f,36,1,48,1,60,0,92,0);
            Key("rightLift",0,0,14,0,25,.15f,34,0,52,0,61,.086f,70,0,92,0);
            Key("leftLift",0,0,22,0,29,.089f,36,0,48,0,55,.086f,60,0,92,0);
            Key("gather",0,0,8,0,24,1,30,.90f,40,0,92,0);
            Key("send",0,0,26,0,33,.32f,40,1,46,.925f,51,.67f,64,.24f,73,0,92,0);
            Key("follow",0,0,37,0,46,1,57,.28f,66,0,92,0);
            Key("reaction",0,0,38,0,45,.56f,50,.21f,58,.13f,68,0,92,0);
            break;
        case 2002:
            Timing(s,"后园接剑","duel128_guard",0,92366,42,42,64,80,88,
                "观望|防御已选|来者启动|托架|初搭|两锋相压|腕肘让开|后腿承重|对方抽离|守住中线|回位",
                new[]{2,11,20,33,39,42,45,51,58,71,85},1,20,11);
            s.stepLength=.158f;s.crossing=new V(0,1.323f,.61f);
            Key("travel",0,0,8,0,25,.79f,38,1,42,1,51,.064f,67,.43f,81,0,88,0);
            Key("rightStep",0,0,9,0,23,1,64,1,80,0,88,0);
            Key("rightLift",0,0,9,0,16,.045f,23,0,64,0,73,.046f,80,0,88,0);
            Key("gather",0,0,7,0,20,.74f,32,.97f,39,1,55,.81f,69,.72f,82,0,88,0);
            Key("send",0,0,12,0,17,.068f,30,.74f,42,1,48,.905f,53,.78f,68,.17f,75,0,88,0);
            Key("reaction",0,0,42,0,50,1,56,.76f,64,.31f,76,0,88,0);
            break;
        case 2003:
            Timing(s,"受击退身","strike128_a",0,6630,38,38,59,78,86,
                "敌近|防守|仰饮|白流抵近|反冲|左脚撑住|来方仍近|收腹|稳住",
                new[]{2,15,29,38,45,50,60,68,83},1,15,6);
            s.stepLength=.216f;s.crossing=new V(0,1.186f,.53f);
            Key("travel",0,0,14,0,28,.31f,38,.294f,50,-1,59,-.91f,70,-.42f,80,0,86,0);
            Key("leftStep",0,0,39,0,50,1,61,1,76,0,86,0);
            Key("leftLift",0,0,39,0,44,.059f,50,0,61,0,69,.047f,76,0,86,0);
            Key("gather",0,0,9,0,26,.91f,38,1,46,.48f,58,.71f,70,.35f,82,0,86,0);
            Key("send",0,0,8,0,22,.51f,31,.87f,38,1,48,.94f,56,.91f,60,.82f,69,0,86,0);
            Key("reaction",0,0,38,0,45,1,51,.68f,56,.72f,66,.19f,77,0,86,0);
            break;
        default:throw new System.ArgumentException("No performance "+s.key);
        }
        Key("breath",0,0,s.ready,.39f,s.peak,-.59f,s.settle,.38f,s.end,0);
        Key("wind",0,0,s.ready,.18f,s.peak,.81f,s.settle,-.17f,s.end,0);
        Key("focus",0,.35f,s.ready,.8f,s.peak,1,s.settle,.74f,s.end,.35f);
    }
}
}
