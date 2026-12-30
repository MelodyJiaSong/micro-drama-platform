using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using System.Globalization;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEditor;
using UnityEditor.SceneManagement;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using Object=UnityEngine.Object;
using Process=System.Diagnostics.Process;
using ProcessStartInfo=System.Diagnostics.ProcessStartInfo;
namespace C1.Ed {
public static partial class Batch {
    static string Vec(V a)=>a.x.ToString("F5")+"\t"+a.y.ToString("F5")+"\t"+a.z.ToString("F5");
    static void Validate(Studio s,string dir){
        var rec=new StringBuilder("frame\tms\trootX\trootY\trootZ\tfingertipX\tfingertipY\tfingertipZ\tweaponTipX\tweaponTipY\tweaponTipZ\tsourceX\tsourceY\tsourceZ\thitPlaneX\thitPlaneY\thitPlaneZ\tarmClamp\tlegStretch\themReserve\trightWristX\trightWristY\trightWristZ\tLheelX\tLheelY\tLheelZ\tRheelX\tRheelY\tRheelZ\tLelbowX\tLelbowY\tLelbowZ\tRelbowX\tRelbowY\tRelbowZ\n");
        var issue=new StringBuilder();
        var limbs=new StringBuilder("U\tLSx\tLSy\tLSz\tLEx\tLEy\tLEz\tLWx\tLWy\tLWz\tLHx\tLHy\tLHz\tLKx\tLKy\tLKz\tLAx\tLAy\tLAz\tRSx\tRSy\tRSz\tREx\tREy\tREz\tRWx\tRWy\tRWz\tRHx\tRHy\tRHz\tRKx\tRKy\tRKz\tRAx\tRAy\tRAz\n");
        var contacts=new StringBuilder("U\tleftHandX\tleftHandY\tleftHandZ\tgripX\tgripY\tgripZ\ttipX\ttipY\ttipZ\totherGripX\totherGripY\totherGripZ\totherTipX\totherTipY\totherTipZ\ttargetX\ttargetY\ttargetZ\treceiverArm\treceiverLeg\n");
        var support=new StringBuilder("U\tLhand\tRhand\tLforearm\tRforearm\tLleg\tRleg\tLfoot\tRfoot\tcloth\trest\n");
        int miss=0,fr=0;float arm=0,leg=0,hem=100,delta=0;
        string scene=Author.Location(s.score.key);
        foreach(string dep in AssetDatabase.GetDependencies(scene,true)) {
            if(!dep.StartsWith("Assets/")&&!dep.StartsWith("Packages/"))continue;
            if(!AssetDatabase.LoadMainAssetAtPath(dep)){
                issue.AppendLine("unresolved "+dep);miss++;
            }
        }
        foreach(Component cmp in s.GetComponentsInChildren<Component>(true))if(!cmp)miss++;
        if(miss>0)throw new Exception(issue.ToString()+" Missing references: "+miss);
        float receiverArm=0,receiverLeg=0,receiverHem=100;var i0=s.score;V last=V.zero;float guestClamp=0,guestRange=0;
        for(int k=0;k<=i0.end;k++){
            s.Evaluate(k);
            var a=s.actor;
            if(i0.key>=2004)support.AppendLine(k+"\t"+a.GroundReadout());
            if(i0.key>=2006){
                limbs.Append(k);
                for(int j=0;j<2;j++){
                    limbs.Append("\t"+Vec(a.Shoulder[j])+"\t"+Vec(a.Elbow[j])+"\t"+Vec(a.Wrist[j]));
                    limbs.Append("\t"+Vec(a.Hip[j])+"\t"+Vec(a.Knee[j])+"\t"+Vec(a.ankles[j].position));
                }
                limbs.AppendLine();
            }
            if(i0.key>=2000){
                var b=s.targets.Length==0?null:s.targets[0].rig;
                var hand=b==null?V.zero:Casting.Grip(b);
                var tip=b==null?V.zero:hand+Casting.Edge(b)*(i0.key==2002?.82f*1.008f:0);
                if(i0.key==2003){hand=s.spell.Mouth;tip=s.spell.Front;}
                if(i0.key>=2012&&i0.key<=2029){hand=s.spell.CueOne;tip=s.spell.CueTwo;}
                contacts.AppendLine(k+"\t"+Vec(a.Wrist[0])+"\t"+Vec(s.spell.Anchor)+"\t"+Vec(s.spell.Tip)+"\t"+Vec(hand)+"\t"+Vec(tip)+"\t"+Vec(s.spell.Hit)+"\t"+(b==null?0:b.ReachError)+"\t"+(b==null?0:b.LegError));
            }
            foreach(var target in s.targets){receiverArm=Max(receiverArm,target.rig.ReachError);receiverLeg=Max(receiverLeg,target.rig.LegError);receiverHem=Min(receiverHem,target.rig.MinimumHemClearance);}
            if(k>0&&V.Distance(a.Point,last)>delta){delta=V.Distance(a.Point,last);fr=k;}
            last=a.Point;
            guestClamp=Max(guestClamp,s.spell.GripError);guestRange=Max(guestRange,s.spell.GuestRange);
            arm=Max(arm,a.ReachError);leg=Max(leg,a.LegError);hem=Min(hem,a.MinimumHemClearance);
            if(float.IsNaN(a.Point.sqrMagnitude))throw new Exception("Invalid transform at frame "+k);
            rec.AppendLine(k+"\t"+(i0.originMs+1000f*k/i0.fps).ToString("F2")+"\t"+Vec(a.pelvis.position)+"\t"+Vec(a.Point)+"\t"+Vec(s.spell.Tip)+"\t"+Vec(s.spell.Anchor)+"\t"+Vec(s.spell.Hit)+"\t"+a.ReachError.ToString("F5")+"\t"+a.LegError.ToString("F5")+"\t"+a.MinimumHemClearance.ToString("F5")+"\t"+Vec(a.Wrist[1])+"\t"+Vec(a.ankles[0].position)+"\t"+Vec(a.ankles[1].position)+"\t"+Vec(a.Elbow[0])+"\t"+Vec(a.Elbow[1]));
        }
        var cams=new StringBuilder("camera\tx\ty\tz\trx\try\trz\tvfov\n");
        foreach(Camera c in s.cameras){
            cams.AppendLine(c.name+"\t"+Vec(c.transform.position)+"\t"+Vec(c.transform.eulerAngles)+"\t"+c.fieldOfView);
        }
        File.WriteAllText(Path.Combine(dir,"motion.tsv"),rec.ToString());
        if(i0.key>=2000)File.WriteAllText(Path.Combine(dir,"contacts.tsv"),contacts.ToString());
        if(i0.key>=2004)File.WriteAllText(Path.Combine(dir,"ground.tsv"),support.ToString());
        if(i0.key>=2006)File.WriteAllText(Path.Combine(dir,"limbs.tsv"),limbs.ToString());
        File.WriteAllText(Path.Combine(dir,"cameras.tsv"),cams.ToString());
        string text=Application.unityVersion+"\n"+SystemInfo.graphicsDeviceName+"\n"+scene+"\n"+AssetDatabase.GetAssetDependencyHash(scene)
            +"\ncurves="+AnimationUtility.GetCurveBindings(i0.motion).Length+"\nmissing="+miss+"\nframes=0.."+i0.end+"\nfps="+i0.fps+"\narmClamp_m="+arm+"\nlegStretch_m="+leg+"\nminHemReserve_m="+hem+"\nmaxIndexDelta_m="+delta+" @F"+fr;
        if(s.targets.Length>0)text+="\nreceiverArmClamp_m="+receiverArm+"\nreceiverLegStretch_m="+receiverLeg+"\nreceiverHemReserve_m="+receiverHem;
        if(s.score.key==1014)text+="\nguestRange_local_m="+guestRange+"\nguestGripClamp_m="+guestClamp;
        int editFrame=(i0.key==1016||i0.key==1014||i0.key==1017||i0.key==1005)?43:i0.key==2026?22:i0.peak;
        text+="\neditFrame="+editFrame;
        s.Evaluate(editFrame);V snap=s.actor.Point;
        float old=i0.stepLength;
        try{i0.stepLength=old+.015f;s.Evaluate(editFrame);text+="\neditDelta_m="+V.Distance(s.actor.Point,snap);}
        finally{i0.stepLength=old;}
        s.Evaluate(0);s.Evaluate(editFrame);text+="\nrestoreDelta_m="+V.Distance(s.actor.Point,snap);
        s.pass=Version.Body;s.Evaluate(i0.peak);text+="\ncoreOff="+!s.spell.core.gameObject.activeInHierarchy;
        s.pass=Version.Composite;s.Evaluate(i0.peak);
        foreach(Renderer mr in s.art.root.GetComponentsInChildren<Renderer>(true))
            if(!mr.sharedMaterial||!mr.sharedMaterial.shader||!mr.sharedMaterial.shader.isSupported)
                throw new Exception("Unsupported material "+mr.name);
        text+=TestHandles(s,dir);
        File.WriteAllText(Path.Combine(dir,"reopen.txt"),text+"\n");
        Debug.Log("[C1] Verify k"+i0.key+" arm "+arm+" leg "+leg+" hem "+hem+" movement "+delta+" at "+fr);
    }
    static void Capture(Studio s,string folder,string prefix,View v,Version pass,int[] times,int w){
        string dir=Path.Combine(folder,prefix);
        Directory.CreateDirectory(dir);
        s.pass=pass;s.view=v;
        using(var buf=new Buffer(w)){
            foreach(int t in times){
                if(t<0||t>s.score.end)throw new Exception("Beat out of range "+t);
                string path=Path.Combine(dir,v.ToString()+"_"+pass.ToString()+"_"+t.ToString("D4")+".png");
                if(File.Exists(path))throw new Exception("Preserve earlier receipt: "+path);
                s.Evaluate(t);
                File.WriteAllBytes(path,buf.Get(s.Lens).EncodeToPNG());
            }
        }
    }
    static void Video(Studio s,string folder,Version pass,View view,int w){
        s.view=view;s.pass=pass;
        int fps=s.score.fps;
        string target=Path.Combine(folder,"k"+s.score.key+"_"+view+"_"+pass+".mp4");
        string pending=Path.ChangeExtension(target,".work.mp4");
        if(File.Exists(target)||File.Exists(pending))throw new Exception("Preserve previous file "+target);
        string arguments="-hide_banner -nostdin -loglevel error -threads 1 -f rawvideo -pix_fmt rgb24 -s "+w+"x"+(w*9/16)+" -r "+fps+
            " -i pipe:0 -an -vf vflip,format=yuv420p -filter_threads 2 -threads 3 -c:v libx264 -crf 16 -preset veryfast -movflags +faststart \""+pending+"\"";
        var launch=new ProcessStartInfo(Opt("encoder","ffmpeg"),arguments){CreateNoWindow=true,UseShellExecute=false,RedirectStandardInput=true};
        var indices=new StringBuilder(Fingerprint.Header+"\n");
        using(var signature=new Fingerprint(s))
        using(var child=Process.Start(launch))using(var buf=new Buffer(w)){
            try{
                var writer=child.StandardInput.BaseStream;
                s.Lens.aspect=16f/9f;
                int outputFrames=s.join.Length(s.score);
                for(int f=0;f<outputFrames;f++){
                    s.SeekOutput(f);
                    indices.AppendLine(signature.Stamp(f));
                    byte[] rgb=buf.Get(s.Lens).GetRawTextureData();
                    writer.Write(rgb,0,rgb.Length);
                }
            }finally{child.StandardInput.Close();}
            child.WaitForExit();if(child.ExitCode!=0)throw new Exception("ffmpeg exited "+child.ExitCode);
        }
        File.Move(pending,target);
        File.WriteAllText(Path.Combine(folder,pass+".tsv"),indices.ToString());
        Debug.Log("[C1] video "+Path.GetFileName(target));
    }
    static partial void Delivery(Studio s,string output,string job){
        Validate(s,output);
        if(job=="export"||job=="still"||job=="check") TryVariants(s,output,Int("variantWidth",1056));
        int w=Int("width",1920),v=Int("movieWidth",1280);
        int peak=s.score.peak;
        int[] selected={peak};
        if(job=="check"){
            foreach(var view in new[]{View.Wide,View.Side,View.Top,View.Hero,View.Hand}){
                Capture(s,output,"reopen",view,Version.Composite,selected,Int("proofWidth",960));
            }
            Capture(s,output,"reopen",View.Wide,Version.White,selected,Int("proofWidth",960));
            Capture(s,output,"reopen",View.Wide,Version.Body,selected,Int("proofWidth",960));
            return;
        }
        if(job=="export"||job=="still"){
            foreach(var view in new[]{View.Face,View.Side,View.Back,View.ThreeQuarter,View.Top,View.Hero,View.Hand,View.Contact,View.High}){
                Capture(s,output,"angles",view,Version.Composite,selected,w);
            }
            if(s.cameras.Length>=15)foreach(var field in new[]{View.FieldFront,View.FieldSide,View.FieldBack,View.FieldThree,View.FieldTop}){
                Capture(s,output,"space",field,Version.Composite,selected,w);
                Capture(s,output,"space",field,Version.White,selected,w);
            }
            if(s.score.key==1003||s.score.key==1014||s.score.key==1016){
                var earlier=new int[]{43};
                foreach(var v0 in new[]{View.Face,View.Side,View.Back,View.ThreeQuarter,View.Top,View.Hero})
                    Capture(s,output,"caster",v0,Version.Body,earlier,w);
            }
            if(s.score.key==1014&&s.score.variant!="dry")
                foreach(var eyed in new[]{View.Face,View.Side,View.Back,View.ThreeQuarter,View.Top,View.Hero,View.Contact})
                    Capture(s,output,"angles",eyed,Version.Composite,new[]{123,126,132},w);
            Capture(s,output,"angles",View.Hero,Version.Body,selected,w);
            Capture(s,output,"angles",View.Hero,Version.Core,selected,w);
            var times=new SortedSet<int>(s.score.beats){peak};
            if(s.score.key==1017)
                for(int j=80;j<=94;j++) times.Add(j);
            int[] track=new int[times.Count];times.CopyTo(track);
            foreach(Version level in Enum.GetValues(typeof(Version)))
                Capture(s,output,"sequence",View.Wide,level,track,w);
            s.guides=true;Capture(s,output,"geometry",View.High,Version.Composite,selected,w);s.guides=false;
        }
        if(job=="export"||job=="video"){
            Pair(s,output,v);
        }
    }
}
}
