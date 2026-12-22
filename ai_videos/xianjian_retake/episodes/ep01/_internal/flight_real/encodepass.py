from prep import *
w=z.parent/'motion_abyss'
t=z/'natural';t.mkdir(exist_ok=True)
assert len(list((z/'proxy_frames').glob('s*.jpg')))==827
meta={}
for k,n,i in [('A',468,0),('B',359,468)]:
 f=t/(k+'.mp4')
 run(['ffmpeg','-nostdin','-loglevel','error','-y','-framerate','24','-start_number',str(i),'-i',z/'proxy_frames/s%04d.jpg','-frames:v',str(n),'-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','15','-g','24','-force_key_frames','10.16666667','-threads','6','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-an','-movflags','+faststart',f])
 assert int(probe(f)['streams'][0]['nb_frames'])==n
 meta[k]=dict(sha256=sha(f),frames=n,source=sha(white/f.name))
run(['ffmpeg','-nostdin','-loglevel','error','-y','-i',t/'A.mp4','-map','0:v','-c','copy','-f','segment','-segment_times','10.16','-reset_timestamps','1',t/'chase%d.mp4'])
parts=[t/'chase0.mp4',t/'chase1.mp4',t/'B.mp4']
def hashes(f):
 b=subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-an','-f','framemd5','-'])
 return [x.split()[-1] for x in b.splitlines()if x[:1]!=b'#']
assert hashes(parts[0])+hashes(parts[1])==hashes(t/'A.mp4')
assert all(2<=float(probe(p)['streams'][0]['duration'])<=15 for p in parts)
save(t/'videos.json',dict(fps=24,approved=meta,technical='同一组 Blender 关键帧、摄影机和节奏。移除易被误认作衣服的硬条、树冠块和墙上放射线，只提交运动和位置。',blender={f:sha(w/f)for f in ['geometry.npz','mats.npy','camera.json','chase.blend','keys.json']},hidden=sha(z/'hidden.json'),hashes=[sha(f)for f in parts],frames=[len(hashes(f)) for f in parts]))
print('pass verified',read(t/'videos.json')['frames'])
