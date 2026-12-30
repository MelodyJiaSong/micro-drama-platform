from ovalstory import *
import numpy as np
F=U/'flow48';O=U/'open42'
def measure():
 out={}
 for folder,scale,name in [(O,1,'before'),(F,2,'after')]:
  x=rd(folder/'positions.json')[::scale];res={}
  for k in ['hip','rwrist','relbow','edge','lknee','rknee']:
   y=np.array([r[k]for r in x]);acc=np.linalg.norm(np.diff(y,n=2,axis=0),axis=1)*100
   res[k]={'peak':float(acc.max()),'p95':float(np.percentile(acc,95)),'time':(int(acc.argmax())+1)/24}
  out[name]=res
 wr(F/'movement.json',out)
 return out
if __name__=='__main__':
 m=measure();r=rd(F/'reopen.json');assert r['checked']==13 and r['error']<1e-5
 scan=rd(F/'scan.json');assert scan['frames']==2016 and scan['feet'][0]>0 and scan['feet'][1]<.015 and scan['rigDelta']<1e-5 and scan['minBlade']>.10
 for shot in scan['shots']:
  a,b,x,y=shot['hero'];assert a>-608 and b>-328 and x<608 and y<328
 text="""# 林中突围动作试验

同一条山路、同一场交手。把注意力放在每次变向前的那一步。迎扑时后脚有没有接住冲力，转身时刀尖有没有跳开，最后冲刺时能不能看出哪只脚蹬地。

## 怎么看

- scene.mp4 是 13 镜连看，side.mp4 是无遮挡侧拍。compare.mp4 左边是上版，右边是新版，声画共用一条时间线。
- Run.blend 保留 42 秒完整动作。shots 里的每个工程从第 1 帧开始，segments 提供同编号的无声视频。Blender 5.2.3，48 帧每秒。工程不含声音。
- 以下时间以合剪为准。每个工程都能独立打开，修改后须自行重渲对应镜头。总工程不会随分镜工程自动改变。

| 独立工程 | 起始秒 | 总工程帧号 | 动作 |
|---|---:|---:|---|
"""
 for z in rd(F/'parts.json'):text+=f"| {z['file']} | {(z['start']-1)/48:.3f} | {z['start']}–{z['end']} | {z['title']} |\n"
 text+="""
## 这次借鉴了什么

- [Astra Motion Check](https://github.com/KhairallahA/awesome-free-astra-6.3/blob/main/skills/astra-motion-check/SKILL.md) 给出逐帧排查跳动与接触错位的方法。这里重点看 36 秒启动和 38 秒收刀的连续帧。
- [Blender Procedural Animation 的人体动画指南](https://github.com/remi-kailli/blender-procedural-animation-skill/blob/main/skills/three-d-body-animation/SKILL.md) 对本次最有用。重心先行，蹬地时让脚跟先抬，前脚掌作支点。持刀手、肘和胸廓分别定时，另外保留侧面机位检查落脚。
- [Keyframe Coach](https://github.com/Guilherme-M-Mateus/keyframe-coach) 启发了脚底检查。这里逐帧测量变形后鞋底的高度，另查刀锋与地面的距离。
- [Astra Animation](https://github.com/systoai-design/astra-animation) 关注动作穿过切点时观众的视线。这里保留朝右的进攻方向，风咒接近时用一个远景，最后一轮在拨开藤鞭后切入抢步。
- [NVIDIA Kimodo](https://github.com/nv-tlabs/kimodo/blob/main/docs/source/key_concepts/constraints.md) 可按时间约束运动路线和手脚等目标。[KimodoToBlender](https://github.com/Dershine/KimodoToBlender) 是社区桥接方案。本轮只查阅，未安装、下载权重或运行它们。若试用，先取 3 秒格挡，比较接触点和退步，再考虑长段。

## 怎样复核

将两版都按每秒 24 个相同时间点取样，比较相邻两段位移向量的变化量。下表是全段最大值，单位为厘米。这个数能定位突变，也会把刻意的急停记进去。不能单独用来判断好坏。

| 部位 | 上版 | 新版 |
|---|---:|---:|
"""
 for k,t in [('hip','骨盆'),('rwrist','持刀手腕'),('relbow','持刀手肘'),('edge','刀身中段'),('lknee','左膝'),('rknee','右膝')]:
  text+=f"| {t} | {m['before'][k]['peak']:.1f} | {m['after'][k]['peak']:.1f} |\n"
 text+=f"""
重新打开全部 13 个分镜工程。每镜首两帧、中间帧、末两帧与总工程比较，共 {r['samplePoints']} 个采样点。检查对象为角色骨骼、刀、三只叶妖的根节点、机位及焦距。全段 2016 帧检查了支撑脚底、刀刃离地和肢段长度。支撑脚较低一侧离地约 {scan['feet'][0]*100:.1f} 至 {scan['feet'][1]*100:.1f} 厘米。

快速抢步仍比上肢动作硬些。手和风柱只是走位提示。没有做手指抓握、衣料动力学或成片特效。本轮没有向视频模型提交工程。

## 原有动作材料与声明

"""
 text+='动作节选并改编自'+(O/'README.txt').read_text('utf-8-sig').split('动作节选并改编自')[-1].split('本版借鉴')[0]
 (F/'说明与参考.md').write_text(text,'utf8')
 print(text.split('上版 | 新版 |')[-1][:189])
