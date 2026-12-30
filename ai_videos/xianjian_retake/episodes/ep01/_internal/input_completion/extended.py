from base import *
# 新造型只从原剧文字设计出发，预演及灰模不作为身份图。
cast=[
('冬梅','年轻侍女，圆脸，机敏杏眼，双环髻，橄榄绿交领上衫，深绿腰带与浅青长裙','活泼女声','小姐，西厢那边有响动。'),
('彩依','二十多岁，柔和鹅蛋脸，忧郁细长眼，乌黑盘发，淡粉花钿与小珠簪，浅粉层叠长裙、藕荷色绣蝶披帛','温柔女声','再给我一些时间，好吗？'),
('盖罗娇','三十岁，眉眼英锐，肤色暖棕，银色小花额饰，绀蓝窄袖扎染短衣与黑蓝百褶长裙，腰间细银链','端庄女声','你们先走，别管我。'),
('阿香','二十岁清秀少女，圆颊，梳低垂髻，浅灰绿窄袖衣、杏色长裙、青布腰带','文静学姐','这块玉佩，还请你收回。'),
('阿德','二十多岁青年家仆，皮肤晒黑，眉毛浓，单眼皮，灰布小帽，褐色短衫，粗布长裤与黑布鞋','开朗学长','她真的这么说吗？'),
('宋氏','五十岁平民妇人，鬓发花白，灰发髻，脸颊凹陷，深褐色粗布短褂，靛灰布裙','和蔼奶奶','你是从哪里找到的？'),
('守桥人','六十岁干瘦老人，短花白胡，裹灰巾，旧棕色短衣与黑布裤，草鞋','厚实男声','我总算能歇一天了。'),
('白河村报信人','二十多岁村姑，晒黑，单辫，土黄色窄袖布衫，深灰布裙，脚穿布鞋','阳光美眉','快去鬼阴山看看。'),
('捉蝶小童','八岁男孩，圆圆小脸，双髻，褐色长袖布衣，灰布裤，布鞋','奶萌男宝','这朵花真好看！'),
('玉佛寺方丈','六十多岁，慈眉长须，光头，赭黄僧袍、深褐袈裟与木珠，黑色僧鞋','沉稳解说Pro','施主何必急着离开。'),
('蜀山剑圣','六十多岁，身形清瘦，眉骨高，长银须，灰发高髻与小木冠，青灰色直裾道袍，深青腰带，黑靴','雄厚配音','此事我自有分寸。'),
('石长老','六十岁，身材魁梧，宽鼻梁，白眉短须，靛蓝头巾，深蓝短披肩、暗纹长袍，银扣，宽腰带，黑靴','磁性男主播','公主，请跟我回去。')]
def info(i):
 name,desc,voice,s=cast[i];cid='c'+str(74+i)
 return name,desc,cid,lib/cid/'extra-01'
def job(i):
 name,desc,cid,f=info(i)
 if 'portraits' in sys.argv:return generate(f/'portrait.png','原创古装电影选角定妆照。一个中国人，'+desc+'。自然中性表情直视相机，头顶至胸口完整入画，浅灰无缝背景，细腻真实的皮肤纹理，自然光，清晰写实，无文字、无道具、无人陪衬。',[])
 if 'voices' in sys.argv:
  q=read(w/'remote_catalog.json');vs={i['name']:i['id'] for i in next(j for j in q['models'] if j['id']==q['default_voice_model'])['voices']}
  p=f/'voice/manifest.json'
  if p.exists():return
  save(p,dict(voice=dict(voice_id=vs[cast[i][2]]),items=[dict(id='sample',text=cast[i][3])]))
  with (p.parent/'audit.log').open('x',encoding='utf8') as log:
   rc=subprocess.run([sys.executable,'tools/media_audio.py',p],stdout=log,stderr=subprocess.STDOUT).returncode
  print(cid,rc,flush=True);return rc
 if 'views' in sys.argv:return generate(f/'views.png','同一演员的电影服装定妆全身三视图。锁定参考肖像面貌、发型和衣饰。'+desc+'。横向16:9，一排三格，左正面，中严格九十度侧身，右背面；同等身高，直立全身从头到鞋底留有余量。双手自然下垂。真实皮肤、纺织纤维。干净浅灰棚拍，自然光，无字无框无水印。',[f/'portrait.png'])
 if 'expressions' in sys.argv:return generate(f/'expressions.png','为参考照片同一演员拍三张等宽并排的肩部以上电影面部特写，左开心，中悲伤，右愤怒。锁定参考原照五官、年龄、脸型、衣装和发饰。三张均正面、头顶完整。浅灰无缝背景，写实摄影，横向3:1，无字。',[f/'portrait.png',f/'views.png'])
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(1 if 'voices' in sys.argv else 3) as pool:
  for i in range(int(sys.argv[2]) if len(sys.argv)>2 else 0,int(sys.argv[3]) if len(sys.argv)>3 else len(cast),3):
   if sum(bool(v) for v in pool.map(job,range(i,i+3)))>=2:break


