import sys
from pathlib import Path
z=Path(__file__).resolve().parent
sys.path.insert(0,str(z.parent/'s1_summit'))
from sluice_assets import *
from concurrent.futures import ThreadPoolExecutor
z=Path(__file__).resolve().parent;white=ep/'previews/block_dream_v3'
blade=z/'blade.png';closed=z/'closed.png';opened=z/'opened.png';rock=z/'karst.png'
oldscope=read(delta/'scope.json')
def snap(p):
 f=z/'before'/p.relative_to(drama)
 if not f.is_file():
  f.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,f)
 return f
def origin_doc(p):return read(snap(p))
auth='白膜可以了，直接作为reference提交吧，别忘了修改密道的问题，把需要重新出的镜头出以下，还有，想办法让开头动画变得真实，不要像cg动画'
if __name__=='__main__':
 for p in [ep/'story.json',ep/'filming.json',ep/'prompts.json',ep/'木头剑.md',bp,cc,nav,reg,drama/'production_checklist.json',drama/'production_checklist.md',drama/'_internal/motion_reviews.json']:snap(p)
 proof=origin_doc(drama/'_internal/motion_reviews.json')['reviews'][0]
 for it in proof['shots']:assert sha(white/(it['id']+'.mp4'))==it['sha256']
 save(z/'approval.json',dict(stamp=stamp(),message=auth,material=proof['shots'],prior=rel(old/'confirmation.json'),scope='仅开场两镜及床脚和暗门受影响段，真人重拍，原声样及画幅，内部剪辑审看。'))
 rf=ep/'_internal/motion_abyss'
 specs=[
 ('blade','横向16:9，专业电影道具师拍的钢制汉式长剑实物定妆照，现实作坊的匠造真品。参考一与二只限定几何轮廓和装饰位置，彻底替换表面。剑按图一方向斜放于无缝暗灰粗麻布上，整柄从左下青色短穗到右上尖端完整入镜，占满横幅。宽直双刃钢剑，剑脊高起，中线如丝，逐渐收尖，两侧长刃打磨出窄白色冷反光，锻打纹、磨刃痕和擦痕非常微细。翼状卷云黄铜剑格做旧发暗，棱角被手磨亮，格中一粒暗青菱形玉，握柄深墨青色交叉真皮编缠，铜质剑首缀一小束短而细软的青丝流苏。切实的重量和真实金属边缘，散射日光，细腻接触阴影。无人、无手，无字，无鞘，无光效，拒绝任何三维建模感或游戏玩具感。',[rf/'profile.jpg',rf/'detail.jpg']),
 ('closed','横向16:9，胶片电影实拍的木客栈房间空镜，沿用图一的木床、地板色泽和早晨的右侧窗光，机位缓缓推进到离床脚一米高，朝下斜看床尾的整片地面。一个朴素的榫卯方木床脚和同一块床沿在画面左上，床沿下侧阴影深，机关完全藏在看不见的内面。画面中央就是普通平整的旧栗木条地板，四块地板拼成一片细缝暗板，板缝细到几乎看不见，和四周地板木纹延续，四周等高。近处略见木头磨损，朴素可信。没有台阶、凸出木头、金属件、按钮、圆环、锁、把手或任何显眼标记。画面没有孔洞、人物、手脚、字。',[room]),
 ('opened','宽屏16:9 中国古装片真实木客栈二楼地板，人物退场后的电影场景照片。图一提供木床、房间、木色、阳光和陈设。斜俯拍床尾，床尾木脚在画面左上。床脚与桌子之间的木地板刚打开了一块薄木暗板，四块平直旧木地板作为一整片向远边上掀约八十度，横轴藏在后边的木头厚度内。露出一个边长约八十厘米的方形黑暗洞口，占画幅一半。洞口四边就是原先平直的地板切面，地板外表平整，无凸出门框。重点是洞口里只有一根竖直光滑原木圆杆，从洞口后侧靠左处笔直向下通到黑暗的楼下，杆顶截止于地面下五厘米，直径七厘米，只有一根直杆，表面被经年攀爬的手磨亮，侧光能看清杆子。洞里没有台阶、梯、横档、扶手或第二根杆。地面没有扣环、金属或木块。无人、无手、无字。',[room]),
 ('karst','16:9 真实地质探险纪录长片的外景摄影，实地航拍，35mm 镜头。从极高的水帘瀑布半腰的天然石灰岩洞口朝洞内望，巨大地下喀斯特竖井和延伸到深处的峡谷。画面前景几缕虚焦薄水帘。长焦外实景，水蚀层理和碎裂的深灰石壁上布满青苔，洞内三根天然岩柱错落分隔，顶部有细长天然钟乳石，左边洞口淡淡的漫射晨光照到局部，潮湿岩壁斑驳反射，有层次的黑，保留暗部细节。镜头离谷底一百米以上，脚下是巨大空腔和几乎看不见河床的深渊，几条细瀑落入深处。有真实尺度和自然凌乱的不规则岩层，远景层次全靠空气透视。颜色克制，灰青冷调，真实摄影机动态范围，禁止神光光柱、人造发亮雾气、发光材质、对称山门、人工设施、插画感或游戏渲染。无人物、无剑和文字。',[])]
 with ThreadPoolExecutor(4)as pool:list(pool.map(lambda q:imagejob(q[0],z,q[1],q[2]),specs))

