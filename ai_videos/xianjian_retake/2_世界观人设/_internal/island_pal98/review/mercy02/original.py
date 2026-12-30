from pathlib import Path
import hashlib,json,sys,os
mine=Path(os.environ['REVIEW_DIR'])
root=mine.parent.parent
proj=root.parents[2]
rel=lambda p:Path(p).resolve().relative_to(Path.cwd()).as_posix()
read=lambda p:json.loads(Path(p).read_bytes())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
write=lambda name,obj:(mine/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x))+'\n',encoding='utf-8',newline='\n')
kitpath=root/'kits/v2'/f"{os.environ['KIT_NAME']}.json"
from PIL import Image
import ctypes as c,struct,base64,io
ch=proj/'0_research/game_capture/_internal/_internal/s020_s119/ch22'
p=ch/'frames.dat'
events=ch/'events.tsv'
dll=Path('Pal98/_capture/unpack.dll').resolve()
u=c.CDLL(str(dll))
buf=c.create_string_buffer(320*200*4)
out={'src':rel(p),'frame_data_size':p.stat().st_size,'decoder':rel(dll),'decoder_sha256':sha(dll),'events':rel(events),'events_sha256':sha(events),'record':[line for line in events.read_text(encoding='utf-8').splitlines() if 5517<=int(line.split()[-1])<=5543],'frames':[]}
with p.open('rb') as f:
 for i in range(5543):
  meta=struct.unpack('<10I',f.read(40))
  assert meta[-2]==i
  if i<5519//256*256:
   f.seek(meta[-1]*4,1);continue
  b=f.read(meta[-1]*4)
  assert u.unpack(c.byref(buf),b,meta[-1])>=0
  if i in [5518,5519,5528,5542]:
   im=Image.frombytes('RGB',(320,200),buf.raw,'raw','BGRX')
   data=io.BytesIO()
   im.save(data,format='PNG')
   out['frames'].append({'index':i,'head':meta,'rgb_sha256':hashlib.sha256(im.tobytes()).hexdigest()})
   if '--view' in sys.argv:print('FRAME',i,base64.b64encode(data.getvalue()).decode())
write('source_frames.json',out)
print(out['record'])

