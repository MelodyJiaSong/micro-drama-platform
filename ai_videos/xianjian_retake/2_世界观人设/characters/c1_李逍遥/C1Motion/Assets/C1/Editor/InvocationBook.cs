using UnityEngine;
using UnityEditor;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1.Ed {
public static partial class Author {
    // Opening beats are shared with the long-form apparition casts; the end of the pose and fade are specific to each skill.
    static void Invocation(Score s,AnimationClip clip,float fadeOut,float beginReturn,float endReturn){
        float e=s.end,hit=s.impact;
        Track(clip,"travel",0,0,25,0,32,.56f,41,.98f,50,1,fadeOut,1,fadeOut+16,.34f,fadeOut+27,0,e,0);
        Track(clip,"rightStep",0,0,25,0,34,1,fadeOut+16,1,fadeOut+24,0,e,0);
        Track(clip,"leftStep",0,0,31,0,41,1,fadeOut+8,1,fadeOut+18,0,e,0);
        Track(clip,"rightLift",0,0,25,0,29,1,34,0,fadeOut+16,0,fadeOut+20,.69f,fadeOut+24,0,e,0);
        Track(clip,"leftLift",0,0,31,0,36,.82f,41,0,fadeOut+8,0,fadeOut+13,.67f,fadeOut+18,0,e,0);
        Track(clip,"gather",0,0,30,.04f,39,.95f,45,1,fadeOut+3,1,fadeOut+24,.26f,fadeOut+29,0,e,0);
        Track(clip,"send",0,0,41,0,53,.024f,69,.06f,fadeOut+7,.022f,fadeOut+22,0,e,0);
        Track(clip,"transfer",0,0,24,.09f,35,.34f,42,.127f,64,.18f,fadeOut+16,.1f,fadeOut+29,0,e,0);
        Track(clip,"turn",0,0,32,7,39,15,54,18,fadeOut+3,16,fadeOut+22,-6,fadeOut+35,2,beginReturn,0,e,0);
        Track(clip,"bow",0,0,29,3.4f,41,-2,59,-4,fadeOut+3,-2,fadeOut+21,3,fadeOut+36,.12f,e,0);
        Track(clip,"breath",0,-.43f,28,.15f,41,.72f,60,.95f,fadeOut+.1f,.54f,hit,-.64f,beginReturn,-.14f,endReturn,.14f,e,0);
        Track(clip,"follow",0,0,32,-.47f,41,.25f,61,-.06f,fadeOut+.3f,.22f,hit,.62f,beginReturn,.29f,endReturn,-.09f,e,0);
        Track(clip,"wind",0,0,35,.1f,65,.43f,fadeOut+11,.61f,hit-13,.96f,hit+1,.66f,beginReturn,.31f,endReturn,.045f,e,0);
        Track(clip,"reaction",0,0,hit-.15f,0,hit+2,.43f,hit+5,.16f,hit+9,.32f,hit+13,.09f,hit+17,0,e,0);
        Track(clip,"wrist",0,0,49,.021f,fadeOut,.014f,hit,0,e,0);
        Track(clip,"focus",0,1,43,1,53,.74f,62,.38f,fadeOut,0,beginReturn,0,beginReturn+16,.28f,endReturn-18,.66f,endReturn,1,e,1);
    }
    static void ComposeHeaven(Score s,AnimationClip clip){
        Timing(s,"天剑","tian_base",348,2130,166,144,183,241,253,
        "选定|进身|起咒|泛白|初显|黄光|单剑成形|悬停|降色|钢色|出剑|掠入后排|连过两靶|掠过中排|离开左上缘|三处反应|显回|归位|回稳",
        new[]{8,32,43,55,61,70,89,108,132,144,147,152,154,156,163,168,210,241,251},3,146,42);
        s.origin=new V(1.79f,0,-.50f);
        s.mark=new V(-2.55f,0,.56f);
        s.support=new[]{new V(-1.54f,0,1.88f),new V(-.147f,0,2.44f)};
        s.emergence=new V(.76f,1.061f,-.535f);
        s.crossing=new V(.41f,1.35f,.211f);
        s.frameCentre=new V(0,1.52f,.10f);s.verticalSpan=5.36f;s.wideFocalLength=94;
        s.heroCamera=new V(-.82f,4.08f,-9.31f);s.heroAim=new V(.51f,1.13f,.19f);s.heroFov=31.5f;
        s.variant="steel";s.bladeScale=1;
        Invocation(s,clip,88,184,241);
        Track(clip,"bloom",0,0,59,0,65,.54f,73,.94f,87,1,119,1,133,.34f,143,.07f,145,0,s.end,0);
        Track(clip,"accent",0,0,60,.14f,72,.53f,88,1,119,1,132,.48f,141,0,s.end,0);
        Track(clip,"resolve",0,0,146.3f,0,163.8f,7,165.7f,7.76f,s.end,8);
        var prop=EditorCurveBinding.FloatCurve("",typeof(Cues),"resolve");
        var move=AnimationUtility.GetEditorCurve(clip,prop);
        for(int j=0;j<move.length;j++){
            AnimationUtility.SetKeyLeftTangentMode(move,j,AnimationUtility.TangentMode.Linear);
            AnimationUtility.SetKeyRightTangentMode(move,j,AnimationUtility.TangentMode.Linear);
        }
        AnimationUtility.SetEditorCurve(clip,prop,move);
    }
}
}
