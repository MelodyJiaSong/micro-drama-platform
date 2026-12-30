from rimcasts import *
d=C/'pier';d.mkdir(exist_ok=True)
if __name__=='__main__':
 files=[f for k in [26,27,28,29,30,31]for f in (E/f'scenes/s{k}/groups').glob('g*/renders/*/*.mp4')]
 for x in files:
  cap=cv2.VideoCapture(str(x),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2]);n=int(cap.get(7));fps=cap.get(5)
  print(x.name,n,fps,flush=True)
  pairs={}
  for l in [3]+list(range(24,n-9,29))+[n-5]:
   cap.set(1,l);ok,v=cap.read()
   if ok:
    path=d/f'{x.stem}_{l}.jpg';cv2.imwrite(str(path),v,[cv2.IMWRITE_JPEG_QUALITY,88]);pairs[str(l)]=path
  cap.release();sheet(pairs,x.stem,5,197,128)
 parts={p.stem:p for p in sorted((I/'first_light').glob('ep1_s*.jpg'))}
 sheet(parts,'pierall',1,913,540)

