from edition import *
from PIL import Image
# Wardrobe stills at film continuity changes. Each one uses an episode-specific portrait and the retained take(s).
options={
 '01':('a02','瘦长脸的说书人。黑布软巾，薄灰青交领长布袍，浅麻贴边，磨白肩缝，灰胡须，腰带，黑底布鞋。右手握一柄梨花板。'),
 '02a':('a13 a37','看右边的猎户，左边穿深色宽袖的是他的同伴，不入画。方脸结实，细短胡子，束发，深蓝无袖短外褂，麦色厚布袖子带旧补丁，带鞘小刀，腰系绳带，窄裤绑腿布靴。'),
 '02b':('b28 c18','取左边那位留着短小胡须的宽脸猎户。褐色厚粗布袍，深棕带旧纹路的长围巾绕颈几圈，温厚的眼神，窄袖缠护腕，衣摆过膝，靴面有磨痕。不能有毛皮领。'),
 '03a':('a12 a37','图三右边的瘦高猎人。鬓角修齐，长发束在头顶，干净无须，五官清俊，靛蓝直裰，深褐色斜挎带，旧皮护腕，贴腿武裤，麻布绑腿，深色靴。不要毛领。'),
 '03b':('b17 b28 e13','深蓝袍的高个青年，清俊无须，宽肩，目光坚毅。深靛蓝厚布交领外衣，宽大的杂棕色毛领披肩，交叉旧革带，额上少量短发，皮护腕，绑腿长靴。'),
 '04':('a17','这位酒店主人，古铜肤，黑发微乱，短胡须，褐色粗麻外衫，旧麻布围裙，窄腿深裤，布鞋，腋下撑一对木拐，拐杖完整触地。'),
 '05':('b04 e13','图二左侧和图三后座的年轻妇人，围着旧藏青布头巾，两根粗而长的黑辫子，暗蓝灰交领短衫，很深的蓝褐长裙、灰褐粗围裙、布鞋。面孔圆润健康，有力量。'),
 '06a':('a24 b17 e28','朴素清秀的年轻妇人，乌黑长发低髻，用木簪束住，不戴花也没有首饰。月白内襟，暖浅灰茶色粗纺袄和素布带，布裙，绣鞋，少许散发贴颊。'),
 '06b':('f07 f19','镜头中鬓边别一小朵白布花的年轻妇人，黑发低髻，木簪，素净麻灰褙子，月白内襟，素灰长布裙，袖口和下摆无彩色纹样，素布鞋。低眉而坚忍。'),
 '07a':('b10 b28','唯一主体是图二戴竹笠的青年道人。三十出头，浓眉上扬，浓黑须髭，斗笠后沿有雪，穿褐色蓑衣，褪色的灰蓝道袍，腰有深色皮囊，背负黄穗长剑，布靴。'),
 '07b':('c13 b30','第一位黑须道人。浓密黑髭，长发顶髻，深色簪子固定，斗笠已摘下，棕黄蓑衣，深蓝灰道袍，灰褐缚腿，布鞋，背负黄穗长剑。'),
 '08a':('c05 c35','图二黑发束冠的高鼻薄唇青年，清俊无须，深靛黑暗花锦袍，领边有细窄棕色花纹，黑腰带，皮革护腕，革靴。不戴帽，没受伤时的完整服装。'),
 '08b':('d06 f14 f18','取图二、图四的白帽公子。头戴圆形白貂皮帽，黑底金纹织锦大衣，白毛皮滚边，深色束革带、铜扣，黑色软革长靴。年轻俊雅，彬彬有礼。'),
 '09':('d27 d31','图二右侧的厚髭军官，铁盔有暗红短缨，旧朱红袍，铁质鳞片札甲，暗褐护腕，腰带悬刀鞘，军靴。正面眼神带戒心。'),
 '10a':('a29 a30','古代追捕盗贼的内廷侍卫，深蓝黑缎短袍，布巾，暗色肩甲，佩刀，两肘皮护腕。'),
 '10b':('c01 c02','雪地里一位黑衣骑兵，深蓝灰甲衣，束发，皮护臂、扎腿，高筒革靴，身后箭袋。'),
 '10c':('d16 d34','普通南宋兵卒，青灰色短袍，铁盔顶饰短红缨，旧札甲，棕色皮革护腕，布裤绑腿，靴子。'),
 '11a':('a29 a30','深棕深灰窄袖袍的内廷侍卫，乌色软巾，护腕，腰有铜饰，鞘刀。'),
 '11b':('c01 c08','深棕黑军装随骑，冠帽，暗色护颊，旧皮革夹袄，腰间箭囊，黑马靴。'),
 '11c':('d16 e10','侧后方那名年轻军士，灰蓝短袍，铁片札甲，黑铁圆盔与鲜明短红缨，腿绑扎，布靴。'),
 '12a':('a29 a32','一名瘦脸的古代内廷侍卫，青黑色束带短打，乌色软巾，身侧悬刀鞘，黑布靴。'),
 '12b':('e15 c02','年长瘦脸射手，黑布巾压眉，青黑色紧身甲衣与深灰披风，皮革护臂，腰后箭筒，深色革靴。'),
 '13':('c01 c02','青年弓手，深色短大衣，窄裤，护臂，深色皮帽，腰间悬箭囊，旧布靴。'),
 '14':('f07 f03','看图二右边递东西的客栈小伙计。土褐短衫，黑布头巾，粗布腰带，朴素黑腿裤，肩搭旧灰布，布鞋。'),
 '15':('a01','乡里八九岁的小男孩，头发束成双髻，小脸天真，蓝灰色短衫，青色宽裤，布鞋，衣袖夹一道小补丁。'),
 '16':('a01','一位听书农妇，灰褐布裙，青灰色褙子，靛青包头巾，腰系粗布围裙，灰布鞋。')}
