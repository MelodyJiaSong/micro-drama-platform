from tideraw import *
from tidesay import vwords,DUB
from tideblocks import parts
sea='eq=brightness=-0.061:saturation=0.72:contrast=0.97,colorbalance=rs=-0.032:bs=0.023:bm=0.036:rm=-0.042'
intro=[
 (cam('31_st2'),0,106,sea,'靠岸，张四叮嘱早回','浪退下去，船头贴岸，前方只看见一条林道。'),
 (cam('31_g2'),0,74,sea,'回身向张四道谢','渡口全景。逍遥站稳了才回头看船家。'),
 (getsource('ep1_s33_g1'),0,41,'crop=622:350:51:0','站定扫视林口','他没有马上往前冲，先想好回程怎么认路。'),
 (cam('31_st5'),0,101,'null','记住路口的老树','主观视角。先看树干分叉和压低的枝条，再看树下的小路。'),
 (cam('31_g2'),144,83,'crop=1056:594:110:116,eq=brightness=-0.031:saturation=0.79,colorbalance=bs=0.043:rm=-0.033','沿小路离开海边','镜头从包袱落到脚步，海声慢慢远了。'),
 (getsource('ep1_s32_g1'),0,75,'null','穿过树根，听见异响','鞋底踩过湿土，风把落叶推过脚边。')]
tail=[(getsource('ep1_s33_g1'),472,80,'null','收刀，循水声离开','直到藤条落定，才绕过树根往水边走。'),(getsource('ep1_s34_g1'),0,88,'null','树后是一整片荷塘','第一次从他的视线看清荷塘水路，停在入阵之前。')]
assert sum(p[2]for p in intro)==480
allclips=intro+[(O/f'motion{n}.mp4',0,720,'null','白模','')for n in (32,33)]+tail
total=sum(x[2]for x in allclips)
vt=[(8.30,12.94),(23.91,28.36),(29.16,31.39),(36.98,38.45),(38.77,42.25),(50.65,53.69),(55.62,58.93),(67.03,70.56)]
speech0=[[.76,4.18,'总算靠岸了。逍遥老弟，你可要早去早回啊！'],[4.66,5.54,'谢谢啦！']]
wordline=speech0+[[a,b,'（心声）'+x]for (a,b),x in zip(vt,vwords)]
def film():
 assert all(x[1]<y[0]for x,y in zip(wordline,wordline[1:]))
 captions('grove',wordline)
 (O/'grove.ass').write_text((W/'grove.ass').read_text('utf-8-sig').replace('YaHei,37,','YaHei,39,'),'utf-8-sig')
 cmd=[];vf=''
 for i,(p,l,n,fx,ti,dt)in enumerate(allclips):
  assert l+n<=int(info(p)[0]['nb_frames'])
  cmd+=['-threads','2','-i',p]
  vf+=f'[{i}:v]trim=start_frame={l}:end_frame={l+n},settb=1/24,setpts=N,{fx},scale=1280:720:flags=lanczos,setsar=1,format=yuv420p,settb=1/24,setpts=N[z{i}];'
 vf+=''.join(f'[z{i}]' for i in range(len(allclips)))+f'concat=n={len(allclips)}:v=1:a=0,settb=1/24,setpts=N,subtitles=grove.ass,fade=out:{total-20}:19,format=yuv420p[v]'
 run([*cmd,'-filter_complex',vf,'-map','[v]','-an','-c:v','libx264','-r','24','-threads',8,'-preset','veryfast','-crf','14','-g','24','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','picture.mp4'],O)
 assert int(info(O/'picture.mp4')[0]['nb_frames'])==total
 save(O/'timing.json',dict(frames=total,shots=[[rel(p),l,n,fx,ti,dt] for p,l,n,fx,ti,dt in allclips],voice=wordline,assets=[sha(p)for p,*x in allclips]))
 sample([('v',O/'picture.mp4',[48,148,184,209,246,304,365,440,658,874,1030,1292,1421,1552,1850,1935,2000,2052])],'singles',247,cols=3)
 print(total,total/24)
if __name__=='__main__':film()
