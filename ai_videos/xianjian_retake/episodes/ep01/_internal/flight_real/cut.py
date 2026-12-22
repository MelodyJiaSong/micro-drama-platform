from inn import *
def perform(opts):
 C=Cut();marks=[];cues=[];tracks=[]
 def tr(k,t,i,d,v,why,f=(.05,.08),**kw):
  tracks.append(((k,t,i,d,v,f),dict(why=why,**kw)))
 def mark(n,t,at=None,title=None,descr=None):
  marks.append(mk(n,t,title,descr,at))
 def choice(k):
  if k in opts['pick']:
   row=read(z/'natural/ledger'/('ep1_s1_'+k+'.json'))
   assert row['status']=='stored'and row['sha']==sha(root/row['path'])
   return row['path']
  return k
 a,b=choice('g1'),choice('g3')
 sky='eq=saturation=.884:brightness=.003:contrast=1.023,colorbalance=rs=-.008:bs=.009:rm=.006:bm=-.006,noise=c0s=3:c0f=t+u'
 cave='eq=saturation=.868:brightness=.006:contrast=.995,colorbalance=rs=-.009:bs=.012:rm=-.002:bm=.008,noise=c0s=3:c0f=t+u'
 i,o,bi,bo=opts['trim']
 head=C.put(a,i,o,grade=opts.get('sky',sky),comment='从松林越崖，回头发现追兵，两记掌风截断前路，只得冲进水帘。')
 hole=C.put(b,bi,bo,grade=opts.get('cave',cave),comment='绕石避障。落石迫他侧闪，回正慢了半拍，剑擦壁卡住，人摔出去。')
 wake=C.total
 for n,t,at,txt,de in opts['beatsA']:
  mark(n,max(0,t-i),at-i,txt,de)
 for n,t,at,txt,de in opts['beatsB']:
  mark(n,max(hole,hole+t-bi),hole+at-bi,txt,de)
 for u,v,s in opts['subs']:cues.append([hole+u-bi,hole+v-bi,s])
 tr('g1',0,i,11.857,-22.5,'第一条同期声。脚步、风声、老妪的尖笑、出掌。排除补拍自加的喊话。',(.04,.298),points=[(0,.43),(3,-.34),(6,1.01),(7,1.3),(9.6,.4),(11,-1.4)])
 tr(a,11.54,11.54+i,hole-11.54,-23.41,'第二掌，山岩碎裂，瀑声逐渐逼近。',(.22,.28))
 tr(b,hole,bi,wake-hole,-21.7,'瀑布、掠过岩壁、落石、剑卡住、婶婶的呼唤',(.025,.065),points=opts['levelB'])
 witch=opts['witch']-i
 intro=witch+.52
 tr(score,0,43.11,intro,-8.85,'《两崖之间》第一步起弦，越崖处拉开',(.088,.79),manual=True,points=[(0,.32),(1.27,0),(3.0,1.2),(4.21,1.72),(intro-.65,0),(intro,-2)])
 tr('Pal98/3.AVI',witch-.48,opts.get('source',12.54),hole-witch+.56,-12.19,'实机配乐衔接追击、山崩',(.49,.94),manual=True,points=[(0,-1),(2,-2.4),(5,-.5),(8,1.5),(hole-witch,1.32)])
 tr('Pal98/3.AVI',hole-.41,23.02,min(wake-hole-2.05,11.06),-32.7,'穿瀑后切低音部，落石回声里退出',(.48,.98))
 lodge(C,marks,cues,tracks)
 print('hole',hole,'wake',wake,'sources',opts['pick'],flush=True)
 picture(C,marks,cues,tracks,do='test'not in sys.argv)
if __name__=='__main__':perform(read(z/('final.json'if 'final'in sys.argv else 'try.json')))

