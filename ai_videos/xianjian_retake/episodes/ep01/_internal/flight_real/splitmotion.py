from prep import *
def digest(f):
 out=subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-map','0:v','-f','framemd5','-'])
 return [r.split()[-1]for r in out.splitlines()if not r.startswith(b'#')]
j=white/'A.mp4';k=white/'B.mp4'
run(['ffmpeg','-hide_banner','-v','error','-nostdin','-y','-i',j,'-map','0:v','-c','copy','-f','segment','-segment_times','10','-reset_timestamps','1',z/'chase%d.mp4'])
parts=[z/'chase0.mp4',z/'chase1.mp4',k]
for f,n in zip(parts,[244,224,359]):
 streams=probe(f)['streams'];v=streams[0]
 assert len(streams)==1 and int(v['nb_frames'])==n and v['avg_frame_rate']=='24/1' and 2<=float(v['duration'])<=15
assert digest(parts[0])+digest(parts[1])==digest(j)
save(z/'videos.json',dict(fps=24,reelA=sha(j),reelB=sha(k),hashes=[sha(x)for x in parts],same_decoded_A_frames=468))
print('verified',[(p.name,probe(p)['streams'][0]['duration'])for p in parts])

