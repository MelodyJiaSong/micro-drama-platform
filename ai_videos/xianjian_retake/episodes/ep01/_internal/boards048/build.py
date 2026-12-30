from pathlib import Path
import json,os,urllib.parse,av
root=Path(__file__).resolve().parents[2]/'previews'
def local(s):
 p=Path(s).resolve()
 assert p.is_file() and p.is_relative_to(root.parents[2])
 return urllib.parse.quote(Path(os.path.relpath(p,root)).as_posix(),safe='/')
data=[]
for n in range(1,11):
 src=root/f"ep{n:02d}_arc_v{8 if n in (3,4) else 7}"/'audio_preview.json'
 j=json.loads(src.read_text('utf-8-sig'))
 with av.open(j['audio']) as stream:
  assert abs(stream.duration/1e6-j['duration'])<.2
  assert sum(f.samples for f in stream.decode(audio=0))>0
 d={key:j[key] for key in ('title','duration','cues')}
 d['title']=d['title'].split(' · ')[1]
 d['audio']=local(j['audio'])
 d['scenes']={x['id']:x['title'] for x in j['chapters']}
 d['items']=[]
 for it in j['items']:
  row={k:it[k] for k in ('t','end','chapter','shot','title')}
  assert row['chapter'] in d['scenes']
  row['frames']=[[it['t'],local(it['image'])]]+[[f['t'],local(f['image'])] for f in it['frames']]
  d['items'].append(row)
 data.append(d)
 print(n,d['title'],len(d['items']),len(d['cues']))
html=Path(__file__).with_name('player.html').read_text('utf-8-sig')
output=root/'十集有声故事板.html'
content=html.replace('/*DATA*/',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
output.write_text(content,'utf-8')
print(output,output.stat().st_size)
