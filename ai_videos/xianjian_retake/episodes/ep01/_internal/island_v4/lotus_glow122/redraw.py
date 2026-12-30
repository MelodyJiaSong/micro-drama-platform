from raster import *
import concurrent.futures
todo=[i for n,a,b in read(H/'visibility.json') for i in range(a,b+1)]
print('frames',len(todo),flush=True)
with concurrent.futures.ThreadPoolExecutor(4)as out:
 pending=[]
 for i,f in enumerate(todo):
  pending.append(out.submit(replace_frame,H/'both'/f'f{f:04}.png',draw(f)))
  if len(pending)>9:assert pending.pop(0).result()
  if i%100==0:print(i,f,flush=True)
 for job in pending:assert job.result()
print(ctx.error,flush=True)
