"""获取现成 CC0 照明和表面扫描，保留出处、署名页面、逐次下载记录。"""
from survey import *
sys.path.insert(0,str(Path.cwd()))
from tools.service_request import RequestLog
pool=root/'surfaces'
def fetch(label,kind,tex,res):
 f=pool/label/(tex+('_'+res)+('.jpg' if kind=='texture' else '.hdr'))
 if f.exists()and f.with_suffix('.json').exists():
  assert sha(f)==json.loads(f.with_suffix('.json').read_bytes())['sha256']
  return
 if f.exists():raise ValueError('已留存未核验下载 '+str(f))
 url='https://dl.polyhaven.org/file/ph-assets/'+(f'Textures/jpg/{res}/{label}/{label}_{tex}_{res}.jpg'if kind=='texture'else f'HDRIs/hdr/{res}/{label}_{res}.hdr')
 f.parent.mkdir(parents=True,exist_ok=True)
 length=RequestLog(f).download('Poly Haven',url,f,timeout=96)
 info=dict(site='https://polyhaven.com/a/'+label,license='https://polyhaven.com/license',name=label,usage='CC0',url=url,bytes=length,sha256=sha(f))
 if kind=='texture':
  with Image.open(f)as im:
   info['size']=im.size;assert im.format=='JPEG';im.verify()
 else:
  with f.open('rb')as stream:assert stream.read(10).startswith((b'#?RADIANCE',b'#?RGBE'))
 dump(f.with_suffix('.json'),info)
 print(label,tex,length,flush=True)
if __name__=='__main__':
 for name in sys.argv[1:]:
  sky='puresky'in name
  for t in (['sky']if sky else ['diff','rough','nor_gl','disp']):
   try:fetch(name,'sky'if sky else'texture',t,'2k')
   except Exception as exc:
    print(name,t,str(exc)[:250],flush=True)
    if t=='diff':break
