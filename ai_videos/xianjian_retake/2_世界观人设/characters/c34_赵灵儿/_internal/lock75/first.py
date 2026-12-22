from publish import *
def contact():
 files=[]
 for sc in read(sb)['scenes'][-9:]:
  for r in sc['shots']:
   f=Path(r['shotDir'])/'planning'/(r['id']+'_first_frame.png')
   if f.is_file():files.append(f)
 print(len(files))
 folder=w/'planning';folder.mkdir(exist_ok=True)
 def thumb(pair):
  i,f=pair
  n=f.parents[3].name+'_'+f.parents[1].name
  ff('-i',f,'-vf',f"scale=164:92,drawtext=fontfile='Arial.ttf':text='{n}':fontcolor=yellow:fontsize=12:box=1:boxcolor=black:x=1:y=1",'-frames:v',1,'-q:v',3,folder/f'{i:02}.jpg')
 with cf.ThreadPoolExecutor(8)as pool:list(pool.map(thumb,enumerate(files)))
 ff('-i',folder/'%02d.jpg','-vf','tile=8x10:padding=1','-frames:v',1,'-q:v',2,w/'planning.jpg')
if __name__=='__main__':contact()
