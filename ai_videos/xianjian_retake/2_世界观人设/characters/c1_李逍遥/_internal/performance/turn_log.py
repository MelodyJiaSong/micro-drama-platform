from floor import works,stage,bundle,doc,link,sha,table
import numpy as np
def story(n):
 t=stage(n)
 new=bundle(n,'turn05')
 old=bundle(n,'lesson04')
 k=works[n]
 b=np.loadtxt(new/'limbs.tsv',skiprows=1)[:,1:].reshape(-1,2,6,3)
 span=b[:,1,0]-b[:,0,0]
 angles=np.degrees(np.arctan2(-span[:,2],span[:,0]))
 h=np.loadtxt(new/'ground.tsv',skiprows=1)
 met=t/'_internal/检查/turn05/转向.tsv'
 met.parent.mkdir(exist_ok=True,parents=True)
 table(met,[['U','绕竖轴方位角 °','左鞋底 m','右鞋底 m']]+[[i,round(a,3),h[i,7],h[i,8]]for i,a in enumerate(angles)])
 note='李逍遥听说要学剑，背对醉道士追问。F1186 仍背身，F1187 才转过来。摆手催人快走，F1241 又转开。等到醉道士消失，F1369 仍背着身，F1370 才回头找人。三次转向分别落在 U42、U85、U143。' if n==2017 else 'F584 与 F585 发生在同一毫秒。李逍遥从看向左边转到画面右边的婶婶，话出口前完成转身，往后一直朝她。F624 还是李的对白。F628 头像撤去，F629 才换婶婶出像。'
 ls=['# '+k['name']+' · 原片与改排','',note,'',link(t,t/'ref/修订后复玩.md','重新进入游戏')+'　'+link(t,t/'_internal/检查/counter03/首审原稿/README.md','旧版文字与拆拍')+'　'+link(t,met,'逐帧肩线')+'　'+link(t,new/'limbs.tsv','关节坐标'),'','肩线是从左肩指向右肩的向量在地平面上的投影。下表用工程世界坐标取方位角，反映演员转向，不把像素换算成角度。','','|排练帧|原作帧|肩线方位角|','|---|---|---:|']
 for v,z in k['timing']:ls+=[f'|U{v}|F{z}|{angles[v]:.1f}°|']
 print(n,[(v,round(float(angles[v]),1))for v,z in k['timing']])
 for ver,desc in [(new,'新排练'),(old,'退回版')]:
  arch=ver/f'k{n}_{ver.name}_Unity.zip'
  links=[(ver/'说明.md','图组与操作'),(arch,'独立工程'),(ver/f'k{n}_Wide_Composite.mp4','彩色'),(ver/f'k{n}_Wide_White.mp4','白模'),(ver/'SHA256SUMS','清单')]
  ls+=['','## '+desc+' · '+ver.name,'','　'.join(link(t,x,l) for x,l in links),'','工程 SHA256　'+sha(arch),'','清单 SHA256　'+sha(ver/'SHA256SUMS'),'']
 doc(t/'版本记录.md','\n'.join(ls))
