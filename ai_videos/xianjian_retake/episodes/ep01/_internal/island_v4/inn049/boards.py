from check import *
v0=json.loads((E/'previews/ep01_arc_v7/audio_preview.json').read_text('utf-8-sig'))
ls=[]
for it in v0['items']:
 label=it['chapter']+' '+it['shot']
 if label not in 's2 st21|s2 st22|s3 st3|s3 st5|s3 st6|s5 st4|s5 st5|s5 st6|s5 st7|s6 st1|s6 st3|s6 st5'.split('|'):continue
 f=it['frames'][0];im=cv2.imdecode(np.fromfile(f['image'],dtype=np.uint8),1)
 z=cv2.resize(im,(560,315),interpolation=cv2.INTER_AREA)
 cv2.putText(z,label+' '+tm(round(f['t']*24)),(7,26),0,.72,(255,255,255),2,cv2.LINE_AA)
 ls.append(z)
 print(label,it['t'],it['end'],it['detail'][:58])
cv2.imwrite(str(Z/'boards.jpg'),np.vstack([np.hstack(ls[i:i+3]) for i in (0,3,6,9)]),[1,95])
