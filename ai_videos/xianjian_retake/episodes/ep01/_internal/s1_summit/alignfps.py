from editing import *
rows=read(stage/'edl.json')['edits']
txt=(stage/'join.txt').read_text(encoding='utf8').splitlines()
filenames=[s for s in txt if s.startswith('file ')]
assert len(filenames)==len(rows)
path0=stage/'join24.txt'
path0.write_text(''.join(k+'\nduration %.9f\n'%((r['end']-r['start'])/24)for k,r in zip(filenames,rows)),encoding='utf8')
ffcmd('-y','-f','concat','-safe',0,'-i',path0,'-c','copy','-video_track_timescale',24000,'-movie_timescale',24000,stage/'picture24.mp4')
t=probe(stage/'picture24.mp4')['streams'][0]
print(t)
assert t['avg_frame_rate']=='24/1' and int(t['nb_frames'])==rows[-1]['end']
src=stage/'s1_summit_cut.mp4'
ffcmd('-y','-i',stage/'picture24.mp4','-i',src,'-map','0:v','-map','1:a','-map','1:s','-c','copy','-movflags','+faststart','-movie_timescale',24000,stage/'aligned.mp4')
(stage/'aligned.mp4').replace(src)
(stage/'picture24.mp4').replace(stage/'picture.mp4')
print(sha(src),probe(src)['streams'])

