from proof import *
M=I/'assembly';M.mkdir(exist_ok=True)
for k in ['34_g1','35_g1','36_g1','37_g1']:
 src=raw(k)
 ff=['ffmpeg','-v','error','-y','-threads','3','-i',src,'-an','-vf','fps=24,scale=240:135:flags=area','-pix_fmt','bgr24','-f','rawvideo','-']
 frames=np.frombuffer(subprocess.check_output(ff),np.uint8).reshape(-1,135,240,3)
 entries=[]
 for j in range(5,len(frames),23):
  f=M/f'k{k}_{j}.jpg';cv2.imencode('.jpg',frames[j])[1].tofile(str(f));entries.append(('%.2f'%(j/24),f))
 print(k,len(frames),len(frames)/24)
 grid('all'+k,entries,5,187,105)
