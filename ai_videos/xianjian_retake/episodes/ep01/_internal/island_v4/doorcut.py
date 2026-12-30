from innclassic import *
from tidepublish import install
from crosspublish import validate,pictures
Z=I/'threshold_repair';Z.mkdir(exist_ok=True)
prior=H/'ep01.mp4';priorhash='1427be7cef4ce225a3a68ba4457cb62454cdb30e4fe7931cae18fbaf15343ed1'
assert sha(prior)==priorhash
f7=next((E/'scenes/s2/groups/g2/renders').rglob('*_7a187d65.mp4'))
def select():
 # Master clock and numbers use frames starting at 0, at 24 fps.
 g=next((E/'scenes/s2/groups/g2/renders').rglob('*3221c528*.mp4'))
 return [
 (3272,3297,g,11,'crop=654:368:626:24,eq=saturation=.91:brightness=.003','三位客人在廊上候着'),
 (3344,3442,g,104,'crop=850:478:430:6,eq=saturation=.91:brightness=.003','李大娘迎客，三人顺着她手势转向房门'),
 (4792,4833,cam('3_g1'),113,'crop=1032:580:248:0,eq=saturation=.92:brightness=.006','醉汉靠住木柱摆手'),
 (4864,5000,cam('3_g1'),200,'crop=970:546:306:15,eq=saturation=.92:brightness=.006','抬头讨酒，后背仍倚在原来的木柱上'),
 (5000,5076,cam('3_g2'),116,'crop=758:426:0:0,eq=saturation=.90:brightness=.003','逍遥怕挨骂，摆手让他离开'),
 (5076,5119,cam('3_st6'),32,'eq=saturation=.84:brightness=-.018','鞋跟抵在门槛内侧'),
 (5119,5182,cam('3_g2'),52,'crop=538:302:742:122,eq=saturation=.9:brightness=.003','醉汉朝逍遥伸手讨饶'),
 (6824,6860,cam('5_st3'),6,'crop=666:374:320:346,eq=saturation=.82:brightness=-.044','楼梯响起脚步声'),
 (6860,6912,cam('5_g2'),44,"crop=596:334:'max(0,394-2.75*n-0.089*n*n)':372,eq=saturation=.89:brightness=.004",'逍遥提着白瓷酒壶入画，镜头随后移向门槛'),
 (6912,6950,cam('5_g2'),101,"crop=1066:600:214:118,eq=saturation=.89:brightness=.004",'循着声响，望见右侧门柱下的醉汉'),
 (6950,7049,prior,6950,"crop=668:376:610:144",'老道仰起脸，眼睛跟着酒壶走')]
def prep():
 edits=[]
 for a,b,f,j,filters,why in select():
  n=b-a;out=Z/f'{a}.mkv'
  vf=f'fps=24,trim=start_frame={j}:end_frame={j+n},settb=1/24,setpts=N,'+filters+',scale=1280:720:flags=lanczos,setsar=1,format=yuv420p'
  opt=[]
  if a==6950:
   opt=['-ss',289]
   vf=vf.replace('start_frame=6950:end_frame=7049','start_frame=14:end_frame=113')
  run(['-threads',3,*opt,'-i',f,'-map','0:v:0','-an','-vf',vf,'-frames:v',n,'-c:v','libx264','-preset','veryfast','-threads',4,'-crf',12,'-g',24,out],Z)
  edits.append(dict(start=a,end=b,source=rel(f),inpoint=j,filter=filters,why=why,inputSHA=sha(f),cut=sha(out)))
 save(Z/'patch.json',edits)
 sample([(str(a),Z/f'{a}.mkv',[0,(b-a)//3,2*(b-a)//3,b-a-1])for a,b,*_ in select()],'testdoor',310,cols=4)
if __name__=='__main__':prep()

