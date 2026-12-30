from fields import *
tracks['spot']=np.zeros((A*3,2),'f')
keys=sys.argv[1:]or list(B)
b=2.5
for n in range((len(keys)+11)//12):
 out=np.zeros((A*30,2),'f');ls=[]
 for j,k in enumerate(keys[n*12:n*12+12]):
  tracks['spot'][:]=0
  try:spot('a01',0,k,-8)
  except Exception as ex:print(k,ex);continue
  a=round(b*A*j);w=tracks['spot'][:round(A*(b-.1))]
  out[a:a+len(w)]=w;ls.append(k)
 name='foley'+str(n+1)
 edit_wav(out,V/'qc'/(name+'.wav'));print(name,' '.join(ls),flush=True)
