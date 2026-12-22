from mix import *
f=board(2)/'_internal/review.m4a'
meta=read(w/'mix2.json')
assert sha(f)==meta['output']
master=read(p/'ep02_arc_v3/audio_preview.json')
old=transcribe(root/master['audio'],f"v3_2_{meta['input'][:10]}")
patch=folder/'ying_19_20.wav'
ff('-ss',407,'-i',f,'-t',105,'-ar',16000,'-ac',1,patch)
new=transcribe(patch,'ying_19_20')
assert new is not None
rows=[]
for k,g,i,j,r,line in cueinfo(2):
 if not i:continue
 start=407 if g in [19,20] and r['t']>=407 and r['end']<=512 else 0
 data=new if start else old
 heard=''.join(q['text']for q in data['words']if r['t']-.2<=(q['start']+q['end'])/2+start<r['end']+.23)
 rows.append([k,i,line,heard,round(SequenceMatcher(None,hz(line),hz(heard),autojunk=False).ratio(),3)])
assert all(any(r[0]==k for r in rows)for k in meta['takes'])
save(w/'compare2.json',dict(sha=sha(f),range=[407,512],original=meta['input'],lines=rows))
print([r for r in rows if r[-1]<.7 or r[0]in meta['takes']])
