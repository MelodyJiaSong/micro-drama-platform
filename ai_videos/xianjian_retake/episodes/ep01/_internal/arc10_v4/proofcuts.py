from mix import *
n=int(sys.argv[1]);dest=board(n)/'_internal/review.m4a'
info=read(w/f'mix{n}.json')
assert info['output']==sha(dest)
target=folder/f'ends{n}.wav'
z=pcm(dest)
parts=[];raw=bytearray()
for k,g,i,j,r,line in cueinfo(n):
 if not i:continue
 if n==9 and 'sample.wav'not in info['takes'][k]['path']:continue
 raw.extend(bytes(16000))
 clip=z[round(r['t']*S):round(r['end']*S)]
 start=len(raw)/32000
 raw.extend((clip[::3]*32765).astype('<i2').tobytes())
 parts.append([k,i,line,start,len(raw)/32000])
with wave.open(str(target),'wb')as fh:fh.setnchannels(1);fh.setsampwidth(2);fh.setframerate(16000);fh.writeframes(raw)
save(folder/f'ends{n}.spans.json',parts)
tr=transcribe(target,f'ends{n}_'+sha(target)[:10])
assert tr
rows=[]
for k,i,line,t,end in parts:
 heard=''.join(q['text']for q in tr['words']if t-.15<=(q['start']+q['end'])/2<end+.2)
 rows.append([k,i,line,heard,round(SequenceMatcher(None,hz(line),hz(heard),autojunk=False).ratio(),3)])
audit=dict(sha=sha(dest),lines=rows)
if n==9:
 orig=read(w/f'compare{n}.json');assert orig['sha'].startswith('890a752a29')
 audit['earlier']=orig['sha'];audit['rechecked']=[x[0]for x in rows]
 audit['lines']=[next((r for r in rows if r[0]==t[0]),t)for t in orig['lines']]
save(w/f'compare{n}.json',audit)
print([r for r in rows if n==9 or r[-1]<.78])
