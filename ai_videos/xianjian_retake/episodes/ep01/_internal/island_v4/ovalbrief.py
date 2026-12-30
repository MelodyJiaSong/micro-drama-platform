from ovaltake import *
prompt="""30秒横屏写实古装动作电影，真人实景，雨后巨榕、溪水、裂岩、远瀑和青绿雾气，光线连贯。为了赶路救人，一个从未学过武功的年轻旅人必须闯过山道。五幅图只给地貌、叶怪和双方的起始距离，不是逐帧动作。每张图左边的白椭圆只是同一个人的位置，拍摄时彻底换成真人，全片看不到白色椭圆、标记或模型。人始终是同一个二十岁青年，黑色高马尾、米色交领短衫、深灰绑腿、皮护腕，右后腰小灰布挎袋。右手握同一把齐腿长的微弯单刃钢刀，左腰空鞘。急迫，警觉，只会靠本能横刀格挡、侧闪和挥砍。
从山涧另一侧横拍，先以开阔大全景看清人左敌右和中间十米长的湿石路。用少量顺势跟拍和自然剪接，保持全身、地面和双方距离清楚。接招先让对手跑完距离，碰到刀才受力，格挡时刀身横在胸前，以刀身中段承力，曲肘卸力。实速、迅疾、灵活，有起势和回力。让演员自然做出手脚、重心、表情和反应，勿摆姿势。
前十四秒。@图片1 先看清两只膝高的黄绿小叶妖。靠路面的那只抖掉水珠，右上方瀑布前矮石上的另一只紧接着爬上石顶，向前探出完整轮廓，红眼先后亮起。青年望向右方唯一的路，攥紧挎袋，急着闯过去。路面那只沿石路冲近，蹬地一扑，青年横刀格退。@图片2 高处那只趁机冲来，他只用一步闪到树侧，第二只擦过树扑空，树始终立着。立刻回到空地，趁它们被树根隔开，踏步追上第一只，一刀劈散。听见后方动静，转身避开第二只的低扑，追上落点下劈。两堆碎叶分处路面，树旁不缠斗。
后十六秒。停步喘气。@图片3 右端裂岩后才探出一只齐人高、两枚卷叶角的墨绿大叶妖。它在远端甩来一根长藤，青年横刀挡开。@图片4 远处体积看起来小是透视，它始终是两只卷角、深绿色巨大叶甲的同一只大妖。让它在裂岩前伸直粗壮根足，身高与人齐平，体量足有小妖的三倍，立刻施法，脚下湿叶先动，卷成一道竖直、轮廓清楚的龙卷风，风柱沿路由右向左扫过。让观众看清风跨过长路，打中青年一次，他踉跄退到树边，稳住脚。大妖仍在原地。
末段，风停后大妖才腾跃追扑，青年横刀接住，双方震开。@图片5 大妖落地甩第二鞭，叶甲掀开露出主根，青年拨开藤梢，趁机冲入一刀够得到的距离，斩断主根。大妖失力伏倒，他收刀喘息，望向通开的山路。无倒树，无新敌人，青年不施法。声音保留水声、脚步、喘息、刀刃撞击、叶片撕裂和风声。没有人说话，没有旁白、字幕、文字、背景音乐或配乐。"""
def prepare():
 assert d['revision']=='clay' and d['board']==sha(Z/'audio_preview.json')==rd(U/'viewcheck.json')['board']
 assert [k['id']for k in d['candidates']]==['K01','K04','K09','K11','K14']
 assert not(T/'sent.json').exists()
 x=T/'prompt.txt'
 if x.exists()and x.read_text('utf8')!=prompt:
  assert sha(x)==sha(T/'round1/prompt.txt');x.write_text(prompt,encoding='utf8')
 else:x.write_text(prompt,'utf8')
 imgs=[]
 for n,k in enumerate(d['candidates'],1):
  f=R/k['src'];assert sha(f)==k['sha']
  assert Image.open(f).size==(1280,720)
  out=T/'upload'/('%02d_%s.png'%(n,k['id']));out.parent.mkdir(exist_ok=True)
  if not out.exists():shutil.copyfile(f,out)
  assert sha(out)==k['sha']
  imgs.append(dict(tag='@图片'+str(n),kind='image',source=k['src'],upload=rel(out),sha256=k['sha']))
 assert len(list(out.parent.iterdir()))==5
 assert '视频' not in prompt and '音频'not in prompt and len(prompt)<1800
 wr(T/'trial.json',dict(user=say,reviewVersion=rd(Z/'audio_preview.json')['editVersion'],board=d['board'],scope='EP03 S32–33 合为一次 30 秒林战试拍，非正片替换；不提交第二条。',model='seedance2.5',duration=30,resolution='720p',ratio='16:9',prompt=sha(x),refs=imgs))
 print(rel(T),sha(T/'trial.json'),len(prompt))
if __name__=='__main__':prepare()
