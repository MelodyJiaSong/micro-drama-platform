"""实际收到的即梦音乐，仅剪辑、混音和适当的动态处理。没有在本地合成人声、拟音或乐器。"""
from edition import *
import math
S=E/'cue/_internal';seq=get(V/'edit.json')
starts={r['sid']:r['start'] for r in seq};length=(seq[-1]['frame']+seq[-1]['frames'])/24
starts['end']=length
library={'vow':next((S/'score/farewell').glob('*.wav')),'old':next((S/'score').glob('*.wav'))}
for k in ['ride','yard','ashes','fraud']:
 meta=get(S/'v3'/k/'actual.json')[0]
 p=R/meta['file'];assert meta['sha256']==sha(p)
 library[k]=p
def ff(*args):
 sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-nostdin',*map(str,args)],check=True)
# 从上一镜听见下一场。offset 负数为先入。intensity 为增益 dB。
stems=[
 ('old','a01','a10',0,0,1,2.1,-6.4,''),
 ('yard','a09','a15',2,0,.8,2.7,-10,''),
 ('ashes','a14','a20',78,.4,1.7,1.1,-7.8,''),
 ('ride','a20','a27',0,1.5,1.2,1.4,-10.1,''),
 ('fraud','a27','a34',0,0,.6,1.7,-7.2,'lowpass=f=1900'),
 ('ashes','a32','a40',11,.4,.12,2.8,-6,''),
 ('old','a39','b01',27,1.3,.8,1.3,-9,''),
 ('fraud','a41','b05',44,.25,2.1,2,-9,''),
 ('yard','b03','b09',93,.1,2.3,1.2,-11.1,''),
 ('ashes','b08','b16',0,2,.9,.25,-7.6,''),
 ('fraud','b17','b20',5,.3,.4,1,-5,'lowpass=f=2100'),
 ('ride','b20','b25',.45,0,.13,.35,-6,'asetrate=41200,aresample=48000,lowpass=f=1300'),
 ('vow','b25','b32',72,0,1.6,2.4,-9.6,''),
 ('ashes','b32','c09',33,.22,1.15,.4,-5.3,'lowpass=f=1350'),
 ('fraud','c09','c13',82,0,1.2,1.4,-7,''),
 ('yard','c14','c18',155,.1,.73,2.5,-10.4,''),
 ('old','c17','c21',91,1.7,2.3,1.4,-8.1,''),
 ('vow','c21','c27',6,.5,.9,2.3,-9,''),
 ('ashes','c27','c35',79,-1,1.4,3,-6.4,'lowpass=f=3100'),
 ('vow','c34','c40',47,.4,.47,1.2,-9.9,''),
 ('yard','c41','d04',48,0,2.2,.6,-10,''),
 ('fraud','d04','d11',0,-.3,1.7,.7,-6.2,'lowpass=f=1600'),
 ('ashes','d09','d18',187,1.15,.68,.8,-5.2,'lowpass=f=1450'),
 ('ride','d18','d23',0,0,.28,.66,-7,'asetrate=37900,aresample=48000,lowpass=f=900'),
 ('fraud','d22','d31',6,0,1.8,.2,-5.3,'asetrate=38700,aresample=48000,lowpass=f=1080'),
 ('ashes','d32','d37',120,0,.2,.6,-5.7,''),
 ('ashes','d38','e08',144,.2,1.1,2.3,-8,''),
 ('fraud','e08','e17',24,-1,1.08,.55,-5,'lowpass=f=1450'),
 ('ashes','e18','e23',64,.18,.6,1.8,-6.4,'lowpass=f=1450'),
 ('fraud','e23','e27',97,0,2.5,.7,-8.9,''),
 ('vow','e28','e32',33,.5,.84,1.5,-8.2,''),
 ('ashes','e31','e36',168,.2,1.2,2.4,-7.6,''),
 ('old','e36','f04',41,-.22,2.3,1.9,-9,''),
 ('vow','f03','f08',167,1,1.5,1.8,-10.1,''),
 ('yard','f08','f11',74,.7,1,2.5,-10.7,''),
 ('vow','f10','f16',99,.5,1.7,1.4,-7,''),
 ('fraud','f16','end',64,.5,2,2.2,-9.1,'lowpass=f=1500')]
def assemble():
 cmd=[];filt=[];meta=[]
 for i,(key,first,after,offset,early,fadein,fadeout,db,eq) in enumerate(stems):
  start=max(0,starts[first]-early)
  seconds=starts[after]-start
  path=library[key];cmd+=['-ss',offset,'-t',seconds+.2,'-i',path]
  eq+=',' if eq else ''
  filt.append(f'[{i}:a]{eq}aresample=48000,atrim=0:{seconds:.6f},asetpts=PTS-STARTPTS,afade=t=in:d={fadein}:curve=qsin,afade=t=out:st={seconds-fadeout:.6f}:d={fadeout}:curve=qsin,volume={db}dB,adelay={round(start*48000)}S:all=1[a{i}]')
  meta.append(dict(asset=rel(path),sha256=sha(path),offset=offset,start=start,length=seconds,gain_db=db,filter=eq,fade_in=fadein,fade_out=fadeout))
 filt.append(''.join('[a%d]'%i for i in range(len(stems)))+f'amix=inputs={len(stems)}:duration=longest:normalize=0,highpass=f=31,alimiter=limit=0.88:attack=5:release=110:latency=1:level=0,apad,atrim=end_sample={round(length*48000)}[out]')
 write(V/'score.ffgraph',';\n'.join(filt))
 dump(V/'score-sources.json',meta)
 ff(*cmd,'-filter_complex_threads',4,'-/filter_complex',V/'score.ffgraph','-map','[out]','-ac',2,'-ar',48000,'-c:a','pcm_s24le',V/'bed.wav')
def loud(p,tag):
 a=sp.run(['ffmpeg','-hide_banner','-i',str(p),'-af','loudnorm=I=-21:TP=-2:LRA=11:print_format=json','-f','null','-'],stderr=sp.PIPE,check=True)
 meta=json.loads(a.stderr[a.stderr.rindex(b'{'):a.stderr.rindex(b'}')+1]);dump(V/(tag+'.json'),meta);print(tag,meta['input_i'],meta['input_tp'],meta['input_lra']);return meta
if __name__=='__main__':
 if not (V/'bed.wav').exists() or 'mix'in sys.argv:assemble()
 a=loud(V/'bed.wav','music-meter')
 amp=min(-2.2-float(a['input_tp']),-21.5-float(a['input_i']))
 ff('-i',V/'bed.wav','-af',f'volume={amp:.3f}dB','-ar',48000,'-c:a','aac','-b:a','256k',V/'mix.m4a')
 loud(V/'mix.m4a','mix-meter')
