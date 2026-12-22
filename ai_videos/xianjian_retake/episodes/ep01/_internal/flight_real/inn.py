from room import *
def lodge(C,marks,cues,tracks):
 bed='eq=saturation=.908:brightness=.004:contrast=1.003,colorbalance=rm=-.014:bm=.013'
 def tr(k,t,i,d,v,why,f=(.05,.08),**kw):
  tracks.append(((k,t,i,d,v,f),dict(why=why,**kw)))
 def mark(n,t,at=None,title=None,descr=None):
  marks.append(mk(n,t,title,descr,at))
 start=C.total
 reuse(C,marks,cues,tracks,'st19',0,bed)
 prior=ed['sources']['g8']['file']
 end=read(z.parent/'s1_summit/ledger/ep1_s1_g8.json')['path']
 assert end in ed['sources']
 h=C.put(prior,.875,2.79,grade=bed,comment='等婶婶走远，俯身望向床脚。')
 tr(prior,h,.875,1.916,-26,'楼梯上的脚步')
 mark(19,h,h+1.12,'等她走远','他瞟了眼门口，这才肯露出笑来。')
 p=C.put('st19',1.375,2.20833,zoom=1.54,pan=.555,tilt=.97,grade=bed,comment='指尖勾住暗缝。木板从平地翻起，露出直杆。')
 C.put('g8',3.0,3.7083333,zoom=1.88,pan=.6,tilt=.041,grade=bed,comment='趁四下无人，偷笑一下。')
 C.put('st19',2.916667,5.46,zoom=1.38,pan=.68,tilt=.84,grade=bed,comment='指尖松开，暗板抬起。')
 tr('st19',p,1.375,4.09,-24.5,'木板弹开，轴转动',(.1,.12))
 mark(43,p,p+.624,'暗缝','手指沿床脚摸到木缝，往里扣了一下。')
 mark(44,p+1.54,p+3.78,'只有一根直杆','上翻的木板下，竖杆伸进暗处。')
 peek=C.put('g8',6,9.25,zoom=1.454,pan=.396,tilt=.247,grade=bed,comment='他低头盘算着怎么溜出去。')
 off=peek-6
 tr('g8',peek-.08,5.92,2.89,-20,'探头低语。')
 turn=C.put('g8',9.25,12.792,grade=bed,comment='李大侠三个字喊住了他。')
 tr(prior,off+8.805,9.38,2.944,-20.65,'接回原版 L4 的两句画外喊话，保留“还得我”。',(.04,.09))
 tr('g8',off+11.86,11.86,.976,-20.2,'人物回头应声',(.08,.052))
 mark(20,off+8.83,off+10.41)
 cues.extend([[off+a,off+b,txt[2]] for (a,b),txt in zip([(6.50,8.62),(8.87,9.67),(10.15,11.81),(12.27,13.08)],ed['subs'][-4:])])
 close=C.put('st21',1.417,3.79,zoom=1.505,pan=.012,tilt=.943,grade=bed,comment='暗门回落，木纹再次对上。')
 tr('st21',close,1.417,2.375,-24,'木板合拢',(.07,.15))
 mark(21,close,close+.59)
 mark(45,close+1.47,close+2.09,'严丝合缝','指尖压实接缝，地板恢复平整。')
 out=C.put(end,14.88,17,grade=bed+',fade=t=out:st=1.63:d=0.45',comment='白巾搭上肩，认命下楼。')
 tr(end,out-.07,14.81,2.19,-23.7,'脚步、店巾与出门。',(.075,.29))
 mark(22,out,out+.69)
 tr(motif,close-.33,40.64,C.total-close+.33,-31.5,'拨弦收尾',(.89,.69))
 print('wake',start,'hatch',h,'close',close,'exit',out)
if __name__=='__main__':
 c=Cut();c.frame=840;m=[];l=[];tr=[]
 lodge(c,m,l,tr)
 for row in c.edits:
  if row['start']>=840+1936 or row['key']=='st19':c.piece(row)
 print('ok')
