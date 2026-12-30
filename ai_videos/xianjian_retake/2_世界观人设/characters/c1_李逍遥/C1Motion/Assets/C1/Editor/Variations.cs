using System.IO;
using UnityEngine;
using UnityEditor;
using System;
using System.Collections.Generic;
using V=UnityEngine.Vector3;
namespace C1.Ed {
public static partial class Author {
    static void Variations(Studio stage,Score main,string path){
        var list=new List<Score>{main};
        void BranchScore(string name,string take,int origin,Action<Score> configure,bool alternateMotion=false){
            string stem=path+"_"+name;
            var alt=AssetDatabase.LoadAssetAtPath<Score>(stem+".asset");
            if(!alt){alt=ScriptableObject.CreateInstance<Score>();AssetDatabase.CreateAsset(alt,stem+".asset");}
            EditorUtility.CopySerialized(main,alt);
            alt.name=System.IO.Path.GetFileName(stem);
            if(alternateMotion){
                var clip=AssetDatabase.LoadAssetAtPath<AnimationClip>(stem+".anim");
                if(!clip){clip=new AnimationClip();AssetDatabase.CreateAsset(clip,stem+".anim");}
                clip.ClearCurves();clip.frameRate=main.fps;alt.motion=clip;
            }
            configure(alt);
            alt.variant=name;alt.originMs=origin;alt.sourceTake=take;
            alt.referenceMark=alt.mark;
            EditorUtility.SetDirty(alt);
            if(alternateMotion)EditorUtility.SetDirty(alt.motion);
            list.Add(alt);
        }
        if(main.key==1001){
            BranchScore("two","yu_base",4030,s=>{
                s.targetCount=2;
                s.support=new[]{new V(-.32f,0,1.24f)};s.verticalSpan=3.95f;
            });
            BranchScore("rear","yu_second",4070,s=>{
                s.targetCount=2;s.mark=new V(-.423f,0,1.26f);
                s.support=new[]{new V(-1.96f,0,-.215f)};s.verticalSpan=4.13f;
                s.frameCentre=new V(.12f,1.44f,.38f);
            });
            BranchScore("formation","yu_3",2090,s=>{
                s.targetCount=3;s.mark=new V(-2.28f,0,-.742f);
                s.support=new[]{new V(-1.38f,0,.55f),new V(-.49f,0,1.61f)};
                s.verticalSpan=4.04f;
            });
            BranchScore("early","yu_dawn",42172,s=>{
                s.targetCount=3;s.mark=new V(-2.121f,0,-.54f);
                s.support=new[]{new V(-.596f,0,.524f),new V(-1.781f,0,1.723f)};
                s.verticalSpan=4.12f;
            });
        }
        if(main.key==1002)BranchScore("three","wan_3",2090,s=>{
            s.targetCount=3;s.mark=new V(-2.04f,0,-.45f);
            s.support=new[]{new V(-.68f,0,.58f),new V(-1.91f,0,1.56f)};
        });
        if(main.Benefit){
            int start=main.key==1006?2090:main.key==1008?2170:main.key==1015?2130:2290;
            string alt=main.sourceTake.Replace("_base","_rear");
            BranchScore("ally",alt,start,s=>{
                WardPosition(s,true);
                s.captions[0]="同伴待命";s.captions[4]=s.Falling?"同伴头顶显点":"同伴首圈";
                s.captions[12]="同伴泛白";
            });
        }
        if(main.key==1004)BranchScore("ally","qi_ally",10620,s=>RecoveryPosition(s,true));
        if(main.key==1009)BranchScore("ally","ning_ally",10660,s=>{
            RecoveryPosition(s,true);s.captions[13]="同伴回复一百一十五";
        });
        if(main.key==1010){
            BranchScore("self","yuan_hurt",10660,s=>{
                RecoveryPosition(s,false);s.captions[0]="本人受伤";s.captions[4]="本人周身显环";
                s.captions[11]="本人泛白";s.captions[12]="体力加一百零九";s.captions[13]="仍指";s.captions[14]="回位";
            });
            BranchScore("ally","yuan_ally",10700,s=>{
                RecoveryPosition(s,true);s.captions[0]="同伴站立";s.captions[12]="同伴加一百一十五";s.captions[13]="同伴保持守式";s.captions[14]="本人回位";
            });
        }
        if(main.key==1014)BranchScore("dry","wine_34_empty",82570,s=>EmptyCup(s,s.motion),true);
        if(main.key==1014&&main.variant!="dry")BranchScore("three","wine_34_1",2170,s=>{
            s.targetCount=3;
            s.mark=new V(-2.05f,0,-.69f);
            s.support=new[]{new V(-1.536f,0,.61f),new V(-.68f,0,1.76f)};
            for(int i=0;i<s.captions.Length;i++)s.captions[i]=s.captions[i].Replace("双敌","三敌").Replace("两靶","三靶").Replace("两敌","三敌");
        });
        if(main.key==1005){
            BranchScore("item","long_four",7670,s=>{s.captions[9]="探取物品 • 86";});
            BranchScore("coin","long_cliff",6850,s=>{
                s.captions[9]="探取钱袋";s.targetCount=3;
                s.support=new[]{new V(-1.85f,0,1.36f),new V(-.40f,0,1.70f)};
            });
            BranchScore("far","long_back",6930,s=>{
                s.mark=new V(-1.18f,0,.841f);s.targetCount=3;
                s.support=new[]{new V(-1.80f,0,-.357f),new V(-.37f,0,1.951f)};
            });
        }
        if(main.key==1011){
            BranchScore("failure","hu_fail",4070,s=>EmptyHaul(s));
            BranchScore("second","hu_forest",27646,s=>{
                s.mark=new V(-1.68f,0,.7f);s.targetCount=1;s.support=null;
            });
        }
        stage.variants=list.ToArray();
    }
}
public static partial class Batch {
    static void TryVariants(Studio s,string output,int width){
        if(s.variants==null||s.variants.Length<2)return;
        int first=Array.IndexOf(s.variants,s.score);
        for(int j=1;j<s.variants.Length;j++){
            s.SelectScore(j);
            string sub=Path.Combine(output,"variants",s.score.variant);
            Directory.CreateDirectory(sub);
            Validate(s,sub);
            var t=new SortedSet<int>{s.score.peak,s.score.release,s.score.impact,s.score.home};
            if(s.score.variant=="dry"||s.score.variant=="failure")foreach(int i in s.score.beats)t.Add(i);
            var frames=new int[t.Count];t.CopyTo(frames);
            foreach(var pass in new[]{Version.Composite,Version.White})Capture(s,sub,"space",View.Wide,pass,frames,width);
            Capture(s,sub,"space",View.Top,Version.Composite,new[]{s.score.peak},width);
            var out1=new List<string>();out1.Add(Fingerprint.Header);
            using(var key=new Fingerprint(s)){
                s.view=View.Wide;s.Lens.aspect=16f/9f;
                foreach(var pass in new[]{Version.Composite,Version.White}){
                    s.pass=pass;
                    for(int i=0;i<=s.score.end;i++){
                        s.Evaluate(i);string current=key.Stamp(i);
                        if(pass==Version.Composite)out1.Add(current);
                        else if(out1[i+1]!=current)throw new Exception("Variant failed paired sampling "+s.score.variant+" "+i);
                    }
                }
            }
            File.WriteAllLines(Path.Combine(sub,"pair.tsv"),out1);
            Debug.Log("[C1] checked branch "+s.score.variant+" all "+(out1.Count-1)+" paired samples");
        }
        s.SelectScore(first<0?0:first);
        s.pass=Version.Composite;s.view=View.Wide;s.Evaluate(0);
    }
}
}
