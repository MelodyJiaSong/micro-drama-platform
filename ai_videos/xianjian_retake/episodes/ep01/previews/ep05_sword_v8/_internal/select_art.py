from pathlib import Path
import json,hashlib,subprocess
w=Path(__file__).resolve().parent.relative_to(Path.cwd());out=w.parent;p=out.parent;e=p.parent
read=lambda f:json.loads(f.read_text(encoding='utf-8-sig'))
save=lambda f,d:f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
a=read(p/'ep05_arc_v7/audio_preview.json');items=a['items']
refs={x['name']:x['path'] for i in items for r in i['referencePacks'] for x in r['images']}
for num in [30,3]:
 f=next(e.parents[1].glob(f'2_*/background/yuhang/bg{num}_*/*.png'));refs[f.stem.split('_')[1]]=f.as_posix()
places=['十里坡山径']*8+['十里坡山神庙']*10+['余杭水岸']*2+['竹篱小巷']*2+['丁家堂屋']+['柜台与门']*2+['客栈回廊','密道开启']+['二楼中客房']*9
cast=['李逍遥','醉道士','白苗使者','王小虎','香兰','李大娘','蓝巾随从','青衣随从','赵灵儿 · LY45 全身三视图','LY45 · 正脸与侧脸','蜂巢']
actors='0 - 0 - 0 A 0 0 0 1 01 01 01 - 0 0 01 0 02 02 03 03 04 - 05 06 0 0 - 089 089 089 67 089 67 089'.split()
keys=[i['chapter']+'_'+i['shot'] for i in items]
file=e/'_internal/reference_use.json'
old=file.read_bytes();pol=json.loads(old)
for purpose,names in [('plate',['十里坡山径','十里坡山神庙','竹篱小巷','客栈回廊','二楼中客房']),('identity',['王小虎','白苗使者']),('prop',['蜂巢'])]:
 for name in names:
  h=sha(refs[name]);assert h not in pol['review'];assert pol['allowed'].setdefault(h,[purpose])==[purpose]
assert old==file.read_bytes()
save(file,pol)
