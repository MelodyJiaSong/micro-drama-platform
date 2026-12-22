from base import *
rows=[]
for n in range(1,11):
 m=read(board(n)/'audio_preview.json')
 start=len(rows)
 for item in m['items']:
  for j,f in enumerate(item['frames']):
   rows.append(dict(i=len(rows),n=n,tag=item['chapter']+'_'+item['shot'],j=j,title=item['title'],detail=item.get('detail',''),image=f['image'],orig=f.get('original'),sub=item.get('subtitle',''),who=item.get('speakers',[])))
 print(n,start,len(rows)-1,m['tagline'],len([r for r in rows[start:] if 'c34' in r['who']]))
save(w/'rows.json',rows)
def contact(k):
 fs=rows[k:k+80]; dest=w/f'old{k}.jpg'
 if dest.exists():return
 lst=w/f'old{k}.txt'
 lst.write_text(''.join("file '"+str(Path(f['image']).resolve().as_posix())+"'\n"for f in fs),encoding='utf8')
def thumb(r):
 k=r['i'];f=w/f'old/{k:03}.jpg';f.parent.mkdir(exist_ok=True)
 if not f.exists():ff('-i',r['image'],'-vf',f"scale=154:86,drawtext=fontfile='Arial.ttf':text='{k}':fontcolor=yellow:fontsize=14:box=1:boxcolor=black:x=1:y=1",'-frames:v',1,'-q:v',3,f)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(12) as pool:
  for i in range(0,len(rows),80):
   list(pool.map(thumb,rows[i:i+80]))
   ff('-start_number',i,'-i',w/'old/%03d.jpg','-vf','tile=8x10:padding=1','-frames:v',1,'-q:v',2,w/f'old{i}.jpg')
   print(i,flush=True)
