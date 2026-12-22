from common_s import *
dst=ep/'previews/x48_photo_review'
pages=[ep/'audio_preview.json',dst/'audio_preview.json']+[root/v['path']/'audio_preview.json'for v in read(work/'chapters.json').values()]
board=read(ep/'storyboard/storyboard.json')
index={(s['id'],h['id']):h['image']['path'] for s in board['scenes']for h in s['shots']}
for p in pages:
 d=read(p)
 for i in d['items']:
  sid=i['title'].split()[0];assert re.fullmatch(r'st\d+',sid)
  assert i['frames'][0]['original']==index[(i['chapter'],sid)]
  i['shot']=sid
  for f in i['frames']:f['referenceUse']='review-only'
 temp=p.with_suffix('.tmp')
 temp.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
 assert temp.stat().st_size<1000000;temp.replace(p)
print(len(pages),'aligned')
p=work/'verify_pages.py'
t=p.read_text('utf8').replace("test=[]","""test=[]
  # The insert quartet is deliberately outside numerical order.
 q=read(ep/'audio_preview.json')
 seen=[unquote(k) for k in p.locator('.dr-shot img').evaluate_all('a=>a.map(i=>i.src)')]
 assert len(seen)==len(q['items'])
 for src,frame in zip(seen,q['items']):
  assert frame['image'] in src, (src,frame['title'],frame['image'])
 print('399 aligned thumbnails',flush=True)""")
p.write_text(t,encoding='utf8')

