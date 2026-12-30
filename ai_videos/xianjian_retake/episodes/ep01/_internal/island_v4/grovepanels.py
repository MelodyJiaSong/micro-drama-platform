from groveprep import *
from PIL import Image
def boardpages():
 groups=read(loc/'affected.json')['groups']
 for k,images in groups.items():
  dst=pack6(k).parent/'board.png';archive=prior/'boards'/k;archive.mkdir(exist_ok=True,parents=True)
  if dst.exists()and not(archive/'board.png').exists():shutil.copy2(dst,archive/'board.png')
  nx,ny=scene_board.grid(len(images))
  montage=Image.new('RGB',(nx*512,ny*288))
  for j,frame in enumerate(images):
   with Image.open(root/frame)as im:montage.paste(im.convert('RGB').resize((512,288),Image.Resampling.LANCZOS),(j%nx*512,j//nx*288))
  montage.save(dst)
 for sid in codes:
  old=ep/'scenes'/sid/scene_board.BOARD_DIR;backup=prior/'boards'/sid
  if old.exists()and not backup.exists():shutil.copytree(old,backup)
  fs=sc(read(fi),sid);scene_board.build(ep,fs,True)
  assert not scene_board.stale(ep,fs);print(sid,len(fs['shots']))
if __name__=='__main__':boardpages()
