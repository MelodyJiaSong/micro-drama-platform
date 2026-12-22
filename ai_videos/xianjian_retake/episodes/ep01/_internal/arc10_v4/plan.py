from town import *
from speech import *
import collections
aliases={'来福婶':15,'旺财嫂':14,'阿珠':20,'香兰':19,'鱼嫂':23,'猪肉张':10,'买果妇人':11,'水果贩':12,'卖菜老杨':21,'卖酱老苏':22,'卖包子':13,'水生叔':9,'方老板':8,'丁家姑娘':19,'乡邻':19,'孩子':42,'小妹':43,'艺人':44,'看客':45,'老伯':46,'老人':47,'老妇':48,'小孩':54,'母亲':57,'小姑娘':61,'酒客':62,'同桌':63,'恶汉':65,'众人':67,'家仆':68,'观众':69,'丫鬟':70}
for i in range(1,41):aliases[actor(i).name.split('_',1)[1]]=i
for i in roster:aliases[roster[i][0]]=i
def ident(g,who,index):
 who=who.split('（')[0]
 if who in ('包袱里','碑文','手卷','破阵','信中'):return 0
 if who=='苗人':return 4 if g==64 or index in [1,6] else 5
 if who=='街坊':return {100:51,101:53,103:58,104:60}[g]
 if who=='小贩':return 50 if g==100 else 55
 if who=='路人':return 52 if g==101 else 56
 return aliases[who]
def cueinfo(n):
 a=read(p/f'ep{n:02}_arc_v3/audio_preview.json')
 counts=collections.Counter()
 for j,r in enumerate(a['cues']):
  g=int(r['chapter'][1:]);counts[g]+=1
  key=f'{g:03}_{counts[g]}'
  i=ident(g,r['who'],counts[g])
  line=r['text'].removeprefix(r['who']+'　')
  yield key,g,i,j,r,line
def make():
 speech=[];people={}
 for n in range(1,11):
  for k,g,i,j,r,line in cueinfo(n):
   if not i:continue
   v=roster[i][3]if i in roster else i
   if i==68:v='开朗学长'
   if i==64:v='豪放男子'
   info=[n,g,r['shot'],r['who'],line,k]
   people.setdefault(i,[]).append(info)
   if g<48:continue
   style='年轻人率真地说' if i==1 else '自然对话，吐字清晰'
   if g in (71,72,73,74,80,81,94,95,118):style='心痛又担心，声音轻而清楚，克制不夸张'
   elif g in (52,64,66,76,77,78,90,93,113,114):style='迎面对峙，语气果决有力'
   elif g in (58,59,82,83,87,109,119):style='语气亲切，有自然的笑意'
   if k=='049_1':style='船上候了一天的朋友终于见到对方，口气又急又喜'
   speech.append([k,r['who'],v,line,style])
 save(w/'people.json',people)
 save(w/'speechplan.json',speech)
 print(len(speech),len(people),sorted(people),set(a[2]for a in speech if type(a[2])==str)-voices.keys())
if __name__=='__main__':make()
