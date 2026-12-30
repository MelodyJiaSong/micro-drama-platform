using UnityEngine;
using V=UnityEngine.Vector3;
namespace C1.Ed {
public static partial class Author {
    static void Consequence(Score s,AnimationClip clip){
        s.origin=new V(0,0,0);s.mark=new V(-2.8f,0,.61f);
        s.frameCentre=new V(0,.92f,0);s.verticalSpan=2.34f;
        s.heroCamera=new V(-1.49f,1.36f,-3.604f);s.heroAim=new V(0,1.09f,0);s.heroFov=33;
        s.crossing=new V(0,1.28f,.232f);
        void Key(string field,params float[] values){Track(clip,field,values);}
        if(s.key>=2008){Inn(s,clip);return;}
        switch(s.key){
        case 2004:
            Timing(s,"力竭倒地","strike128_a",0,15470,26,55,70,88,96,
                "余力|威胁靠近|抬手|白闪|卸力|失去支撑|屈膝|向前扑倒|手掌撑住|伏低|仍在地上",
                new[]{2,16,23,26,31,39,47,55,63,70,88},0,23,16);
            s.crossing=new V(0,.54f,.57f);s.stepLength=.233f;
            s.frameCentre=new V(-.19f,.92f,0);s.heroAim=new V(-.24f,.632f,0);
            Key("travel",0,0,19,.31f,27,.37f,34,-.94f,45,-.61f,55,.25f,69,1,96,1);
            Key("gather",0,0,12,.03f,23,1,32,.551f,46,0,96,0);
            Key("send",0,0,25,0,31,1,36,.85f,44,.05f,50,0,96,0);
            Key("bow",0,0,32,0,40,.392f,50,1,59,.65f,73,.11f,96,.09f);
            Key("follow",0,0,39,0,46,.089f,55,.59f,62,.965f,65,1,69,.974f,77,1,96,1);
            Key("close",0,0,24,0,26,1,30,.21f,41,.47f,53,.73f,68,1,96,1);
            Key("bloom",0,0,25,0,26,1,28,.17f,31,0,96,0);
            break;
        case 2005:
            s.mark=new V(-2.64f,0,-1.48f);
            Timing(s,"止血草自用","items128_a",0,3870,49,55,66,78,90,
                "指令|选草|看自己|从腰间取出|握住|掌心贴近|短亮|手指合拢|松手|警觉",
                new[]{1,9,19,33,39,49,55,66,78,89},0,33,19);
            s.stepLength=.069f;
            Key("travel",0,0,12,.065f,33,.6f,55,.94f,66,.55f,84,0,90,0);
            Key("gather",0,0,15,.14f,24,1,36,.405f,46,0,90,0);
            Key("send",0,0,24,0,35,.52f,45,.94f,52,1,64,.93f,75,.32f,83,0,90,0);
            Key("wrist",0,0,19,0,27,.87f,40,.51f,55,.26f,63,1,74,.54f,83,0,90,0);
            Key("bloom",0,0,39,0,53,1,59,.86f,70,0,90,0);
            Key("close",0,0,55,0,58,.77f,63,0,90,0);
            break;
        case 2006:
            Timing(s,"退走未成","flee128_a",0,5150,45,51,63,74,81,
                "同伴受威胁|看敌人|退走指令|连退|失足|俯身|手近地|起身|再站定|同伴出手",
                new[]{2,13,23,32,39,45,51,58,66,74},0,32,13);
            s.stepLength=.706f;s.frameCentre=new V(-.045f,.92f,-.261f);s.crossing=new V(0,1.11f,.19f);
            Key("turn",0,0,8,0,22,.48f,32,.912f,42,1,51,.93f,58,.51f,69,0,81,0);
            Key("travel",0,0,15,-.027f,24,.148f,37,.607f,46,.972f,49,1,57,.791f,62,.471f,69,.086f,74,0,81,0);
            Key("rightStep",0,0,18,0,31,.495f,38,.495f,42,.864f,45,1,57,1,69,0,81,0);
            Key("leftStep",0,0,31,0,38,1,50,1,57,0,81,0);
            Key("rightLift",0,0,18,0,24,.062f,31,0,38,0,40,.079f,45,0,57,0,63,.119f,69,0,81,0);
            Key("leftLift",0,0,31,0,34,.11f,38,0,50,0,54,.094f,57,0,81,0);
            Key("send",0,0,16,0,28,.81f,38,-.86f,45,.91f,52,.48f,59,-.71f,68,.258f,75,0,81,0);
            Key("bow",0,0,20,.4f,33,.31f,46,.64f,51,1,62,.17f,76,0,81,0);
            Key("close",0,0,46,0,48,.78f,52,0,81,0);
            break;
        case 2007:
            s.mark=new V(-2.79f,0,-1.05f);
            Timing(s,"战后收势","fu_win",0,13396,34,43,62,72,81,
                "余势|站稳|确认前方|回到原位|留一拍|出气|眼望同伴|松肩|接下一场",
                new[]{1,10,20,28,34,43,54,62,80},0,28,10);
            s.stepLength=.073f;
            Key("travel",0,.38f,12,.92f,25,.758f,40,.571f,61,.182f,74,0,81,0);
            Key("gather",0,1,12,.86f,28,.64f,40,.49f,57,.11f,78,0,81,0);
            Key("turn",0,0,33,0,47,.79f,54,1,60,.97f,74,.13f,81,0);
            Key("close",0,0,32,0,35,.92f,40,0,81,0);
            break;
        default:throw new System.ArgumentException("No consequence "+s.key);
        }
    }
}
}
