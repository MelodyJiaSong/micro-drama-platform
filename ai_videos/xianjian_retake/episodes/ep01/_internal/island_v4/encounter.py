from proof import *
def meeting():
 dest=E/'previews/first_meeting_zl75'
 o=Film(dest);lines=[u for u in rd(T/'edit.json')['lines']if u['scene']>='s38'];art=I/'meet'
 def pic(k,j,txt,n=3.1,sub=None,num=None,crop=(1,.5,.5),blend=3,desc=None):
  start=o.t
  if num!=None:
   line=lines[num];z=line['source_b']-line['source_a'];n=max(n,z+.79)
  if k=='name'and not(art/'name.png').is_file():
   k,j,crop=[('promise',2,(1.15,.42,.3)),('promise',1,(1.55,.24,.28)),('pill',1,(1.37,.86,.13)),('pill',3,(1.4,.04,.4))][j]
  o.add(txt,art/(k+'.png') if j!=None else img(k),n,box=j,crop=crop,blend=blend,desc=desc or txt)
  if sub:o.cue(start+.25,n-.43,sub)
  if num!=None:
   line=lines[num];z=line['source_b']-line['source_a']
   o.sound(raw(line['key'][5:]),line['source_a']-.105,z+.225,start+.275,-17.3,.026)
   o.cue(start+.38,max(z,1.12),line['text'])
 o.chapter('s38','S38 · 有水声')
 pic('signal',0,'石径尽头',4.6,num=0)
 pic('signal',1,'不是要找的药',2.9,'（心声）止血草……治不了婶婶的病。')
 pic('signal',2,'伸手试路',3.5,'（心声）怎么又绕不出去了？')
 pic('signal',3,'树后有水声',2.5)
 pic('willow',None,'水声从岸边传来',3.2,blend=9)
 pic('spring',0,'蓝披风和花簪',3.3)
 pic('spring',1,'隔水初见',4.6,desc='她穿好长衣，在泉边坐着，用木瓢舀水。')
 pic('spring',2,'清水淌过发梢',2.8)
 pic('spring',3,'枯枝响了一声',2.7)
 # Only his side of the bank. The matching source shot ends before the female lead appears.
 t=o.t
 if (art/'plan.png').exists():
  pic('plan',0,'慌忙转身',2.1)
  pic('plan',1,'身后的路也不通',2.9,'（心声）婶婶还等着我呢。')
  pic('plan',2,'一眼看见蓝披风',2.6)
  pic('plan',3,'背过身拿起披风',3,'（心声）她肯停下来听我说一句就好。')
 else:
  o.add('听见动静，回过身',raw('38_g1'),2.84,5.22);o.cue(t+.42,2.16,'（心声）她要是一走，我又得往哪儿找？')
  pic('spring',0,'披风还在',2.45,'（心声）婶婶可等不起。',crop=(1.4,.67,.47))
  pic('ask',1,'心虚地拿起来',2.82,'（心声）只问一句。问完就还。',crop=(1.93,.36,.94))
 o.chapter('s39','S39 · 退开十丈')
 pic('ask',0,'树桩空了',2.9,crop=(1.29,.2,.41),desc='她伸手找披风，抬眼望向石径。')
 pic('ask',2,'先问来人',num=1,crop=(1.25,.41,.26))
 pic('ask',1,'捧衣求药',num=2)
 pic('ask',2,'仙丹不能给人',num=3,crop=(1.17,.4,.17))
 pic('ask',3,'先把披风还了',2.92,'（心声）拿人家的东西求人，真糊涂。')
 pic('ten',0,'五丈不够',num=4,crop=(1.075,.41,.23))
 pic('ten',1,'一步一步走远',4.1,num=5)
 pic('ten',2,'披衣以后',2.77)
 pic('ten',3,'他等了一会儿',3.06,num=6)
 t=o.t;pic('thunder',0,'树桩旁没了人',2.6)
 o.chapter('s40','S40 · 雷落在两人之间')
 pic('thunder',1,'她还在生气',2.3)
 t1=o.t;pic('thunder',2,'雷击在脚前',1.75,blend=0)
 o.sound(raw('40_g1'),.23,3.12,t1-.57,-19,.22)
 pic('thunder',3,'隔着碎石求饶',num=7)
 pic('truth',0,'要他把话说清楚',num=8)
 pic('truth',1,'说出求药的缘由',num=9)
 pic('truth',3,'她把手放下了',num=10)
 pic('truth',2,'起身行礼',num=11)
 pic('truth',3,'她问起他的爹娘',num=12,crop=(1.21,.61,.26))
 pic('walk',0,'说起抚养自己的婶婶',num=13,crop=(1.67,.14,.28))
 pic('walk',0,'原来你也一样',3.55,num=14)
 pic('walk',1,'她第一次主动伸手',num=15)
 o.chapter('s41','S41 · 水月宫前')
 pic('walk',2,'同走一条路',3.29,blend=8)
 pic('walk',3,'沿石桥进宫',5.34,blend=8)
 pic('door',0,'听门内的动静',num=16)
 pic('door',1,'他认错了人',num=17)
 pic('door',2,'趁姥姥不在',num=18)
 o.chapter('s42','S42 · 清池')
 pic('door',3,'殿内水光',4.7,blend=10)
 pic('pill',0,'她去取药',3.2,num=19)
 pic('pill',0,'等在池边',2.31,crop=(1.77,.92,.37),blend=1)
 o.chapter('s43','S43 · 原来你叫灵儿')
 pic('pill',1,'如何服药',num=20)
 pic('pill',2,'双手接过紫金丹',2.42)
 pic('pill',3,'收好药，郑重行礼',num=21)
 for j,txt in enumerate(['仙女？','改口又错','她先告诉他名字','逍遥回礼']):pic('name',j,txt,2.72,num=j+22)
 for j,txt in enumerate(['窗外有什么','第一次邀约','说定了','一言为定']):pic('promise',j,txt,3.81 if j==3 else 2.94,num=j+26)
 v=o.tags
 o.finish([(77,'A',0,v['s39']+1,-27,1.8),(65,'game',v['s39']-1,v['s40']+.98,-28.8,1.49),(65,'B',t1+2,v['s41']+1,-30,1.6),(77,'game',v['s41']-1.2,v['s43']+.3,-27,1.6),(12,'A',v['s43']-1.57,o.t,-27,2)],'桃花泉边 · 初遇','ep04','ZL75 有声分镜 · 沿用初版角色对白，内心话仅有字幕。先看见、再听见问话、归还披风、退开、雷落在前方，最后才互报姓名。',['全程完整衣装，以舀水洗发交代泉边初遇。取披风是逍遥着急之下的错招，先还再求。','只用新人物卡生成的灵儿分镜，未混入上一版灵儿画面。披风、发饰和手的细节还需出片前复核。','保留原台词试音。画面供审看，未提交新视频。'])
if __name__=='__main__':meeting()
