from hands import *
canonical=d/'2_世界观人设/props/p12_破天锤/p12_破天锤.png'
reg=read(e/'_internal/reference_use.json')
assert sha(canonical)==reg['assets'][canonical.as_posix()]['sha256'] and sha(canonical)in reg['allowed']
img=cv.imdecode(np.frombuffer(canonical.read_bytes(),dtype='uint8'),cv.IMREAD_COLOR)
im=cv.resize(img,(768,432),interpolation=cv.INTER_AREA).astype('f')
# Use the approved prop itself. The string is wound inside the grip, as in the front views.
poly=np.array([[66,247],[72,224],[96,157],[144,119],[169,149],[182,177],[211,182],[213,190],[291,177],[372,168],[409,167],[458,170],[515,177],[525,174],[553,180],[612,189],[649,191],[657,196],[680,198],[685,210],[683,226],[677,236],[669,240],[645,240],[587,231],[525,222],[511,216],[438,208],[404,205],[358,206],[292,214],[215,231],[212,237],[177,244],[168,257],[162,273],[150,287],[129,296],[104,295],[88,288],[75,275]],np.int32)
mat=cv.fillPoly(np.zeros(im.shape[:2],'f'),[poly],1)
# Downsample the prop with premultiplication to avoid edge halos.
im=(im*np.array([1.03,.92,.78],'f')+np.array([2,1,0],'f'))
cut=cv.resize(np.dstack([im*mat[:,:,None],mat]),(192,108),interpolation=cv.INTER_AREA)
grip=(589/4,210/4)
fx=np.array([471,472,479,490,492,495,496,501,507,513,522,530,540,552,562,574,583,594,604,614,616,619,622])
fy=np.array([355,355,352,351,351,352,352,356,358,360,363,368,370,372,376,380,384,386,385,384,383,380,379])
angle=np.interp(np.arange(133,156),[133,135,138,142,145,148,151,154,155],[22,27,38,51,58,55,43,31,29])
size=np.interp(np.arange(133,156),[133,137,143,149,155],[.115,.103,.097,.106,.114])
def apply_frame(k,no_hand=False):
 x,y=fx[k],fy[k];j=k+133
 org=fr[j].copy()
 # All displacements measured from the original hand in each decoded frame.
 pad=87
 a=np.radians(angle[k]);co,si=np.cos(a),np.sin(a)
 M=np.array([[-co*size[k]*4,-si*.524],[ -si*size[k]*4,co*.524]])
 affine=np.column_stack([M,pad-M@grip])
 h=cv.warpAffine(cut,affine,(pad*2,pad*2),flags=cv.INTER_LINEAR)
 blur=1.1+np.sin(k/22*np.pi)*.72
 h=cv.GaussianBlur(h,(11,11),sigmaX=blur,sigmaY=1.04)
 C=h[:,:,:3];A=h[:,:,3];yy,xx=np.mgrid[-pad:pad,-pad:pad]
 # Preserve the moving fingers in front of the wooden grip.
 fingers=np.clip(1.65-np.sqrt((xx/5.7)**2+(yy/4.9)**2),0,1)
 if not no_hand:
  C=C*(1-fingers[:,:,None]);A=A*(1-fingers)
 roi=org[y-pad:y+pad,x-pad:x+pad]
 shadow=.09*cv.GaussianBlur(np.roll(A,(4,-1),axis=(0,1)).astype('f'),(21,21),4.0)
 result=roi*(1-A[:,:,None])*(1-shadow[:,:,None])+C
 roi[:]=np.rint(result).clip(0,255).astype('u1')
 return org
def test(cut):
 frames=[]
 for j in [133,135,137,139,141,143,145,147,149,151,153,155]:
  c=fx[j-133];piece=cut[j][212:524,c-165:c+224]
  im=cv.resize(piece,(237,190),interpolation=cv.INTER_AREA)
  cv.putText(im,str(j),(1,182),0,.52,(239,237,251),1)
  frames.append(im)
 cv.imwrite(str(u/'hammercheck.jpg'),np.vstack([np.hstack(frames[k:k+4])for k in (0,4,8)]))
if __name__=='__main__':
 images={j:apply_frame(j-133) for j in range(133,156)}
 test(images)
 if '--render' in sys.argv:
  out=folder/'hold.mkv'
  sp.run(['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','bgr24','-video_size','1280x720','-framerate','24','-i','-','-c:v','ffv1','-threads','3',str(out)],check=True,input=b''.join(images[j].tobytes()for j in sorted(images)))
  write(folder/'hold.json',dict(foreground=canonical.as_posix(),foregroundDigest=sha(canonical),background=m.as_posix(),backgroundDigest=sha(m),range=[133,156],sha=sha(out),grips=np.column_stack([fx,fy,angle,size]).tolist(),referenceUse='preview-only',purpose='本地接戏，原条右手补入本剧实物锤。'))
