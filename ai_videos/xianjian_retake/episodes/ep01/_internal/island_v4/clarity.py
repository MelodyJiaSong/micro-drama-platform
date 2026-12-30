from acting import *
def patch():
 before=rd(G/'checkact.json')
 assert sha(res)==before['sha']
 seed=G/'pre_syllable.mp4'
 if not seed.exists():shutil.copy2(res,seed)
 save(G/'pre.json',before)
 shots,num=calc(bands())
 out=G/'audible.mp4'
 run(['-i',seed,'-i','sound.wav','-map','0:v:0','-map','1:a:0','-map','0:s:0','-c:v','copy','-c:s','copy','-af',f'alimiter=limit=0.733:level=false:attack=5:release=88:latency=1,apad,atrim=end_sample={num*B},asetpts=N/SR/TB','-c:a','aac','-b:a','288k','-movflags','+faststart',out],G)
 assert crosscheck.digest(seed,[])==crosscheck.digest(out,[])
 assert sha(res)==before['sha']
 out.replace(res)
 crosscheck.Q=G;crosscheck.inspect('act',res,num)
 print('movie',sha(res),flush=True)
if __name__=='__main__':patch()
