using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
using static C6.Math3;
namespace TempleProduction {
 public sealed partial class TempleRig {
    string[] scouts;
    public void Scout(int n){
        if(scouts==null)scouts=System.IO.File.ReadAllLines(System.IO.Path.Combine(System.Environment.GetEnvironmentVariable("S58_OUT"),"takes.txt"));
        var a=System.Array.ConvertAll(scouts[n].Split(','),float.Parse);
        Origin=ToUnity(a[0],a[1],a[2]);yaw=a[3];
        house.transform.SetPositionAndRotation(Local(V.zero),Q.Euler(0,-yaw,0));
        Rise((int)a[4]);
        Position(P(a[5],a[6],a[7]),P(a[8],a[9],a[10]),a[11]);
    }
 }
}
