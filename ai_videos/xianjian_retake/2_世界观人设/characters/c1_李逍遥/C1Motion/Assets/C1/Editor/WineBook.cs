using UnityEngine;
using UnityEditor;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1.Ed {
public static partial class Author {
    static void ComposeWine(Score s,AnimationClip clip){
        if(Branch=="dry"){EmptyCup(s,clip);return;}
        Timing(s,"酒神","g542_a",370,17380,165,117,239,296,312,
           "选定|进身|手近脸|泛白|渐显|开襟|托住酒器|仰首|举高|落势Ⅰ|落势Ⅱ|半壳|碎片|第一圈|第二圈|外扩|静止|双敌反应|敌先退|空阵|我方显回|本人归位|回稳",
           new[]{8,32,43,55,63,76,92,117,123,124,125,126,128,132,142,152,163,166,187,239,263,296,309},2,126,42);
        s.origin=new V(1.87f,0,-.33f);s.mark=new V(-2.218f,0,-.59f);
        s.support=new[]{new V(-1.20f,0,1.02f)};
        s.emergence=new V(.19f,0,.53f);s.crossing=new V(.009f,.015f,.68f);
        s.frameCentre=new V(.12f,1.97f,0);s.verticalSpan=5.47f;
        s.heroCamera=new V(1.59f,1.82f,-8.44f);
        s.heroAim=new V(.55f,2.037f,.28f);s.heroFov=34;
        s.variant="two_targets";
        Invocation(s,clip,80,240,296);
        Track(clip,"bloom",0,0,58,0,63,.12f,82,.61f,116,1,239,1,256,.72f,279,.23f,296,0,s.end,0);
        Track(clip,"accent",0,0,116,0,120,.22f,122.8f,1,123.3f,.99f,125.8f,.55f,130,.28f,242,.24f,295,0,s.end,0);
        Track(clip,"resolve",0,0,122.41f,0,123.07f,.042f,124,.27f,125,.716f,125.8f,1,127,1.03f,133,.984f,142,1,s.end,1);
        Track(clip,"close",0,0,121,0,124,.31f,127,.93f,130,.81f,134,1,140,.64f,151,.58f,170,.37f,230,.31f,269,.25f,296,.14f,s.end,0);
    }
}
}
