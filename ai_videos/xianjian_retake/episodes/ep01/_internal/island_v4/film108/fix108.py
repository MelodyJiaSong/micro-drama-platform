from common108 import *
from audience108 import review
assert not (W/'ready.json').exists()
old=W/'round1';old.mkdir(exist_ok=True)
for f in ['cold.json','scope.json','plan.json']:
 if not(old/f).exists():shutil.copyfile(W/f,old/f)
p=read(old/'plan.json')
notes={
29:'青年被靠近镜头的路中小妖吸引，远侧树根旁那只先蹬地扑来，撞到他胸口才弹回原先的树根边。青年失衡退开。路中那只还未动。',
31:'路中小妖跃越空地，青年仓促横刀护胸。根爪撞上刀身，他被压退，路中小妖弹回路中。树根边那只始终在远侧。',
32:'青年卸去刀上的力道，转看远侧树根边刚才撞过他的那只。挡回去的那只蹲在路中。',
33:'全景保持树根边和路中两只小妖同时入画。树根边那只压低叶冠，路中那只从近侧封路，青年沉身。',
34:'树根边那只沿斜线起扑，青年侧闪，它擦身而过，落在他身后靠林子一侧。路中那只仍堵在前面。',
35:'路中小妖从近侧逼来。青年抢先挥刀，它后弹，刀落空，惯性带着人转身。远侧那只沿林沿绕回原来树根边。',
36:'路中小妖趁他挥空立即回扑。他横刀挡住，趁它下落挑中外叶，把它逼回路中。树根边那只重新蓄力。两只都还在动。',
37:'路中小妖被逼退，青年刀势未收，已转向远侧树根边先蓄力的那只。两只从两侧逼来。',
38:'俯拍全景。青年侧闪让两只挤到一条线上，转身劈中从树根边先扑过来的那只。它翻倒在树根下，路中那只急停。',
39:'树根边小妖已倒地。路中那只绕开同伴，从右侧发起下一扑，青年转身迎向它。'}
for g in p['groups'][5:]:
 for field in ('prefix','suffix','title'):
  g[field]=g[field].replace('剑','刀').replace('长身兵刃','微弯单刃长刀').replace('刀格','护手')
 for a in g['inputs']:a['name']=a['name'].replace('剑','刀')
 for s in g['shots']:
  n=s['item'];i=p['items'][n-1]
  if n in notes:s['text']=s['text'].split('秒）')[0]+'秒）'+notes[n]
  s['text']=s['text'].replace('剑','刀').replace('约第1.5秒','约第2秒').replace('开口脱口而出','脱口而出').replace('跃越','跃过')
  i['title']=i['title'].replace('剑','刀')
  i['note']=i['detail']=s['text'].split('秒）')[-1]
 f=Path(g['promptPath']);f.write_bytes(joined(g).encode());g['promptSha256']=sha(f);assert '剑'not in rd(f)
 save(f.parent/'manifest.json',g)
p['version']='film108.2';save(W/'plan.json',p)
m=read(old/'scope.json');m['hash']=sha(W/'plan.json');m['fixes']='按定稿微弯单刃长刀统一。对照白模，固定树根侧、路中两只的攻击次序与归位。认出大妖留两秒。';save(W/'scope.json',m)
q=read(R/read(old/'cold.json')['evidence'])['question'].split('\n')[0]+'第三张图是双小妖三段走位连续抽样。\n'+'\n'.join(k+' '+rd(W/k/'prompt.txt')for k in keys)
review('cold',W/'plan.json',q,[W/'assets.jpg',W/'guides.jpg',W/'small.jpg'])

