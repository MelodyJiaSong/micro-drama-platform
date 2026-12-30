from states import *
jobs=[('robe_willow','side','第一张图是摄影底板，需要做唯一的小修改。必须保持原有的岸线、镜头、桃林、水池以及两个树桩的大小位置不变。左边的较大树桩较高，衣物仅在左树桩上。右下角的低矮树桩必须完全空。为画面左侧的大树桩添加图二的薄衣物，白色和浅蓝随风飘向右侧，不触地。第二张图只借鉴这套布料，忽略构图。杜绝人物或倒影。',3),('wedding_vow','reverse','严格使用第一张图，机位躺在唯一一张榻的床头向外看。对面是空无一物、方形浅浮雕面板的青灰石墙，保持原样。把第一张图下方局部入画的竹席铺上一层浅暗金小纹理的朱红色缎被，右下褐色圆硬枕原样不动。窗外日光换成昏暖的烛夜散射光。严禁添加任何新东西，对面石墙绝不能有床、帘子、红布、家具和门窗，地面保留大块空旷的暗红毯子。第二张图只参考暖色光调和红被织物。',2)]
if __name__=='__main__':
 def agenda():
  for n,v,change,z in jobs:
   if file(n,v,z).exists()or file(n,v,z).with_suffix('.log').exists():continue
   first=file(keys[n][1],v);second=file(n,'front')
   yield n,v,base+change,[first,second],'hd%02d'%z
 parallel(list(agenda()))
