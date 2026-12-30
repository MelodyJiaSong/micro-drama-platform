using UnityEngine;
using UnityEditor;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1.Ed {
public static partial class Author {
    // Plate time is 50 Hz. The master clip retains pre-roll and exit handles.
    static void CloseAction(Score s,AnimationClip clip){
        switch(s.key) {
        case 1005:
            Timing(s,"飞龙探云手","long_base",377,4030,70,68,79,91,109,
                "看准腰侧|进步|提手|压髋|蹬伸|抢入|探手|贴近|近侧闪白|扣指|脱离|撤回|足跟落稳|衔接",
                new[]{7,31,43,53,58,60,64,68,70,72,78,84,93,108},2);
            s.origin=new V(1.41f,0,-.28f);s.mark=new V(-.98f,0,.04f);
            s.support=new[]{new V(-1.79f,0,1.37f)};
            s.frameCentre=new V(-.10f,1.02f,.02f);s.verticalSpan=2.82f;
            s.crossing=new V(.17f,.96f,-.22f);
            s.heroCamera=new V(.74f,1.256f,-3.77f);s.heroAim=new V(-.40f,.957f,-.13f);s.heroFov=35;
            Base(s,clip,defaultReaction:false);
            // The original jumps directly from raised arms to a low pass. The pickup and exit are
            // interpolated asymmetrically. These added knots are authored physical interpretation.
            Track(clip,"accent",0,0,49,0,56,.19f,61,.64f,66,.962f,69,1,72,.958f,76,.68f,82,.085f,86,0,109,0);
            Track(clip,"focus",0,0,53,0,58,.21f,63,.79f,68,1,70,1,73,.46f,79,.09f,85,0,109,0);
            Track(clip,"close",0,0,66,0,69,.28f,71,1,81,.84f,88,.31f,92,0,109,0);
            Track(clip,"reaction",0,0,69.7f,0,70,.085f,73,.058f,78,0,109,0);
            Track(clip,"wind",0,0,35,.17f,49,.03f,62,1.03f,72,.54f,79,-.91f,87,.32f,96,0,109,0);
            break;
        case 1007:
            Timing(s,"天师符法","fu_base",349,4030,102,97,109,122,140,
                "对准一人|提手|送|胸前显符|缺口偏移|纸黄|外展|边亮|分边|多重断环|退尽|近侧闪白|远侧仍立|撤手|回位",
                new[]{7,43,59,60,65,71,80,87,93,97,100,102,110,118,138},2);
            s.origin=new V(1.65f,0,-.47f);s.mark=new V(-1.04f,0,-.06f);
            s.support=new[]{new V(-2.25f,0,1.53f)};s.frameCentre=new V(-.18f,1.22f,.06f);
            s.verticalSpan=3.87f;s.crossing=new V(.07f,1.27f,-.773f);
            s.heroCamera=new V(1.68f,1.42f,-6.79f);s.heroAim=new V(-.31f,1.21f,-.19f);s.heroFov=31;
            Base(s,clip,defaultReaction:false);
            Track(clip,"bloom",0,0,59.9f,0,60,.04f,68,.24f,76,.413f,87,.73f,97.5f,1,99.5f,1,140,1);
            Track(clip,"accent",0,0,60,0,70,.29f,82,.58f,93,.84f,99,1,140,1);
            Track(clip,"reaction",0,0,101.4f,0,103,.344f,106,.21f,110,.049f,114,.08f,118,0,140,0);
            break;
        case 1011:
            Timing(s,"灵葫咒","hu_forest",384,19800,162,117,212,234,251,
                "看定前排|蓄|平指|浅杏色|短影生隙|右端先起|右上拔长|头端内折|弧尾将离|根部离开|短尾|聚圆|收成一点|影灭|数值|选中者泛白|开始退场|淡出|空位|同伴在场|收手|回位",
                new[]{6,44,60,70,82,93,104,112,117,123,132,138,150,157,160,162,175,194,212,220,233,249},2);
            s.origin=new V(1.69f,0,.34f);s.mark=new V(-.88f,0,-.41f);
            s.support=new[]{new V(-2.26f,0,1.412f)};
            s.frameCentre=new V(-.17f,1.71f,-.15f);s.verticalSpan=4.04f;
            s.crossing=new V(0,.98f,-.12f);
            s.heroCamera=new V(.81f,1.29f,-6.54f);s.heroAim=new V(-.29f,1.671f,-.265f);s.heroFov=33;
            Base(s,clip,defaultReaction:false);
            Track(clip,"accent",0,0,68,0,72,.09f,82,.21f,91,.29f,97,.43f,108,.845f,118,1,130,1,138,.98f,147,.81f,157,0,251,0);
            Track(clip,"resolve",0,0,117,0,122,.184f,130,.468f,138,.954f,143,1,251,1);
            Track(clip,"reaction",0,0,161.4f,0,163,.208f,166,.14f,172,0,251,0);
            break;
        case 1017:
            Timing(s,"金蝉脱壳","escape_base",392,2170,86,73,94,106,114,
                "三敌当面|先上步|举手|未退|重心换向|向右下退出|同伴随撤|仍面向敌方|近侧离开|远侧退出|敌阵保留|离场余幅",
                new[]{8,28,43,57,60,65,69,73,86,92,99,110},3);
            s.origin=new V(.67f,0,-.54f);s.mark=new V(-1.32f,0,.086f);
            s.support=new[]{new V(-1.87f,0,1.37f),new V(-.60f,0,1.645f)};
            s.frameCentre=new V(.021f,1.046f,.064f);s.verticalSpan=3.232f;
            s.heroCamera=new V(-.75f,1.35f,-6.18f);s.heroAim=new V(.71f,1.04f,-.46f);s.heroFov=36;
            s.egress=new V(-3.609f,0,-2.331f);s.companionOrigin=new V(1.679f,0,.754f);
            s.companionEgress=new V(-1.56f,0,-2.76f);s.companionSpeed=.808f;
            Base(s,clip,defaultReaction:false);
            Track(clip,"accent",0,0,56,0,60,.022f,67,.166f,75,.382f,83,.617f,91,.836f,98,1,114,1);
            Track(clip,"wind",0,0,38,.16f,56,.04f,65,-.42f,73,-.71f,79,-.56f,91,-.48f,102,.21f,114,0);
            Track(clip,"reaction",0,0,114,0);
            break;
        }
    }
    static void EmptyHaul(Score s){
        s.end=249;s.home=233;s.settle=226;
        s.beats=new[]{6,44,60,70,82,93,104,112,117,123,132,138,150,157,159,165,224,231,248};
        s.captions="看定前排|蓄|平指|浅杏色|短影生隙|右端先起|右上拔长|头端内折|弧尾将离|根部离开|短尾|聚圆|收成一点|影灭|失败提示|两者仍立|提示末|收手|回位".Split('|');
        s.origin=new V(1.638f,0,-.324f);
    }
}
}
