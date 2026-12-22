from proof import *
old=dest/'X46.png'
assert not old.exists()
log=receipts()[old][-1]
assert log['event']=='error' and 'failed' in log['error'] and '网络请求发送错误' in log['error']
f=dest/'X46b.png'
q=base/'prompts/X46b.txt'
s="""古装真人电影《仙剑奇侠传》李逍遥，余杭客栈小伙计，22岁的中国男青年，英俊到一眼惊艳，灿烂阳光，眉眼清澈坦荡，笑里藏着顽皮。拍摄他靠在清晨的客栈竹篱前，一阵风吹过来，他终于忍不住笑的瞬间。近乎正脸直接看向镜头，眉梢扬起，眼睛含着光，嘴角微微分开，干净利落的极浅露齿笑，暖意从眼睛里漫出来。中长鹅蛋脸，颌角向内收得流畅而立体，清晰眉骨与秀长剑眉，外双，漂亮的稍上扬桃花眼，清秀挺拔的鼻骨，嘴唇有自然弧度，额头饱满，健康蜜色的真实皮肤，无胡须。
身材是练自由泳的年轻运动员的比例，挺拔有力量，平直宽肩、结实三角肌与上胸把衣料撑起，腰窄利落，肩腰呈自然倒三角。黑发高马尾，以窄米白布带系住，双飘尾，额前自然中分，两绺碎发让出双眼。身穿洗旧米麻色交领短衫，赭棕细里领，米色短外袖叠着白长袖，前臂黑色布条，胸骨下缘到腹部为厚实宽黑布护腹，窄黑布束腰，下面米白下摆。胸腹遮严，朴素无饰，肩上没有毛巾。双臂自然垂落。
竖幅4:5高清单人试镜照，65mm电影镜头平视近景，景别从头顶高马尾至黑腰封下缘，整张脸约占画面高度三分之一，双肩外缘入镜，双手置于画幅外。早晨暖金边光勾勒发丝，背景是虚化的翠竹枝叶和青灰屋檐，柔和天光照亮面孔，细节清晰，真实自然的电影质感，生机勃勃。整张图只有他一人，无字无水印无边框无拼贴。"""
q.write_text(s,encoding='utf8')
with (base/'X46b.log').open('xb')as w:
 r=subprocess.run([sys.executable,'tools/codex_image.py','--out',rel(f),'--prompt-file',rel(q)],cwd=root,stdout=w,stderr=subprocess.STDOUT)
print('X46b',r.returncode,f.exists())
raise SystemExit(r.returncode)

