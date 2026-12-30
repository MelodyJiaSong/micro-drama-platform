import hashlib,json,sys
from pathlib import Path
r=Path(__file__).resolve().parent; m=r.parents[1]; c=m.parents[1]; a=Path(sys.argv[1])
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads((r/p).read_text(encoding='utf-8-sig'))
src=read('open_proof.json')
body=(r/'conclusions.txt').read_text(encoding='utf-8-sig').strip()
assert sha(r/'blind.md') in body
lines=[body,'',f"- 工程包 `{src['package']}`",f"- 源文件集合 `{src['source']}`",f"- 本次 Unity 日志 `{src['log']}`",f"- 新副本逐项取证 open_proof.json `{sha(r/'open_proof.json')}`",f"- 膝距逐帧表 a624_knee.csv `{sha(r/'a624_knee.csv')}`",f"- J43_views.png `{sha(c/'_internal'/'J43_selected'/'J43_views.png')}`",'','| 原片 | 秒 | 实播掉帧 / 总帧 | play.mp4 |','|---|---:|---:|---|']
def check(p,rec):
 assert rec['ended'] and rec['rate']==1 and rec['time']==rec['duration'] and rec['sha256']==sha(p)
for name in ['beg','canal','forest','hall','ask','gift','parting']:
 rec=read(name+'.played.json')
 check(m/'replay'/'baseline'/name/'play.mp4',rec)
 lines.append(f"| {name} | {rec['duration']} | {rec['dropped']} / {rec['total']} | `{rec['sha256']}` |")
lines.extend(['','| 动作 | 实播掉帧，彩 / 白 | 文件 | 摘要 |','|---|---|---|---|'])
for k in 'a611 a615 a616 a619 a621 a622 a624'.split():
 data=read(k+'.json'); h=data['hashes']; folder='actions/'+k+'/ref/unity/v006/'
 counts=[]
 for v in ['color','white']:
  rec=read(k+'_'+v+'.played.json')
  check(c/folder/(v+'.mp4'),rec)
  assert rec['total']==data[v+'count'] and rec['sha256']==h[folder+v+'.mp4']
  counts.append(str(rec['dropped']))
 lines.append(f"| {k} v006 | {' / '.join(counts)} | color.mp4 | `{h[folder+'color.mp4']}` |")
 for z in ['white.mp4','Master.png','white.png']:
  lines.append(f"| {k} | | {z} | `{h[folder+z]}` |")
 lines.append(f"| {k} | | pose.csv | `{src[k]['pose.csv']}` |")
 lines.append(f"| {k} | | {k}.json | `{sha(r/(k+'.json'))}` |")
assert src['a622']['Side.png']==read('a622.json')['hashes']['actions/a622/ref/unity/v006/Side.png']
lines.extend(['',f"退回的 a622 Side.png `{src['a622']['Side.png']}`。"])
out=('\n'.join(lines)+'\n').encode('utf-8'); targets=[r/'report.md',a/'output.md']
assert all(not z.exists() for z in targets)
for p in targets:
 with p.open('xb') as f:f.write(out)
assert all(p.read_bytes()==out for p in targets)
print('report',sha(targets[0]),'audit',sha(targets[1]),'blind',sha(r/'blind.md'),len(out))
