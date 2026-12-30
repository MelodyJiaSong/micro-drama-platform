from pathlib import Path
import os,time
w=Path(__file__).resolve().parent;out=w/'edition';out.mkdir(exist_ok=True)
for i in range(1,1572):
 filename=f'f{i:04}.jpg'
 insert=504<=i<=569 or 1430<=i<=1571
 src=w/('inserts' if insert else 'frames')/filename
 for j in range(100):
  if src.exists() and src.stat().st_size>1000:break
  time.sleep(.5)
 assert src.exists()
 if not (out/filename).exists():os.link(src,out/filename)
s=(w/'movie.py').read_text('utf-8-sig').replace('ep03_peach141','ep03_peach141b').replace('peach141.mp4','peach141b.mp4').replace('Peach141.blend','Orchard.blend').replace('frames/','edition/').replace('delivery.json','deliveryB.json').replace('初稿 141','初稿 141B')
exec(compile(s,'movie.py','exec'))
s=(w/'web.py').read_text('utf-8-sig').replace('ep03_peach141','ep03_peach141b').replace('web.json','webB.json')
exec(compile(s,'web.py','exec'))

