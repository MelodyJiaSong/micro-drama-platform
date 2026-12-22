from isle import jobs
from scout import *
sys.path.insert(0,str(R))
from tools.character_sheet import compose
sources=I.parent/'market_review/passage/plates'
auth='好的，帮我出片EP3吧，别忘了每当遇到新的建筑，人物，background，小怪，等等，你都要先确保资产被建立好，比如多角度建筑视图，小怪的人物卡，攻击方式和动作'
assert sha(P)=='c3beff0df1e5650303de9398da63b9160239ca7107fabe8308f4140e621caee3' and sha(O['audio'])=='756beda9894bda3bdf971b4241045d5f67bfa04baed3c3a8697d3c108333c9fb'
wr(I/'listen.json',dict(approved=True,reply='已听过并认可，按这版出片',question='call_6d810fc82dc14abd9e08d395f6b33220',authorization=auth,source=rel(P),sheet=sha(P),audio=sha(O['audio']),duration=O['duration']))
out={}
def frame(p,f,g):
 f.parent.mkdir(parents=True,exist_ok=True)
 if not f.exists():subprocess.run(['ffmpeg','-loglevel','error','-i',str(p),'-vf','crop='+g,'-frames:v','1',str(f)],check=True)
def article(f,s):
 if f.exists():assert f.read_text('utf8')==s,f
 else:f.write_text(s,'utf8')
def publish(k,f):out[k]={'path':rel(f),'sha256':sha(f)}
p=jobs['knife'][0];p.parent.mkdir(exist_ok=True,parents=True)
if not p.exists():shutil.copy2(sources/'dao.png',p)
assert sha(p)==sha(sources/'dao.png')
for k,desc in [('lingzhi','赤棕色扇形灵芝带短弯根。洪大夫从药柜取出，放在纸上，交给逍遥。后续放在行囊内。'),('knife','沿用上一版孤立道具图。单刃弧背、铜护手、深色柄，鞘能完全容下刀刃。过海时佩在左腰，出鞘才见刃，入莲池前还鞘，不变成短刀或双刃剑。'),('pouch','灰麻翻盖，单枚皮扣，深褐扁带。男主在客栈外收锤，进林后仍背着，破阵时取锤。')]:
 f=jobs[k][0];publish(f.name.split('_')[0],f);article(f.with_suffix('.md'),'# '+f.stem.split('_')[1]+'\n\n'+desc+'\n\n![定妆]('+f.name+')\n')
for k,desc in [('c72','膝高。黄绿嫩叶，红眼，根足短而细。靠伏低伪装贴近人。先将两片顶叶往后压，再收根蹬地，沿低弧扑咬。扑空时前叶先着地，翻起露出根足，需要重新压低才能再扑。忘魂花粉会拖慢起跳。第二次进攻擦破右肩，不能隔空伤人。'),('c73','高至腰际。墨绿厚叶，两条卷藤高过头顶。它在路中间压阵，两只小妖分从左右逼近。卷梢先试探并捏住果实，藤身拉直后才横扫。刀背格挡时整条藤受力绷紧，断藤后反弹，重心向左翻倒。它不随小妖跳跃。'),('ill','素麻里衣，闭眼，发髻略松。病榻上两手藏在棕红被内。三视图仅约束服饰与五官。')]:
 f=jobs[k][0];home=fold(k) if k!='ill' else fold('c2')/'costumes/illness';name=home.name;v=home/'views'
 for j,ori in enumerate(('front','side','back')):frame(f,v/(name+'_'+ori+'.png'),'iw/3:ih:iw*%d/3:0'%j)
 compose(v,name);publish(k,v/(name+'_views.png'))
 if k!='ill':
  if not (home/(name+'.png')).exists():shutil.copy2(v/(name+'_front.png'),home/(name+'.png'))
  publish('attack'+k[1:],home/'skills/attack/poses.png')
 article(home/(name+'.md'),'# '+name.split('_')[-1].replace('illness','李大娘病中')+'\n\n'+desc+'\n\n![正面、侧面、背面](views/'+name+'_views.png)\n'+(''if k=='ill'else'\n## 动作分解\n\n只供动作审看。生成时使用上面的角色图，走位由动作预演控制。\n\n![准备、出击、受力、回收](skills/attack/poses.png)\n'))
for k,n,plan,angles in [
('sick','病房','门在床对面。病人头朝床右，诊桌在窗与门之间。','门口看床 窗与床 床前望门 桌旁回望'),
('door','客栈前门','用左柱和台阶固定矮凳位置，门内不能直接看到卧房。','门面 斜看台阶 由内向外 柱下俯视'),
('medicine','洪氏药铺','临街柜台后是百子柜，里门通后堂。','门面 柜台 药架 俯看柜面'),
('salt','王家盐铺','门外是盐袋，堂内陈柜与门之间留路。','门面 内景 向门外 俯视'),
('dock','水陆码头','石堤接短栈桥，桥外为泊船水道。','泊船 堤岸 贴水 俯视'),
('boat','岛岸','栈桥尽头通向林径。大船留余杭，乌篷船载两人靠岸。','滩头 上坡 船舷 俯视'),
('wood','根林','树根在路中央分岔，粗树干挡住扑来的小妖。','树根岔口 回望 根下 高位'),
('peach','桃林','老树桩临湖，沿湖石径通石桥。','树桩 湖畔石径 水边 高位'),
('garden','水月宫','双像在桥头，桥轴通宫门，莲池延伸至两侧。','正桥 门内望桥 桥侧 中轴俯视'),
('alchemy','丹室','药架靠后墙，窗光照向案，侧门去石池。','全景 窗边 回望门 高位'),
('spring','清池','青石池沿，水面有莲，丹室在隔壁。','全景 反向 池沿 高位'),
('tide','滩头','乌篷船系在栈桥，湿石路上行入林。','全景 回望 船侧 高位'),
('maze','荷叶阵','可承重浮荷穿行石桩间，武士分坐六座平台，白观音只引路。数量与击碎次序以动作预演为准。','远景 反向 水面 高位')]:
 f=jobs[k][0]
 if not f.exists():print('waiting',k);continue
 t='# '+n+'\n\n'+plan+'\n'
 for j,label in enumerate(angles.split()):
  dest=f.with_name(k+str(j+1)+'.png')
  frame(f,dest,'iw/2-4:floor(ih/2)-4:%d*iw/2+2:%d*ceil(ih/2)+2'%(j%2,j//2))
  publish(dest.stem,dest)
  t+='\n## '+label+'\n\n!['+label+']('+dest.name+')\n'
 article(f.with_suffix('.md'),t)
for k in ['gate','port','shore','woods','guanyin']:publish(k,sources/(k+'.png'))
wr(I/'index.json',out);print('indexed',len(out))
