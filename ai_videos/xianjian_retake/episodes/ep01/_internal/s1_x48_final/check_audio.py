from editing import *
f=stage/'s1_x48_cut.mp4'
def digest(f):return hashlib.sha256(ffcmd('-i',f,'-map','0:a:0','-c:a','copy','-f','adts','-')).hexdigest()
s=read(stage/'v2/speechcheck.json')
assert s['movie']==sha(stage/'v2'/f.name) and digest(f)==digest(stage/'v2'/f.name)
s.update(movie=sha(f),same_audio_as=s['movie'],audio_sha=digest(f))
save(stage/'speechcheck.json',s)
print('same audio',s['audio_sha'])
sheet(f,'wedge_final',4,53,3,256,4);sheet(f,'impact_final',4,31,4.5,200,5)

