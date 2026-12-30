using UnityEngine;
using UnityEditor;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1.Ed {
public static partial class Author {

    static void WardPosition(Score s,bool ally){
        RecoveryPosition(s,ally);
        if(s.Falling){
            s.frameCentre.y=1.186f;s.verticalSpan=ally?3.13f:2.951f;
            s.heroAim.y=1.18f;s.heroFov=ally?34:35;
        }
    }
    static void Ward(Score s,AnimationClip clip){
        // Preserve the three shared loops and two shared showers. The stance, wrist release,
        // breathing and lead into the next instruction are acting choices, not extra hit events.
        int id=s.key;
        bool calm=id==1006,weight=id==1008,sway=id==1012,fast=id==1013,protect=id==1015;
        string name=calm?"冰心诀":weight?"天罡战气":sway?"醉仙望月步":fast?"仙风云体术":"真元护体";
        string k=calm?"bing":weight?"gang":sway?"zui":fast?"feng":"protect";
        int spell=calm?307:weight?311:sway?390:fast?393:310;
        int ms=calm?3950:weight?3990:sway?4110:fast?4070:2090;
        string first=calm?"定睛":weight?"压实后脚":sway?"用前脚试重":fast?"松踝":"稳住腰背";
        string receipt=calm?"健康目标无异常":weight?"勇计数七":sway?"双击计数五":fast?"身法计数九":"护体计数九";
        if(s.Falling){
            Timing(s,name,k+"_base",spell,ms,118,86,133,150,163,
                first+"|进身|拢手|前指|头顶显点|银灰展开|转赭色|散至发边|肩侧再亮|错落下行|腰际余点|退尽|本人泛白|"+receipt+"|撤步|立稳",
                new[]{8,32,43,58,60,68,72,80,86,92,102,108,118,132,146,157},0);
        }else{
            Timing(s,name,k+"_base",spell,ms,118,78,133,150,163,
                first+"|前移|合诀|前指|本人首圈|亮边增厚|内圈收|两层交替|外圈张满|归并|收至胸腰|散尽|本人泛白|"+receipt+"|撤步|立稳",
                new[]{8,32,43,58,60,66,72,78,86,94,102,108,118,132,146,157},0);
        }
        WardPosition(s,false);Base(s,clip);
        float bow=calm?3.7f:weight?8.8f:sway?6.7f:fast?7.1f:5.36f;
        float pulse=calm?.17f:weight?.75f:sway?.52f:fast?.28f:.62f;
        Track(clip,"breath",0,-.21f,25,.04f,38,.64f,53,.92f,62,.13f-pulse,69,.06f-pulse*.76f,
            80,.06f,91,calm?.51f:weight?-.23f:.24f,103,sway?-.28f:.47f,118,.54f-pulse,132,-.14f,148,.29f,163,.085f);
        Track(clip,"bow",0,1,24,1.4f,32,4.9f,41,protect?.8f:-1.1f,52,calm?-1.8f:-2.4f,62,bow+.93f,
            69,bow-.51f,80,bow,92,bow-(sway?1.4f:.5f),108,bow-.6f,119,bow*.84f,139,bow*.77f,152,-.32f,163,.28f);
        Track(clip,"transfer",0,0,23,.074f,35,.28f,44,.06f,52,.12f,61,.72f+pulse*.34f,70,.67f+pulse*.15f,
            83,sway?.48f:.63f,95,sway?.81f:.67f,108,sway?.61f:.58f,119,.54f+pulse*.22f,138,fast?.71f:.57f,151,0,163,0);
        Track(clip,"turn",0,0,27,4,37,protect?9:14,47,sway?21:17,53,5,60,weight?-24:-20,68,-17,81,sway?-14:-17,
            98,sway?-20:-16,118,calm?-14:-17,140,-15,152,sway?4:2,163,0);
        Track(clip,"wrist",0,0,41,.003f,55,calm?.009f:.018f,60,.023f,66,-.003f,75,.006f,84,0,100,sway?.012f:.004f,
            118,weight?-.012f:0,137,0,147,fast?-.044f:-.029f,163,0);
        Track(clip,"wind",0,0,32,.13f,45,.021f,56,0,64,.097f+pulse*.095f,78,fast?.265f:.079f,
            86,fast?.4f:.091f,96,fast?.26f:.053f,113,.04f,129,0,149,fast?.16f:.083f,163,0);
        Track(clip,"follow",0,0,31,-.34f,44,.19f,57,-.24f,65,.58f+pulse*.48f,77,-.09f,88,.21f,
            99,sway?-.31f:.093f,118,.15f,139,.057f,152,fast?-.56f:-.31f,163,0);
        if(fast){
            Track(clip,"rightLift",0,0,25,0,29,1.04f,34,0,146,0,149,.89f,154,0,163,0);
            Track(clip,"leftLift",0,0,32,0,37,.84f,42,0,140,0,144,.76f,148,0,163,0);
        }
        Track(clip,"reaction",0,0,108,0,118,.43f,125,.28f,132,0,163,0);
    }
}
}
