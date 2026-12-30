from inkmix import read,rel,U,wr,R,E,I,sr,sf,np,subprocess
V=I/'reed2';b=E/'_internal/arc10_v4/speech';v=E/'audio/preview/yu_hang_voice'
def library():
 n=['065_2','115_6','071_1','092_5','115_4','094_5','s18_11','s26_02','s26_07','s19_06','s22_03','s27_03','s16_08','065_4','095_1','051_3']
 for k in n:
  z=b/(k+'_el')/'result.mp3' if not k.startswith('s') else v/k.split('_')[0]/'lines'/(k+'.wav')
  if z.exists():yield k,z
if __name__=='__main__':
 x=[];o={}
 for k,z in library():
  y=read(z);s=sum(len(l)for l in x)/sr
  print(k,round(s,2),round(s+len(y)/sr,2));o[k]=[s,s+len(y)/sr,rel(z)]
  x.extend([y,np.zeros((24000,2))])
 sf.write(V/'audition.wav',np.vstack(x),sr); wr(V/'audition.json',o)
