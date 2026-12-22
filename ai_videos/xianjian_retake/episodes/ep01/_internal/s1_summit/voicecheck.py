from speech import short
from align import *
f=stage/'s1_summit_cut.mp4'
m=sha(f)
assert int(probe(f)['streams'][0]['nb_frames'])==round(read(stage/'edl.json')['duration']*24)
key='summit_'+m[:12]
short(key)
src=work/'transcripts'/(key+'.json')
tx=read(src);t=tx['actual_transcription']
ref=read(work/'transcripts'/(key+'_compact.start.json'))
assert ref['video']==m and ref['audio']==tx['source_sha256']
target=han(''.join(r[2] for r in read(stage/'edl.json')['subs']))
raw=han(t['text'])
diff=difflib.SequenceMatcher(None,target,raw,autojunk=False)
ops=[(tag,target[i:j],raw[l:k],i,l)for tag,i,j,l,k in diff.get_opcodes() if tag!='equal']
print('comparing',round(diff.ratio(),3),ops)
save(stage/'speechcheck.json',dict(movie=m,source=key,words=raw,expected=target,similarity=diff.ratio(),differences=ops))

