from check import *
v0=json.loads((E/'previews/ep01_arc_v7/audio_preview.json').read_text('utf-8-sig'))
ls=[]
for n,it in enumerate(v0['items']):
 if it['t']<179 or (224<it['t']<273):continue
 for fr in it['frames']:
  k=round(fr['t']*24)
  print(k,tm(k),it['chapter'],it['shot'],Path(fr['image']).name)
  im=cv2.imdecode(np.fromfile(fr['image'],dtype=np.uint8),1)
  ls.append((k,cv2.resize(im,(320,180))))
for i in range(0,len(ls),24):sheet('board'+str(i//24),ls[i:i+24])
