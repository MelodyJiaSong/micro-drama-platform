from base import *
d=json.loads((o/'preview.json').read_text('utf8'))
v2=w/'review09.mp4';h=sha(v2);old=d['editVersion']
d.update(video=v2.as_posix(),sha256=h,editVersion=h[:12])
d['notes'][0]['items'][0]='承接上集水月宫相识。保留 v8 的分镜和配乐，补录婶婶叫醒逍遥、逍遥想起剑法两句，清理三更报时后的杂音。预览配音音色仍有差异。'
plan=d['seedance'];plan['cutSha256']=h
use=plan['visualUsage']
use.pop(v.as_posix(),None)
use[v2.as_posix()]=dict(kind='video',referenceUse='preview-only',purpose='cut',sha256=h)
save(o/'preview.json',d)
p=e/'README.md';p.write_bytes(p.read_bytes().replace(old.encode(),h[:12].encode()).replace('沿用 v8 混音，新增逐句字幕'.encode(),'沿用 v8 配乐，补录两句对白，新增逐句字幕'.encode()))
print(h[:12])
