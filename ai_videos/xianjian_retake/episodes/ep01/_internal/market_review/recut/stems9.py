from assemble7 import *
rd=b/'recut'
def main():
 o=read(cut/'edl.json');g=read(cut/'sound.json')['gains'];cache={}
 for ix,row in enumerate(o['edits'][:-1]):
  k=row['key'];i,j=row['frames'];orig=sound(k)
  if ix==1:pass
  if ix==2 or ix==13:
   vid='s8_02' if ix==2 else 's13_02'
   ref=next(x for x in read(b/'mix.json')['voices']if x['id']==vid)
   assert sha(root/ref['path'])==ref['sha']
   st=round((9.94 if ix==2 else 4.215)*48000)
   fix=mix.rate(mix.decode(root/ref['path'],2.04,1.94),1.112) if ix==2 else mix.decode(root/ref['path'],3.82,2.17)
   dst=orig[st:st+len(fix)];gdb=mix.level(dst)-mix.level(fix)
   amt=mix.fades(np.ones_like(dst),*( (.069,.077) if ix==2 else (.075,.041)))
   dst[:]=dst*(1-amt)+fix*mix.amp(gdb)*amt
  if ix==14:
   fix=sound('ep1_s7_g1')[round(9.45*48000):round(11.61*48000)]
   st=round(22.04*48000);dst=orig[st:st+len(fix)];gdb=mix.level(dst)-mix.level(fix)-.8
   amt=mix.fades(np.ones_like(dst),.095,.101);dst[:]=dst*(1-amt)+fix*mix.amp(gdb)*amt
  filtered=sosfilt(butter(2,61,btype='highpass',fs=48000,output='sos'),orig,axis=0).astype(np.float32)*mix.amp(g[k])
  sf.write(rd/f'dx{ix}.wav',filtered,48000,subtype='FLOAT')
  assert sha(root/row['source'])==row['source_sha']
  print(k,len(filtered)/48000,mix.level(filtered))
if __name__=='__main__':main()
