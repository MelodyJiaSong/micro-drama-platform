from tidereel import *
from broadvoice import BR,bv,lines
import tidereel as reel
O=reel.O=BR;DUB=BR/'used';DUB.mkdir(exist_ok=True)
allclips=reel.allclips=intro+[(O/f'motion{n}.mp4',0,720,'null','动作预演','')for n in (32,33)]+tail
def clip(k):
 p=E/'audio/preview/yu_hang_voice'/('s'+k[:2]);f=next(p.rglob('s'+k+'.wav'))
 assert sha(f)==rd(p/'_internal'/('s'+k+'.json'))['sha256']==rd(p/'qa'/('s'+k+'-words.json'))['sha256']
 return f
old=Y/'sync.wav'
assert sha(old)==rd(Y/'01.json')['sync']
performance=[
 (8.90,10.84,'心声','我只求一颗仙丹。',clip('39_03'),1.446,2.76),
 (25.31,26.42,'心声','咦？',old,342.838,343.516),
 (37.33,39.27,'回忆·酒剑仙','你不是很想学剑吗？',old,319.064,320.804),
 (39.36,41.64,'回忆·逍遥','你……你要教我剑法？',old,327.544,329.581),
 (53.04,56.23,'心声','可我再不回去，婶婶就等不到了。',clip('46_06'),.412,3.144),
 (76.92,79.64,'心声','拼了命，我也要医好她！',T/'head/direct.wav',82.64,84.788)]
source='existing'
if (bv/'approved.json').exists():
 performance=[(*t[:2],'心声',r['text'],R/r['path'],r['start'],r['stop'])for t,r in zip([(8.3,13.03),(23.75,28.46),(29.27,31.46),(37.6,42.03),(50.98,53.3),(55.91,58.74),(77.1,79.72)],rd(bv/'approved.json'))]
 assert [i[3]for i in performance]==lines
 source='new'
vt=reel.vt=[(x,y)for x,y,*_ in performance]
vwords=reel.vwords=[r[3]for r in performance]
wordline=reel.wordline=speech0+[[x,y,f'（{label}）'+text]for x,y,label,text,*_ in performance]
def timeline():
 entries=[dict(text=text,label=label,path=rel(p),sha=sha(p),start=l,stop=u,at=x,end=y)for x,y,label,text,p,l,u in performance]
 assert len(entries)>=6 and all(0<u-l<=y-x+.03 for x,y,label,text,p,l,u in performance)
 save(DUB/'aligned.json',entries)
 save(DUB/'credits.json',dict(type=source,lines=wordline))
 film()
if __name__=='__main__':timeline()

