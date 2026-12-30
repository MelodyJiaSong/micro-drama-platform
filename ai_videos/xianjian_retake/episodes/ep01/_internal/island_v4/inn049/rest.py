from check import *
im=np.vstack([cv2.resize(cv2.imread(str(Z/f'overview{n}.jpg')),(560,535)) for n in [0,1,2,5,6]])
cv2.imwrite(str(Z/'rest.jpg'),np.hstack([im[:1605],np.vstack([im[1605:],np.zeros((535,560,3),np.uint8)])]))
v0=json.loads((E/'previews/ep01_arc_v7/audio_preview.json').read_text('utf-8-sig'))
for x in v0['items']:
 if x['chapter'] in ('s2','s3','s5','s6') and x['shot'] in ['st21','st22','st5','st6','st4','st1','st3','st2']:
  if x['chapter']=='s3' and x['shot']=='st5' or x['chapter']=='s5' and x['shot']=='st4':
   im=cv2.imdecode(np.fromfile(x['image'],dtype=np.uint8),1)
   cv2.imwrite(str(Z/(x['chapter']+'raw.jpg')),im[:,-im.shape[1]//3:],[1,96])
  print(x['chapter'],x['shot'],x['image'].split('previews/')[-1][:80]) if x['shot'] in ('st21','st22','st6') else None
