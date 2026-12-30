using System;
using System.IO;
using System.Text;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
using Sha=System.Security.Cryptography.SHA256;
namespace C1.Ed {
public static partial class Batch {
    // Do not compare image appearance between passes. Serialize sampled transforms immediately
    // before each render, including all digit segments, visible receivers, blades and the lens.
    sealed class Fingerprint:IDisposable {
        readonly Sha hash=Sha.Create();
        readonly MemoryStream memory=new MemoryStream(65536);
        readonly BinaryWriter bytes;
        readonly List<Transform>[] nodes=new List<Transform>[4];
        readonly List<Mesh> cloth=new List<Mesh>();
        readonly List<V> vertices=new List<V>();
        readonly Studio stage;
        public Fingerprint(Studio s){
            stage=s;bytes=new BinaryWriter(memory);
            for(int i=0;i<nodes.Length;i++)nodes[i]=new List<Transform>();
            foreach(var mr in s.art.root.GetComponentsInChildren<MeshRenderer>(true)){
                if(mr.sharedMaterial.shader.name!="C1/Studio")continue;
                var t=mr.transform;
                int i=t.IsChildOf(s.actor.root)?0:t.IsChildOf(s.spell.weapon)||t.IsChildOf(s.spell.source)?1:
                    t.IsChildOf(s.spell.core)||t.IsChildOf(s.spell.path)?2:3;
                if(t.IsChildOf(s.spell.film)||t.IsChildOf(s.spell.atmosphere)||t.IsChildOf(s.spell.guide))continue;
                nodes[i].Add(t);
                if(t.name=="Lower panels"||t.name=="Selvedge"||t.name=="Weave")
                    cloth.Add(mr.GetComponent<MeshFilter>().sharedMesh);
            }
        }
        void Add(Matrix4x4 x){for(int i=0;i<16;i++)bytes.Write(x[i]);}
        void Add(V x){bytes.Write(x.x);bytes.Write(x.y);bytes.Write(x.z);}
        string Record(){
            bytes.Flush();
            var key=BitConverter.ToString(hash.ComputeHash(memory.GetBuffer(),0,(int)memory.Position)).Replace("-","").ToLowerInvariant();
            memory.Position=0;return key;
        }
        public const string Header="out_frame\tsource_frame\tfps\tactor_digits_cloth\tweapons_origin\tcore_motion\treceivers_floor\tcamera\tpoint_contact";
        public string Stamp(int f){
            var line=new StringBuilder(f+"\t"+stage.frame.ToString("R")+"\t"+stage.score.fps);
            for(int i=0;i<nodes.Length;i++){
                foreach(var t in nodes[i]){
                    bool on=t.gameObject.activeInHierarchy;
                    bytes.Write(on);if(on)Add(t.localToWorldMatrix);
                }
                if(i==0){
                    foreach(var t in stage.actor.tips)Add(t.localToWorldMatrix);
                    foreach(var mesh in cloth){
                        mesh.GetVertices(vertices);foreach(var v in vertices)Add(v);
                    }
                }
                line.Append('\t').Append(Record());
            }
            var cam=stage.Lens;Add(cam.worldToCameraMatrix);Add(cam.projectionMatrix);
            bytes.Write(cam.fieldOfView);bytes.Write(cam.aspect);
            line.Append('\t').Append(Record());
            Add(stage.join.Point(stage.actor.Point));Add(stage.join.Point(stage.spell.Tip));
            Add(stage.join.Point(stage.spell.Anchor));Add(stage.join.Point(stage.spell.Hit));
            foreach(var receiver in stage.targets)Add(receiver.contact);
            line.Append('\t').Append(Record());return line.ToString();
        }
        public void Dispose(){bytes.Dispose();memory.Dispose();hash.Dispose();}
    }
    static void Pair(Studio s,string folder,int w){
        s.guides=false;
        Video(s,folder,Version.Composite,View.Wide,w);
        Video(s,folder,Version.White,View.Wide,w);
        var a=File.ReadAllLines(Path.Combine(folder,"Composite.tsv"));
        var b=File.ReadAllLines(Path.Combine(folder,"White.tsv"));
        if(a.Length!=b.Length||a.Length!=s.join.Length(s.score)+1)throw new Exception("Missing paired frames");
        for(int i=1;i<a.Length;i++)if(a[i]!=b[i])throw new Exception("Changed pose or lens U"+(i-1)+"\n"+a[i]+"\n"+b[i]);
        Debug.Log("[C1] paired k"+s.score.key+" samples="+(a.Length-1)+" and all pose groups identical.");
    }
    public static void ExportNow(Studio s){
        if(!s||Application.isPlaying||Application.isBatchMode)return;
        string path=EditorUtility.OpenFolderPanel("彩色、白模同版导出到新子目录",Home,"");
        if(string.IsNullOrEmpty(path))return;
        string folder=Path.Combine(path,"k"+s.score.key+"_"+DateTime.Now.ToString("yyyyMMdd_HHmmss_fff"));
        if(Directory.Exists(folder))throw new IOException("Folder exists");
        Directory.CreateDirectory(folder);
        var prev=s.view;var old=s.pass;var frame=s.frame;var marks=s.guides;
        try{
            args=Environment.GetCommandLineArgs();s.Evaluate(0);
            Pair(s,folder,1920);
            Debug.Log("[C1] Pair ready: "+folder);
        }finally{s.guides=marks;s.view=prev;s.pass=old;s.Evaluate(frame);}
    }
    static string TestHandles(Studio s,string dir){
        var data=new StringBuilder("link\tframes\tleft_right_arm_clamp_m\tleg_stretch_m\ttoe_ground_min_m\tbegin_X\tbegin_Y\tbegin_Z\tend_X\tend_Y\tend_Z\n");
        var old=s.join;var mark=s.score.mark;var score=s.score;int steps=0;
        float maxReach=0,maxFoot=0;var oldFrame=s.frame;var prev=s.pass;
        V before=V.zero,after=V.zero;
        try{
            s.join=new Transition();s.pass=Version.Composite;
            s.Evaluate(score.peak);before=s.actor.Point;
            foreach(LinkPose mode in new[]{LinkPose.Run,LinkPose.Sidestep,LinkPose.Guard,LinkPose.Clinch}){
                s.join=new Transition{incoming=mode,outgoing=mode,cutIn=5,cutOut=score.end-3,blendFrames=19,tempo=1.15f};
                float arm=0,leg=0,sole=100;
                V first=V.zero;int len=s.join.Length(score);
                for(int j=0;j<len;j++){
                    if(j>22&&j<len-23)continue;
                    s.SeekOutput(j);steps++;
                    var a=s.actor;
                    if(j==0)first=a.pelvis.position;
                    arm=Max(arm,a.ReachError);leg=Max(leg,a.LegError);
                    foreach(var foot in a.ankles){
                        var p=foot.TransformPoint(new V(0,-.092f,.181f));
                        sole=Min(sole,p.y);
                    }
                }
                data.AppendLine(mode+"\t"+len+"\t"+arm+"\t"+leg+"\t"+sole+"\t"+Vec(first)+"\t"+Vec(s.actor.pelvis.position));
                maxReach=Max(maxReach,arm);maxFoot=Max(maxFoot,leg);
            }
            s.join=new Transition{heading=42,shift=new V(1.37f,0,-.77f)};
            s.Evaluate(score.peak);
            V hit0=s.spell.Hit;
            var desired=s.join.Point(mark+new V(.19f,0,.21f));
            s.PlaceTarget(desired);s.Evaluate(score.peak);
            V hit1=s.spell.Hit;
            float miss=V.Distance(s.FloorTarget,desired);
            if(s.targets.Length>0)miss=Max(miss,V.Distance(s.targets[0].root.position,desired));
            after=s.actor.Point;
            File.WriteAllText(Path.Combine(dir,"transition.tsv"),data.ToString());
            if(miss>.0001f)throw new Exception("Retarget mismatch "+miss);
            return "\ntransitionSamples="+steps+"\nspliceArmClamp_m="+maxReach+"\nspliceLegStretch_m="+maxFoot+
                "\nheading_test_deg=42\ntargetDrift_m="+miss+"\ncontactShift_m="+V.Distance(hit0,hit1)+"\nposeResponse_m="+V.Distance(before,after);
        }finally{
            s.score.mark=mark;s.join=old;s.pass=prev;s.Evaluate(oldFrame);
        }
    }
}
}