from guardmedia import *
sys.path.insert(0,str(R))
from tools import scene_board
select={'ep1_s32_g1':[31,66,117,131,199,216,272,290,335],'ep1_s32_g2':[7,51,73,77,84,103,124,136,155,180,199,211,228,255,302],
'ep1_s33_g1':[11,42,70,78,113,146,166,198,240,280,308],'ep1_s33_g2':[16,43,60,105,124,133,161,185,205,233]}
preserve=L/'before/scene_strips';report={}
for sc in scene_board.scenes(E):
 sid=sc['id']
 if sid not in ('s32','s33'):continue
 top=E/'scenes'/sid
 prior=preserve/sid;prior.mkdir(parents=True,exist_ok=True)
 if (top/'board').is_dir() and not (prior/'board').exists():shutil.copytree(top/'board',prior/'board')
 for g in sc['groups']:
  gid=g['id'];key='ep1_'+sid+'_'+gid;frames=select[key];assert len(frames)==len(g['shots'])
  dest=top/'groups'/gid/'board.png';bak=prior/(gid+'.png')
  if dest.exists() and not bak.exists():shutil.copy2(dest,bak)
  info=rd(L/'ledger'/(key+'.json'));movie=R/info['path'];assert info['sha']==sha(movie)
  cap=cv2.VideoCapture(str(movie),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,3])
  col,row=scene_board.grid(len(frames));out=np.zeros((288*row,512*col,3),dtype='uint8')
  for j in range(frames[-1]+1):
   assert cap.grab()
   if j not in frames:continue
   ok,fr=cap.retrieve();assert ok
   i=frames.index(j);y,x=divmod(i,col)
   out[y*288:y*288+288,x*512:x*512+512]=cv2.resize(fr,(512,288),interpolation=cv2.INTER_AREA)
  cap.release()
  draft=ed/(key+'_new.png');assert cv2.imwrite(str(draft),out)
  draft.replace(dest)
  report[key]=dict(file=rel(dest),hash=sha(dest),source=rel(movie),srcHash=info['sha'],frames=frames,role='本轮回片逐格对照，仅供审看，不作上传参考。')
 scene_board.build(E,sc)
 assert not scene_board.stale(E,sc)
 print(sid,len(sc['shots']),flush=True)
wr(L/'review_frames.json',report)