def look(k,sid):
 if k in (2,3):return '0'+str(k)+('a'if sid.startswith('a')else'b')
 if k==6:return '06b'if sid>'f01'else'06a'
 if k==7:return '07a' if sid in ('b07','b08','b09','b10','b11','b12')else'07b'
 if k==8:return '08a'if sid<'d01'else'08b'
 if k in (10,11):return str(k)+('a'if sid[0]=='a'else'b'if sid[0]=='c'else'c')
 if k==12:return '12a'if sid[0]=='a'else '12b'
 return f'{k:02d}'
def make(pair):
 code,(refs,note)=pair
 k=str(int(code[:2]))
 p=V/'fittings'/code;shot=p/'reference.png'
 if (p/'request.json').exists():return
 stills={a['sid']:R/a['source']for a in get(V/'selection.json')}
 images=[V/'skin'/k/'face.png']+[stills[n]for n in refs.split()]
 text='角色服装连续性剧照，竖幅2:3，单人全身，正面稍向侧转。图一是该虚构演员的肖像，必须保持眼鼻、年龄、脸型。其余几图取对应人物的衣服、头饰与用色。'+note+' 画面只出现这一位人物，从发顶到两脚完整入镜，足下留少许地面，双手自然分开，保持人体比例。中灰稍暗的无缝布景，左前大面柔光，柔淡轮廓光，85mm写实古装电视剧摄影，有朴实的皮肤纹理、细密织纹、岁月磨耗。没有雪花雨滴烟雾，照片无字，无标，无边框，无拼图，不添加其他人物。'
 write(p/'brief.txt',text)
 cmd=[sys.executable,'tools/codex_image.py','--out',rel(shot),'--prompt-file',rel(p/'brief.txt')]
 for im in images:cmd+=['--ref',rel(im)]
 dump(p/'request.json',dict(code=code,lead=k,originals={rel(im):sha(im)for im in images},cmd=cmd[1:]))
 with (p/'result.log').open('wb')as f:r=sp.run(cmd,stdout=f,stderr=f,cwd=R)
 if shot.exists():
  with Image.open(shot)as im:sz=im.size;im.verify()
  dump(p/'check.json',dict(filename=rel(shot),size=sz,sha256=sha(shot)))
  print(code,sz,flush=True)
 else:print(code,'no artifact',r.returncode,flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3)as pool:list(pool.map(make,options.items()))
