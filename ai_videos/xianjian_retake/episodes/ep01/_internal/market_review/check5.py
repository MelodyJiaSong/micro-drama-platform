from plan5 import *
import zipfile
book=read(dest/'s7-s16.json')
review=read(b/'review.json')
r=review['report']
assert review['binding']==sha(dest/'s7-s16.json')and r['conclusion'].startswith('通过') and sha(root/r['evidence'])==r['source']
asr=read(b/'asr.json')
assert asr['audio']==sha(root/book['audio']) and asr['ratio']>.96
assert [z['id']for z in book['chapters']]==list(pages)[1:]and len(book['items'])==77 and len(book['cues'])==64
assert not any(x in str(book)for x in ('c6_','J39','醉道士','酒剑仙'))
refs=set();shown=set();results={}
for sid in pages:
 j=dest/(sid+'.json');sheet=read(j);total=sheet['duration']
 if sid!='s7-s16':
  n=int(sid[1:]);piece=section(book,n,n)
  for k in ['cues','items','duration','chapters']:assert piece[k]==sheet[k],(sid,k)
  receipt=read(b/'offline'/sid/'checked_final.json');v=receipt['sha']
 else:
  receipt=read(b/'offline'/out(sid).name/'results.json');v=receipt['zip']
 assert receipt['frames']==frames(total)
 f=out(sid)/'market_review.zip'
 assert sha(f)==v and (root/sheet['audio']).is_file()
 with zipfile.ZipFile(f)as z:assert len(z.namelist())==3 and not z.testzip()
 last=0;idx={}
 for i in sheet['items']:
  assert abs(last-i['t'])<.001 and i['end']>i['t'],(sid,i['shot'],last,i['t'])
  last=i['end'];idx[i['chapter'],i['shot']]=i
  assert i['image']==i['frames'][0]['image']and abs(i['frames'][0]['t']-i['t'])<.001
  prev=-1
  for x in i['frames']:
   assert x['referenceUse']=='review-only' and prev<x['t']<last
   prev=x['t'];shown.update((x['original'],x['image']))
  for p in i['referencePacks']:
   assert '未提交'in p['label'] and len(p['images'])
   refs.update(x['path']for x in p['images'])
 assert abs(last-total)<.001
 last=0
 for x in sheet['cues']:
  i=idx[x['chapter'],x['shot']]
  assert i['t']-.001<=x['t']<x['end']<=i['end']+.001 and x['t']>=last-.001,(sid,x,last)
  last=x['end']
 results[sid]=dict(sheet=sha(j),audio=sha(root/sheet['audio']),zip=v,seconds=total,shots=len(sheet['items']),frames=sum(len(i['frames'])for i in sheet['items']),subs=len(sheet['cues']))
for x in shown|refs:
 with Image.open(root/x)as t:t.verify()
hs={finger(root/x)for x in shown}|set(read(reg)['review'])
assert not [x for x in refs if finger(root/x)in hs],[x for x in refs if finger(root/x)in hs]
print('OK',len(shown),len(refs),len(results),asr['ratio'],results['s7-s16']['frames'])
save(b/'check5.json',dict(time=stamp(),review=r['source'],asr=asr['ratio'],uniqueRefs=len(refs),uniqueReview=len(shown),entries=results))

