using UnityEngine;
using UnityEditor;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1.Ed {
public static partial class Author {
    static void RecoveryPosition(Score s,bool ally){
        s.targetCount=ally?1:0;
        s.origin=ally?new V(-.53f,0,-.15f):new V(.328f,0,-.06f);
        s.mark=ally?new V(1.02f,0,.30f):new V(-2.38f,0,.42f);
        s.support=new V[0];s.emergence=s.crossing=new V(.0f,.89f,0);
        s.frameCentre=ally?new V(.014f,1.03f,.04f):new V(-.064f,1.02f,0);
        s.verticalSpan=ally?2.82f:2.69f;
        s.heroCamera=ally?new V(-2.98f,1.43f,-4.015f):new V(-2.954f,1.136f,-2.871f);
        s.heroAim=ally?new V(.034f,.99f,.07f):new V(-.064f,.996f,-.04f);
        s.heroFov=ally?31:32;
    }
    static void Recovery(Score s,AnimationClip c){
        bool qi=s.key==1004,other=s.key==1010;
        if(qi){
            Timing(s,"气疗术","qi_hurt",296,10580,110,86,126,145,156,
                "立定|进身|合手|向前|第一层疏点|首次收拢|短辐条|内外两组|聚心|余点|散尽|回光|白退|加七十五|撤步|站稳",
                new[]{8,32,44,58,60,68,72,78,86,98,100,110,122,126,141,149},0);
        }else if(other){
            Timing(s,"元灵归心术","yuan_low",299,311210,120,80,134,153,164,
                "低姿同伴|进身|合掌|向前|同伴环起|环厚|收进|两圈交替|内圈消散|外围归并|淡去|受方泛白|加五百时仍低|起身前|起身与回位|站稳",
                new[]{8,33,45,58,60,66,74,80,88,96,108,120,134,144,154,162},1);
        }else{
            Timing(s,"凝神归元","ning_hurt",298,10620,120,78,134,153,164,
                "稳步|前移|抬手|半拍留力|整环初现|边缘增厚|渐缩|双环|换层|散点内收|余点|光环退净|泛白|加一百零九|撤步|归位",
                new[]{8,32,43,57,60,66,72,78,86,94,102,108,120,134,147,156},0);
        }
        RecoveryPosition(s,other);Base(s,c);
        // The same hand opening in the original is preserved. Phrasing in the actor's shoulders,
        // following breath and weight recovery are adaptations, not new spells.
        float h=s.home, end=s.end;
        Track(c,"breath",0,-.41f,23,.05f,39,.74f,55,.97f,62,.12f,70,-.16f,82,.26f,96,-.18f,
            s.impact,qi?.44f:(other?-.53f:.69f),h-6,-.14f,end,.15f);
        Track(c,"wind",0,0,31,.13f,42,.04f,56,0,63,.14f,72,.033f,82,other?.06f:.23f,100,.019f,128,0,h,.094f,end,0);
        Track(c,"transfer",0,0,23,.06f,34,.19f,44,.14f,51,.105f,61,qi?.79f:.865f,71,.70f,90,.75f,
            s.impact,qi?.62f:(other?.81f:.51f),h-11,other?.73f:.49f,h+1,0,end,0);
        Track(c,"bow",0,.5f,23,2,32,4,44,-1.65f,51,-2.5f,62,7.5f,68,5.8f,82,6.2f,
            s.impact,other?6.1f:3.94f,h-10,4,h+2,-.35f,end,.12f);
        Track(c,"wrist",0,0,53,.011f,60,.022f,65,-.006f,70,.006f,84,0,98,.009f,115,-.008f,
            h-8,0,h-3,-.039f,end,0);
        Track(c,"follow",0,0,31,-.4f,42,.24f,57,-.22f,65,.84f,76,-.12f,86,.089f,
            s.impact,.23f,h-10,.038f,h+2,-.44f,end,0);
        Track(c,"reaction",0,0,s.impact-10,0,s.impact,.58f,s.impact+5,.46f,s.impact+13,0,end,0);
        if(!qi)Track(c,"resolve",0,0,143,0,148,.073f,155,.86f,160,1);
    }
}
}