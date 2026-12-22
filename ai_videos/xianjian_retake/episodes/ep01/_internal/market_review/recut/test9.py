from scan9 import *
imgs=[];pairs=[]
for i,sec,crop in [(6,[0,26,150,186,197,209,220,239],None),(13,[1,9,14,21],None),(16,[8,65,89,132],(534,180,736)),(16,[10,68,94,138],(15,432,512)),(17,[4,60,142,203],None),(8,[390,406,423,440],(55,126,736))]:
 d=ed[i];p=take(d['source'],sec)
 for k,x in p.items():
  if crop:
   a,c,u=crop;x=x[c:c+u*9//16,a:a+u]
  pairs.append((len(imgs),str(i)+' #'+str(k)));imgs.append(x)
sheet('options',imgs,pairs,4,245)
