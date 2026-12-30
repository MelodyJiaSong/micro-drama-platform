using UnityEngine;
using UnityEditor;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
namespace C1.Ed {
public static partial class Author {
    internal static string Branch="";
    static void Timing(Score s,string name,string take,int spell,int start,int hit,int peak,int settle,int home,int end,
            string labels,int[] times,int count=1,int send=60,int gather=38){
        s.displayName=name;s.sourceTake=take;s.sourceSkill=spell;s.originMs=start;
        s.ready=gather;s.release=send;s.impact=hit;s.peak=peak;s.settle=settle;s.home=home;s.end=end;
        s.captions=labels.Split('|');s.beats=times;s.targetCount=count;
        s.variant="main";
    }
    static void ComposeMany(Score s,AnimationClip clip){
        // k1002. Entries are the actual resting hilt positions (game px), and first frame held on the 50 Hz action clock.
        Timing(s,"万剑诀","wan_base",346,3950,144,120,157,160,181,
            "看敌阵|两步进身|收腕|身后立剑|柄升|离开画幅|空拍|三线初入|先后落定|前后叠列|余锋|二十处柄端|数值时刻|双靶同闪|亮退|留柄|撤步|回位",
            new[]{6,32,45,60,74,88,99,108,115,120,131,140,142,144,146,153,160,179},2);
        s.origin=new V(1.68f,0,-.48f);s.mark=new V(-2.04f,0,-.31f);
        s.support=new[]{new V(-.59f,0,.69f),new V(-1.64f,0,1.57f)};
        s.frameCentre=new V(-.15f,1.27f,0);s.verticalSpan=3.877f;
        s.heroCamera=new V(-3.92f,1.33f,-5.53f);s.heroAim=new V(-.24f,1.095f,-.10f);s.heroFov=32;
        s.emergence=new V(.60f,.491f,.17f);
        s.crossing=new V(.21f,.99f,-.10f);
        s.grid=new[]{
           new V(50,112,117.5f),new V(91,95,115),new V(130,88,115),
           new V(74,88,120),new V(146,80,117.5f),
           new V(67,103,122.5f),new V(106,64,117.5f),
           new V(42,96,125),new V(58,72,122.5f),new V(114,80,122.5f),
           new V(98,112,127.5f),new V(130,48,122.5f),
           new V(82,80,127.5f),new V(122,120,130),new V(50,56,127.5f),
           new V(90,67,130),new V(67,77,132.5f),new V(114,51,132.5f),
           new V(74,48,132.5f),new V(34,104,137.5f)};
        if(Branch=="three"){
            s.variant=Branch;s.originMs=2090;s.sourceTake="wan_3";
            s.targetCount=3;s.mark=new V(-2.04f,0,-.45f);
            s.support=new[]{new V(-.68f,0,.58f),new V(-1.91f,0,1.56f)};
            s.captions[14]="三靶同闪";
        }
        Base(s,clip);
        Track(clip,"reaction",0,0,141,0,144,.16f,147,.32f,150,.12f,153,.21f,159,.05f,164,0,s.end,0);
        Track(clip,"follow",0,0,32,-.43f,42,.26f,57,-.31f,65,.82f,76,-.3f,89,.25f,100,0,111,-.21f,120,.86f,130,.44f,150,.16f,164,-.54f,s.end,0);
        Track(clip,"wind",0,0,36,.11f,63,.12f,80,.55f,98,.07f,109,.08f,116,.28f,125,.83f,131,.66f,138,.92f,151,.18f,172,0,s.end,0);
        Track(clip,"accent",0,0,61,0,78,.42f,89,1,99,.88f,110,.24f,120,0,s.end,0);
    }
    static partial void Compose(int id,Score s,AnimationClip clip){
        if(id>=2000){SceneWork(s,clip);return;}
        switch(id){
            case 1006:case 1008:case 1012:case 1013:case 1015:Ward(s,clip);break;
            case 1004:case 1009:case 1010:Recovery(s,clip);break;
            case 1002:ComposeMany(s,clip);break;
            case 1003:ComposeSwordSpirit(s,clip);break;
            case 1014:ComposeWine(s,clip);break;
            case 1005:case 1007:case 1011:case 1017:CloseAction(s,clip);break;
            case 1016:ComposeHeaven(s,clip);break;
            default:throw new System.NotImplementedException("Action "+id);
        }
    }
}
}
