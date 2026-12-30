"""五向入库候选。严格区分定装研究照和可溯源的首张原图。"""
from interiors import rooms
from banks import *
import re
views=['front','reverse','side','wide','plan']
standard='真实东方奇幻古装电影空镜，整幅无人16:9横向原生高清摄影，严格单张，不要拼贴、黑边、解释文字、符号、图纸。以全画幅实拍光学、真实物理反射为准，薄云柔和日光，保留幽深暗部细节，朴素清冷有岁月的天然矿物质，亚光青灰石，切石有不均水迹与细凿痕，结构扎实，不要崭新抛光，不要塑料、游戏CG、过度HDR或过饱和。'
mark='宫门前厅低矮通宽12.6米，是一整堵带浅窄矩形分格、苍青略带绿的磨石大板高墙，细线勒脚，檐下无斗拱无木件。双坡黛青小筒瓦、浅灰平直脊、两端微微挑起，厚石墙只有正中一个通往深处暗青色封闭室内长廊的无门扇矩形直洞。洞高2.77米宽1.77米，门匾下缘紧邻洞顶，只许一块小巧石匾刻金色繁体水月宮三字。以一块朱红带暗金窄滚边的地毯为暗部焦点，从室内开始，不出门。门前细碎圆砾小径，周围山茶与野草、疏密相间的乔木和薄雾，树冠部分遮檐。绝不能透过门洞见天光、树木或后花园。不要台阶、月洞、木门、木柱、窗、狮子、灯笼、亭台。'
mouth=[
 '正对门心偏右半米，眼高1.86米，距门8米，21毫米，前景碎石路向右下缓弯。写实环境摄影，清晰看出低矮屋顶全宽与门洞尺度、幽暗室内红毯。',
 '镜头在门内1.6米的红毯上，高1.7米，以24毫米向外反拍。两侧冷暗石头门套，画面三分之一的窄洞口露出树影下小路，向左弯到14米外湖面平直低桥及两尊小立像，远处无建筑。背面没有匾。',
 '机位在宫门东南角，距墙4.3米，横向偏5.4米，高1.8米，18毫米斜向西北，近处东侧山墙清晰，正墙向左明显退深，近门右侧石墙暗部凿痕清晰。',
 '退后到距离大门约10米处，广角镜头16毫米，眼高1.6米，见到完整正墙与屋顶轮廓，左右两侧通往背后的草路，前景茂盛的茶花野草。浅写远山层次。',
 '直接航拍正射向下，完整屋顶，不能剖切，不能斜视。正北在上，中间是约12.6米长、4.48米深的东西向双坡小青瓦前厅屋顶，中央向上连接宽3米长4.5米有顶通廊。下半部是石径和野花，左右有草路和树林。']
def spec(k):
 if k in ('palace','hallway','clearwell','pill','vow'):
  jobs=rooms(k)
  scene='宫内厚重的墨青色大块砌石板，窄素线压边的凹格，浅砂岩方砖有稀薄水光，檐下高窗带来微弱反射。不出现普通中式古宅装饰。'
  return [scene+i[2].replace(base,'').replace('所附照片是同一处的定装依据。','')for i in jobs]
 if k=='stonegate':return [mark+s for s in mouth]
 if k=='courtyard':
  return [siting+'重点为北岸。北岸匾刻繁体水月宮，宫门矩形洞口没有门扇，室内为朱毯深长暗廊。北岸石像着垂帛长袍，足下莲座。禁止花瓶灯柱。'+v for v in angles.values()]
 if k in ['lotuslake','tomb','lotusclose','stonepair','bridgeback']:
  return [i[2].replace(base,'').replace('附件为北岸的远景照片，保留原立像、莲座、桥和深青石墙。','')for i in session(k)]
 from showcard import new_angles
 return new_angles(k)
def locate(k,n='front',v='hd01'):
 return root/'photos'/v/k/(n+'.png')
def jobs(k,version='hd01',angles=('front',),refversion='hd01',cam=None):
 prompts=spec(k);batch=[]
 for label in angles:
  refs=[locate(cam or k,'front',refversion)]if label!='front' or cam or version!=refversion else []
  for f in refs:
   if not f.is_file():raise ValueError(str(f))
  intro='保持首图同一实体地点的材质、数量、朝向和构造，只按文末机位要求换角度拍摄。'if refs else ''
  batch.append((k,label,standard+intro+prompts[views.index(label)],refs,version))
 return batch
if __name__=='__main__':
 parallel([job for k in sys.argv[1:]for job in jobs(k)])
