from panels import *
def describe(path):
 with Image.open(path)as im:
  im.load()
  x=np.asarray(im.convert('RGB'),dtype=float)
  h,v=x.shape[:2];h0=h//12;v0=v//20
  z=x[:h0*12,:v0*20].reshape(12,h0,20,v0,3).mean(axis=(1,3)).reshape(-1)
  z-=z.mean()
  return z/np.linalg.norm(z)
def diff(key):
 if not (out/(key+'.json')).exists():return []
 vs=batches[key]
 src=[r['image']for r in vs]
 dest=[out/Path(f).name for f in src]
 sim=np.stack(list(map(describe,src)))@np.stack(list(map(describe,dest))).T
 return [[key,src[j],str(dest[j]),round(float(sim[j,j]),3),src[int(np.argmax(sim[:,j]))]]for j in range(len(vs))]
with concurrent.futures.ThreadPoolExecutor(3)as pool:items=sum(pool.map(diff,batches),[])
items.sort(key=lambda x:x[3])
save(w/'similarity.json',items)
bad=[row for row in items if row[3]<.61 or row[1]!=row[4]]
print('different',len(bad),[(Path(i[1]).stem,i[3],Path(i[4]).stem)for i in bad][:22])
if bad:proof([f for row in bad[:30] for f in row[1:3]],'compare_scene',4,244,138)
