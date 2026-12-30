using UnityEditor;
using UnityEngine;
using System.Reflection;
using UnityEngine.SceneManagement;
public class ReviewCheck {
 public static void Run(){
 var w=ScriptableObject.CreateInstance<BuildingViewer>();
 var flags=BindingFlags.Instance|BindingFlags.NonPublic;
 var t=typeof(BuildingViewer);
 foreach(var k in new[]{"shuiyue","yuhang","shuiyue"}){
 t.GetMethod("Load",flags).Invoke(w,new object[]{k});
 Camera c=(Camera)t.GetField("cam",flags).GetValue(w);
 if(!c||!c.enabled||!SceneManager.GetActiveScene().path.EndsWith(k+".unity"))throw new System.Exception("No active camera "+k);
 var target=RenderTexture.GetTemporary(640,360,24);
 c.targetTexture=target;c.Render();RenderTexture.active=target;
 var frame=new Texture2D(640,360,TextureFormat.RGB24,false);
 frame.ReadPixels(new Rect(0,0,640,360),0,0);frame.Apply();
 System.IO.File.WriteAllBytes(k+"_switch.png",frame.EncodeToPNG());
 c.targetTexture=null;RenderTexture.active=null;RenderTexture.ReleaseTemporary(target);Object.DestroyImmediate(frame);
 Debug.Log("SWITCH_OK "+k+" "+c.name);
 }
 Object.DestroyImmediate(w);
 }
}
