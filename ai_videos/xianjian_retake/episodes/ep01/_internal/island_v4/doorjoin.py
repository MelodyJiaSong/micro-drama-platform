from doorcut import *
movie=Z/'ep01.mp4'
N=8319
def join():
 args=[];filts=[];last=0
 def add(f,x,n,isprev):
  i=len(filts);j=x%24 if isprev else 0
  args.extend(['-threads',2]+(['-ss',x//24] if x>=24 else [])+['-i',f])
  filts.append(f'[{i}:v:0]trim=start_frame={j}:end_frame={j+n},settb=1/24,setpts=N,setsar=1,format=yuv420p[z{i}]')
 for ch in rd(Z/'patch.json'):
  a,b=ch['start'],ch['end'];fn=Z/f'{a}.mkv'
  assert last<=a and sha(fn)==ch['cut']
  if last<a:add(prior,last,a-last,True)
  add(fn,0,b-a,False);last=b
 add(prior,last,N-last,True)
 count=len(filts)
 filts.append(''.join(f'[z{i}]'for i in range(count))+f'concat=n={count}:v=1:a=0,settb=1/24,setpts=N[v]')
 assert sha(Z/'sound.wav')==rd(Z/'opening.json')['new']
 print('pieces',count,flush=True)
 run([*args,'-i','sound.wav','-filter_complex_threads',3,'-filter_complex',';'.join(filts),'-map','[v]','-map',f'{count}:a:0','-map','0:s:0','-af','alimiter=limit=0.733:level=false:attack=5:release=88:latency=1,apad,atrim=end_sample=16638000,asetpts=N/SR/TB','-c:v','libx264','-threads:v',10,'-r',24,'-crf',14,'-preset','veryfast','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-g',48,'-c:s','copy','-c:a','aac','-b:a','288k','-movflags','+faststart',movie],Z)
 print(info(movie),flush=True)
def check():
 crosscheck.Q=Z;crosscheck.inspect('door',movie,N)
 def subdigest(p):return subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(p),'-map','0:s:0','-c:s','copy','-f','hash','-'])
 assert subdigest(prior)==subdigest(movie)
 x=wav(str(Z/'sound.wav'));y=wav(str(H/'finished.wav'));assert np.array_equal(x[span(31.67):],y[span(31.67):])
 assert np.max(abs(portion(x,19.81,31.25)-portion(wav(str(Y/'sync.wav')),19.81,31.25)*db(-1)))<1e-6
 print('subtitles unchanged, mix unchanged after 31.67 s',flush=True)
if __name__=='__main__':
 if len(sys.argv)==1:join()
 check()
