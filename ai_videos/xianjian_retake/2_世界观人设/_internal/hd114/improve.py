from pathlib import Path
import json
w=Path(__file__).parent
def patch(name,pairs):
 p=w/(name+'.py');s=p.read_text('utf-8-sig')
 for a,b in pairs:
  assert a in s,a
  s=s.replace(a,b)
 p.write_text(s,'utf8')
m={}
for c,desc in [('lower','床靠北墙，靛青布床帐，东侧一扇窄格窗，窗下一张方桌与青瓷壶，西墙一个矮木箱，南墙旧木门。'),('annex','窄长小厢房，西墙沿墙一张木榻、麻色蚊帐，北墙格窗漏下竹影，南墙木门旁有铜盆架，床尾一张矮茶桌和条凳。')]:
 for v in ['front','reverse','side','wide','plan']:m['yuhang/'+c+'/'+v]='镜头在一层封闭的私人小卧房内，江南平价木客栈，天花低，仅约十二平方米，绝对看不到楼梯、柜台、回廊或大堂。'+desc
m['black/map194/reverse']='摄影师走到街尾背靠山墙，朝长街原起点的横巷拍摄，从左侧旧铺面的门檐底下向右斜拍，近处门框与石柱基础入画，远处街道在空屋处横向转折，禁止再次拍摄中央消失点的直街。'
(w/'revisions.json').write_text(json.dumps(m,ensure_ascii=False),'utf8')
patch('queue114',[
 ('def folder(i,c):return w/i/(\'inn_gate\' if c==\'inn\' else c)',"""from revisions import *
from batch import w
def folder(i,c,v):return w/i/dest(i,c,v)"""),
 ('root=folder(i,c);','root=folder(i,c,v);'),("ref=root/'front.png'","ref=folder(i,c,'front')/'front.png'"),
 ('text=prompt(i,c,v)',"""text=prompt(i,c,v)
 if extra(i,c,v):
  if i=='yuhang':text=text.replace(hints[i],'')
  text+=extra(i,c,v)
 if i=='maze':text+='莲叶巨大厚实，直径数米，足以承载一个人，扁圆略凹，舒展在真实水面。'
 if i=='island' and c in ['spark','forest']:text+='林间小径曲折通往刻有仙灵洞天的立石，石面正对来路。'"""),
 ('    root=folder(i,c)\n    for v in views:',"""    for v in views:
     root=folder(i,c,v)"""),
 ("(root/'front.png').exists()","(folder(i,c,'front')/'front.png').exists()"),
 ("   for args in choices", "   choices.sort(key=lambda a:not extra(*a))\n   for args in choices")])
patch('migrate',[
 ('new=0\n','from revisions import dest,revision\nnew=0\n'),
 ('  if e[\'views\'][label]:continue',"""  alt=revision(i,c,stem)
  if alt and e['views'][label] and not e['views'][label]['id'].endswith('_r2'):
   e['views'][label]=None;new+=1
  if e['views'][label]:continue"""),
 ("f=w/i/('inn_gate' if c=='inn' else c)/","f=w/i/dest(i,c,stem)/"),
 ("+c+'_'+stem,f,","+c+'_'+stem+('_r2' if alt else ''),f,")])
p=w/'viewed.txt';p.write_text('\n'.join(k for k in p.read_text().splitlines() if not k.startswith(('black/','yuhang/annex'))))

