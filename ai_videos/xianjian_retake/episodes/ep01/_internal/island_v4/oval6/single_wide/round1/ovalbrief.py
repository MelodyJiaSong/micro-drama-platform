from ovaltake import *
prompt="""24秒横屏写实古装动作电影，真人实景，雨后巨榕、溪水、裂岩、远瀑和青绿雾气，光线连贯。为了赶路救人，一个从未学过武功的年轻旅人必须闯过山道。五幅图只给地貌、叶怪和双方的起始距离，不是逐帧动作。每张图左边的白椭圆只是同一个人的位置，拍摄时彻底换成真人，全片看不到白色椭圆、标记或模型。人始终是同一个二十岁青年，黑色高马尾、米色交领短衫、深灰绑腿、皮护腕，右后腰小灰布挎袋。右手握同一把齐腿长的微弯单刃钢刀，左腰空鞘。急迫，警觉，只会靠本能横刀格挡、侧闪和挥砍。
从山涧另一侧横拍，先以开阔大全景看清人左敌右和中间十米长的湿石路。用少量顺势跟拍和自然剪接，保持全身、地面和双方距离清楚。接招先让对手跑完距离，碰到刀才受力，格挡时刀身横在胸前，以刀身中段承力，曲肘卸力。实速、迅疾、灵活，有起势和回力。让演员自然做出手脚、重心、表情和反应，勿摆姿势。
前十秒，@图片1 两只膝高黄绿小叶妖分守路面和右侧高石，红眼一亮，前一只接连蹬地、跃扑，青年惊险横刀挡退。@图片2 另一只从石上冲下，他闪身绕到左边榕树后，扑击落空，树始终立着。他趁两只被树分隔，跨步挡开近的一只，顺势劈散成碎叶。第二只沿地低扑，青年错步侧让，转身下劈，第二只也散作落叶。只剩两堆碎叶。
短暂停步喘气。@图片3 右端裂岩后才探出一只齐人高、两枚卷叶角的墨绿大叶妖。它在远端甩来一根长藤，青年横刀挡开。@图片4 大妖立即施法，脚下湿叶先动，卷成一道竖直、轮廓清楚的龙卷风，风柱沿路由右向左扫过。让观众看清风跨过长路，打中青年一次，他踉跄退到树边，稳住脚。大妖仍在原地。
末段，风停后大妖才腾跃追扑，青年横刀接住，双方震开。@图片5 大妖落地甩第二鞭，叶甲掀开露出主根，青年拨开藤梢，趁机冲入一刀够得到的距离，斩断主根。大妖失力伏倒，他收刀喘息，望向通开的山路。无倒树，无新敌人，青年不施法。声音保留水声、脚步、喘息、刀刃撞击、叶片撕裂和风声。没有人说话，没有旁白、字幕、文字、背景音乐或配乐。"""
def prepare():
 assert d['revision']=='clay' and d['board']==sha(Z/'audio_preview.json')==rd(U/'viewcheck.json')['board']
 assert [k['id']for k in d['candidates']]==['K01','K04','K09','K11','K14']
 assert not(T/'sent.json').exists()
 x=T/'prompt.txt'
 if x.exists():assert x.read_text('utf8')==prompt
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
 wr(T/'trial.json',dict(user=say,reviewVersion=rd(Z/'audio_preview.json')['editVersion'],board=d['board'],scope='EP03 S32–33 合为一次 24 秒林战试拍，非正片替换；不提交第二条。',model='seedance2.5',duration=24,resolution='720p',ratio='16:9',prompt=sha(x),refs=imgs))
 print(rel(T),sha(T/'trial.json'),len(prompt))
if __name__=='__main__':prepare()
