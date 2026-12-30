using System;
using System.IO;
using System.Globalization;
using UnityEditor;
using UnityEngine;
using V=UnityEngine.Vector3;
namespace TempleProduction {
    public static class Capture {
      static string Option(string name,string fallback)=>Environment.GetEnvironmentVariable("S58_"+name)??fallback;
      static int Num(string name,int d)=>int.Parse(Option(name,d.ToString()));
      public static void Boot(){
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        QualitySettings.shadows=ShadowQuality.All;QualitySettings.shadowDistance=25;QualitySettings.shadowCascades=2;
        QualitySettings.shadowResolution=ShadowResolution.VeryHigh;QualitySettings.antiAliasing=4;QualitySettings.vSyncCount=0;
        string folder=Option("OUT","./renders");string mode=Option("MODE","samples");
        int w=Num("SIZE",960),h=w*9/16;
        Debug.Log("S58 START "+mode+" "+SystemInfo.graphicsDeviceName+" "+w+"x"+h);
        var group=new GameObject("S58");
        var rt=new RenderTexture(w,h,24,RenderTextureFormat.ARGB32){antiAliasing=4};
        rt.Create();
        var image=new Texture2D(w,h,TextureFormat.RGB24,false);
        bool support=mode=="support"||mode.StartsWith("ep05_");
        string[] setup={"ep05_s2_st1","ep05_s2_st2","ep05_s6_st4","ep05_s7_st2"};
        foreach(var pass in (mode=="support"?setup:mode=="both"||mode=="samples"?new string[]{"color","white"}:new string[]{mode})){
          int length=!support?720:pass=="ep05_s6_st4"?192:pass=="ep05_s7_st2"?240:96;
          string dir=Path.Combine(folder,pass);Directory.CreateDirectory(dir);
          using(var rig=new TempleRig(group.transform,pass=="white"||support,support?pass:"ep05_s6_st5"))
          using(var info=new StreamWriter(Path.Combine(folder,pass+".csv")))
          using(var swords=new StreamWriter(Path.Combine(folder,pass+"-steel.csv"))){
            var cam=rig.Lens;
            cam.targetTexture=rt;cam.aspect=w/(float)h;
            info.WriteLine("frame,sec,U,camera,x,y,h,tx,ty,th,FOV,c6left,c6bottom,c6right,c6top,bladeLeft,bladeBottom,bladeRight,bladeTop,swords,c1X,c1Y,c1Hip,c1IKarm,c1IKleg,c6hipsX,c6hipsY,c6hipsH");
            swords.WriteLine("frame,slot,gX,gZ,gY,tipX,tipZ,tipY,axisY,size,screenX,screenY");
            for(int k=Num("FIRST",0);k<=Math.Min(Num("LAST",719),length-1);k++){
              if(mode=="samples"&&Array.IndexOf(new int[]{0,14,45,69,90,112,127,149,180,212,247,270,292,317,343,359,373,403,431,450,467,487,520,545,569,588,611,623,639,648,675,703,719},k)<0)continue;
              if(!object.ReferenceEquals(cam,rig.Lens))throw new Exception("Camera changed");
              if(support)rig.Support(k);else rig.Pose(k);
              cam.Render();
              RenderTexture.active=rt;
              image.ReadPixels(new Rect(0,0,w,h),0,0,false);image.Apply(false);
              RenderTexture.active=null;
              var c=rig.stage;var pupil=cam.WorldToViewportPoint(rig.xiao.head.position);
              info.WriteLine($"{k+1},{rig.time:F7},{rig.rigFrame:F5},1,{rig.xyz(rig.Survey(cam.transform.position))},{rig.xyz(rig.Survey(rig.Aim))},{cam.fieldOfView:F6},{c.ScreenBox()},{c.blades.Count},{pupil.x:F6},{pupil.y:F6},{rig.xiao.pelvis.position.y:F6},{rig.xiao.ReachError:F5},{rig.xiao.LegError:F5},{rig.xyz(rig.Survey(c.b.hips))}");
              int i=0;
              foreach(var g in c.blades){
                 var p=cam.WorldToViewportPoint(g.tip);
                 swords.WriteLine($"{k+1},{++i},{rig.xyz(g.grip)},{rig.xyz(g.tip)},{g.axis.y:F6},{g.size:F6},{p.x:F6},{p.y:F6}");
              }
              File.WriteAllBytes(Path.Combine(dir,k.ToString("D4")+".jpg"),image.EncodeToJPG(97));
              if(k%60==0){info.Flush();swords.Flush();Debug.Log("S58 "+pass+" "+k);}
            }
            cam.targetTexture=null;
          }
        }
        UnityEngine.Object.DestroyImmediate(group);rt.Release();UnityEngine.Object.DestroyImmediate(rt);UnityEngine.Object.DestroyImmediate(image);
        Debug.Log("S58 FINISH "+mode);
      }
    }
}
