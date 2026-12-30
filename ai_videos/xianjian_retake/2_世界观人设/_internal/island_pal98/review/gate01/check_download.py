from pathlib import Path
import hashlib,json,datetime,urllib.request,urllib.parse
d=Path(__file__).resolve().parent
r=d.parents[4]
p=d.parents[1]
page=json.loads((d/'live_ready.json').read_text('utf8'))
inst=json.loads((d/'live_instance.json').read_text('utf8'))
items=[(q['t'],q['href'])for q in inst['links'] if '/api/environment-file?' in q['href']]
items.extend((q['alt'],q['src'])for q in page['images'] if '/hd114/' in urllib.parse.unquote(q['src']) and q['alt']!='本版广角')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
out=[]
for label,url in items:
 assert url.startswith('http://127.0.0.1:8766/api/')
 args=urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
 path=Path(args['path'][0]);expected=args['v'][0]
 assert path.resolve().is_relative_to(r) and 'bed689' not in str(path)
 cand=p/'v03/shuiyue.blend' if path.suffix=='.blend' else p/'photos/hd01/stonegate'/path.name if path.suffix=='.png' else None
 dig=hashlib.sha256();size=0
 with urllib.request.urlopen(url,timeout=150) as res:
  assert res.url==url
  status=res.status
  while chunk:=res.read(1024*1024):dig.update(chunk);size+=len(chunk)
 rec=dict(time=datetime.datetime.now().astimezone().isoformat(),label=label,url=url,path=path.as_posix(),http=status,size=size,sha=dig.hexdigest(),matchesDownload=dig.hexdigest()==expected==sha(path),candidate=sha(cand)if cand else None)
 print(label,status,size,rec['sha'],rec['matchesDownload'],rec['candidate']==rec['sha'],flush=True)
 out.append(rec)
 (d/'download_hash.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
