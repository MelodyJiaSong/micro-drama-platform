from align import *
f=stage/'s1_summit_cut.mp4'
assert int(probe(f)['streams'][0]['nb_frames'])==round(read(stage/'edl.json')['duration']*24)
key='summit_'+sha(f)[:10]
t=transcript(key,f)
print(key,t['text'])
target=han(''.join(r[2] for r in read(stage/'edl.json')['subs']))
raw=han(t['text'])
matches=difflib.SequenceMatcher(None,target,raw,autojunk=False)
print([(tag,target[i:j],raw[l:m],i,l) for tag,i,j,l,m in matches.get_opcodes() if tag!='equal'])
save(stage/'speechcheck.json',dict(movie=sha(f),source=key,words=raw,expected=target,similarity=matches.ratio()))
