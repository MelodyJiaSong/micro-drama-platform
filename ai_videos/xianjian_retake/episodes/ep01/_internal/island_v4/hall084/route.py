"""S2 ST16–17: conform the existing entrance to the door the attendants used."""
from .segments import Path,sys,cv2,np,frames,saveim,sha,save,ff,src,d,W,I,A
from .matte import silhouette,foreground,smooth,track
import subprocess as sp
frame0,frame1=4197,4283
media=W/'edit'
media.mkdir(exist_ok=True)
cv2.setNumThreads(4)
x0,y0,cw=189,0,960
ch=cw*9//16
samples=dict(frames(src,frame0,frame1))
entry=dict(frames(src,3389,3420))
assert sha(src)==d['sha256']
# Position of the occluding stile in the source and target angles.
def gate(n):
    # The same panel travels in the same jamb. It opens out of sight behind the actor.
    pos=round(np.interp(n,[4197,4217,4227,4242,4251,4263,4268,4282],[3417,3417,3390,3390,3397,3409,3417,3417]))
    im=entry[pos]
    m=cv2.getPerspectiveTransform(np.float32([[822,83],[923,71],[919,546],[823,450]]),
                                 np.float32([[774,103],[863,73],[860,666],[773,581]]))
    panel=cv2.warpPerspective(im,m,(1280,720),flags=cv2.INTER_CUBIC)
    return panel
# The hand and the rail are closer to the camera than the guest.
# Scale relative to the vanishing line as the guest walks away.
move=track({
4207:[1060,1.0],4208:[1058,.999],4210:[1043,.988],4212:[1017,.971],4214:[986,.947],
4216:[957,.906],4218:[930,.863],4220:[905,.823],4222:[886,.79],4224:[870,.755],
4226:[862,.730],4228:[858,.706],4231:[857,.68],4235:[857,.655],4239:[857,.634],4244:[857,.607]})
Y,X=np.mgrid[:720,:1280].astype('f')
near=samples[4269]
rightMask=smooth((X-714)/34)
doorMask=np.zeros(X.shape,'f')
cv2.fillPoly(doorMask,[np.int32([[772,104],[862,73],[860,673],[772,588]])],1)
doorMask=cv2.GaussianBlur(doorMask,(0,0),1.25)
def blend(bg,fg,mask):
    return (bg+(fg-bg)*mask[:,:,None])
def background(n,im):
    clean=near.astype('f')
    if 4215<=n<=4234:
        # The original swinging sleeve briefly crosses the post.
        start=np.interp(n,[4215,4219,4225,4233],[730,671,676,730])
        mask=smooth((X-start-6)/18)
        mask=np.maximum(mask,rightMask)
    else:mask=rightMask
    bg=blend(im.astype('f'),clean,mask)
    if 4206<=n:
        mix=smooth((n-4206)/5)
        bg=blend(bg,gate(n).astype('f'),doorMask*mix)
    return bg
def composite(n):
    im=samples[n]
    bg=background(n,im)
    if n<=4244:
        alpha=silhouette(n,im)
        tx,k=move(max(n,4207))
        H=np.float32([[k,0,tx-k*1060],[0,k,235*(1-k)]])
        if n<4208:
            alpha=np.maximum(alpha,1-smooth((X-869)/28))
        # Premultiply to avoid bright fringes where dark fabric meets the lattice.
        color=im.astype('f')
        if n>=4209:
            # Suppress warm spill from the bright foreground paper on the moving silhouette.
            low=cv2.erode(color,np.ones((9,9),np.uint8))
            fringe=cv2.dilate(1-alpha,np.ones((15,15),np.uint8))
            edge=fringe*smooth((n-4209)/5)*.92
            color=blend(color,np.minimum(color,low+9),edge)
        layer=np.dstack([color*alpha[:,:,None],alpha])
        if n>4207:
            layer=cv2.warpAffine(layer,H,(1280,720),flags=cv2.INTER_LINEAR)
        depth=smooth((n-4224)/4)
        occ=1-depth*smooth((X-(852-.001*(Y-260)))/2.85)
        if n<4244:
            bg=bg*(1-(layer[:,:,3]*occ)[:,:,None])+layer[:,:,:3]*occ[:,:,None]
        if 4207<=n<=4244:
            mask=foreground(n,im)
            bg=blend(bg,im.astype('f'),mask)
    result=np.clip(bg[y0:y0+ch,x0:x0+cw]+.5,0,255).astype('uint8')
    return cv2.resize(result,(1280,720),interpolation=cv2.INTER_LANCZOS4)
def preview():
    checks=[4197,4202,4206,4208,4210,4212,4214,4216,4218,4220,4222,4224,4226,4228,4230,4232,4234,4236,4238,4240,4242,4244,4250,4269]
    photos=[]
    for n in checks:
        im=composite(n)
        if n in (4197,4210,4216,4219,4222,4226,4230,4234,4238,4244,4269):
            saveim(W/f'test{n}.jpg',im,96)
        photo=cv2.resize(im[26:710,470:1132],(278,288),interpolation=cv2.INTER_AREA)
        cv2.putText(photo,str(n),(4,23),0,.64,(20,220,248),1,cv2.LINE_AA)
        photos.append(photo)
    for i in [0,12]:
        saveim(W/f'route{i}.jpg',np.vstack([np.hstack(photos[j:j+4])for j in range(i,i+12,4)]),97)
if __name__=='__main__':preview()
