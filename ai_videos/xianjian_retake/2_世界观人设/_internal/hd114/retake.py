from pathlib import Path
import sys,json
w=Path(__file__).parent
path=w/'revisions.json'
data=json.loads(path.read_bytes())
for k,text in zip(sys.argv[1::2],sys.argv[2::2]):
 assert k not in data
 data[k]=text
p=w/'viewed.txt';p.write_text('\n'.join(k for k in p.read_text().splitlines() if not any(a.startswith(k+'/') for a in sys.argv[1::2])))
t=path.with_suffix('.tmp');t.write_text(json.dumps(data,ensure_ascii=False),'utf8');t.replace(path)

