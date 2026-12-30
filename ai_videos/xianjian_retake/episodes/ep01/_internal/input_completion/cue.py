from base import *
# 将画面时间线上跨剪接点重复出现的字幕按语义分配给实际开口镜头。
cues={1:{6:'都怪这床！'},2:{9:'除了老板、伙计，其余的人，都请出去。',14:'拿着。',15:'这几天，照我说的办，少不了你的赏钱。',17:'五百文！',18:'今儿可真碰上财神爷了。',20:'逍遥，你来得正好。',21:'快把门口那个要饭的赶走，',22:'别耽误咱们做生意。'},
3:{6:'不成，不成！给婶婶知道了，我准挨骂。',7:'你赶快走吧。',8:'拜托嘛，小兄弟。',9:'我只要喝一小口就行了。'},
4:{1:'这房间看起来蛮舒服的，',2:'',3:'今天总算可以好好睡一觉。',7:'对了，就是那盘。',8:'赶快端去给楼上的客官。'},
6:{9:'咦，人呢？'},7:{7:'记得哦！',9:'要新鲜的才买。'},
23:{1:'你跑哪儿去了？',2:'你婶婶病倒了，你知不知道！',5:'久病未医，加上操劳过度，',6:'恐怕……没指望了。'},
25:{2:''},26:{3:'难得你有这份孝心。菩萨也会被你感动的。',4:'菩萨？',5:'你不是想上仙灵岛求药吗？'},
27:{1:'拿这柄破天锤，把阵中六具石像逐一敲碎。通路自然会出现。',3:'我看你一片孝心，才泄漏天机。',5:'李逍遥：瘴气？　苗人头领：难道你不想救你婶婶吗？',8:''},
30:{1:'各位船工！我婶婶病危，我得去仙灵岛求仙丹。',2:'李逍遥：谁肯送我一程？　水生叔：仙灵岛四面都是暗流。',3:'就是上了岸，也找不到通道。',4:'李逍遥：水生叔！　水生叔：风浪这么大，你不要命了？',5:'',6:'张四：你想出海？这可不是闹着玩的。　李逍遥：张四哥，求你帮帮忙。我要救我婶婶的命。'},
39:{3:'仙女姐姐，我只求一颗仙丹。',6:'你先退五丈……',7:'不，十丈！不许回头！',10:''},40:{1:'',3:'',8:'仙女饶命！',9:'下次不敢了！'},42:{2:''},43:{1:'这是紫金丹。',2:'让你婶婶服下，睡上几个时辰就好了。',5:'那……菩萨娘娘？',7:'在下姓李，名逍遥。',10:'那可说好了。不许赖皮。'},84:{1:'少啰嗦，这包袱拿着！'}}
speaker={'s3_st5':'醉道士','s3_st6':'李逍遥','s23_st2':'洪大夫','s23_st6':'洪大夫','s23_st7':'李逍遥','s24_st3':'李逍遥','s24_st4':'王小虎','s27_st2':'李逍遥','s27_st3':'苗人头领','s27_st5':'李逍遥 苗人头领','s30_st1':'李逍遥','s30_st2':'李逍遥 水生叔','s30_st4':'李逍遥 水生叔','s30_st6':'张四 李逍遥','s43_st5':'李逍遥','s43_st7':'李逍遥','s43_st10':'赵灵儿'}
visual={'s12_st1':[27,28],'s14_st7':[1],'s27_st9':[1],'s34_st22':[1],'s37_st7':[1],'s39_st9':[1],'s39_st10':[1],'s39_st11':[1],'s30_st1':[1,31],'s30_st2':[1,9],'s30_st4':[1,9],'s30_st6':[1,29],'s42_st3':[1]}
voice_only={'s12_st1','s14_st7','s23_st2','s23_st6','s23_st7','s24_st3','s24_st4','s27_st2','s27_st3','s27_st9','s34_st22','s36_st7','s37_st7','s39_st5','s39_st11','s40_st2'}
def adjust(r):
 st=r['key'];k,num=map(int,st[1:].split('_st'))
 t=cues.get(k,{}).get(num,r['subtitle']).replace('〔待配音〕','').replace('婶婶「','').replace('」','')
 r['subtitle']=t
 if not t:r['speakers']=[]
 elif st in speaker:r['speakers']=speaker[st].split()
 if st=='s84_st1':r['detail']='李大娘把手卷、旧铁剑、疗伤药、绣花鞋、玉镯与铜钱包进蓝布里，递给逍遥。'
 if st=='s27_st5':r['off']=['李逍遥']
 if st in voice_only:r['off']=r['speakers']
 return r
if __name__=='__main__':
 from stageplan import palette
 changed=read(w/'revised.json');base=read(w/'design.json')
 for key,ids in visual.items():
  k=key.split('_')[0];rows=changed.setdefault(k,base[k]);r=next(r for r in rows if r['key']==key)
  orig=r['actors'];r['actors']=[]
  for j,c in enumerate(ids):
   p=next(p for p in packs.values() if p['characterId']=='c'+str(c))
   col,mark,shape=palette[j]
   r['actors'].append(dict(name=p['character'],pid=p['id'],x=round((j-(len(ids)-1)*.5)*1.1,2),y=0,h=1.78 if c==1 else 1.65,pose='standing',color=col,shape=shape,mark=mark,face='右前' if not j else '左前',target=None))
  if len(ids)>1:r.update(close=False,eye=1.12,dist=5.5,lens=40+r['num']*.13)
 save(w/'revised.json',changed);save(w/'newkeys.json',sorted(set(st.split('_')[0] for st in visual)))

