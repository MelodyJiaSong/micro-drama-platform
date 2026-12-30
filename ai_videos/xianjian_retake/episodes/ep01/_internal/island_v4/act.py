from angles import *
import re,copy
G=AA/'native';G.mkdir(exist_ok=True)
res=G/'ep01.mp4'
def take(n,again=False):
 a=AA/'porch' if again else AA
 f=rd(a/f'ledger/ep1_s{n}_g2.json')
 assert f['status']=='stored' and sha(R/f['path'])==f['sha']
 return R/f['path']
def stamp1(t):
 x=round(t*1000)
 return '00:%02d:%02d,%03d'%(x//60000,(x//1000)%60,x%1000)
def subs():
 txt=subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(prior),'-map','0:s:0','-f','srt','-']).decode('utf-8-sig').replace('\r','').strip()
 def seconds(a):return int(a[3:5])*60+float(a[6:].replace(',','.'))
 lines=[]
 for block in txt.split('\n\n'):
  i,time,*text=block.splitlines()
  a,b=map(seconds,time.split(' --> '));lines.append((a,b,'\n'.join(text)))
 return lines
def write_srt(new):
 lines=subs()
 for i in range(1,len(lines)):
  if lines[i][0]>=lines[i-1][1]:continue
  print('overlap original',i)
 out=[]
 for a,b,text in lines:
  if any(left/24-.05<=a<right/24 for left,right,delta,sub in new):continue
  change=sum(delta/24 for left,right,delta,sub in new if a>=right/24)
  out.append((a+change,b+change,text))
 for left,right,delta,sub in new:out.extend(sub)
 out.sort()
 assert len(lines)==len(out)
 for x,y in zip(out,out[1:]):
  assert x[1]<=y[0],(x,y)
 (G/'subs.srt').write_text('\n\n'.join(str(i+1)+'\n'+stamp1(a)+' --> '+stamp1(b)+'\n'+s for i,(a,b,s)in enumerate(out))+'\n','utf8')
 return out
def calc(bands):
 master=wav(str(Z/'sound.wav'));dry=wav(str(Y/'sync.wav'))
 assert len(master)==len(dry)==8319*B
 previous=0;pos=0;shots=[];mix=[];replacements=[];ids=[]
 q=copy.deepcopy(qa);rows=q['items']
 def retain(oldstart,oldend,k):
  if oldstart>=oldend:return
  shots.append((prior,oldstart,oldend-oldstart,'null'));mix.append(master[oldstart*B:oldend*B])
  for i,row in enumerate(qa['items']):
   frame=round(row['t']*24)
   if oldstart<=frame<oldend:
    for field in ['t','end','photoAt']:
     if field in row:rows[i][field]=row[field]+(k-oldstart)/24
 for band in bands:
  lo,hi,cutlist,snd,start,vol,sub,nav=band
  retain(previous,lo,pos);pos+=lo-previous
  shots+=cutlist;n=sum(z[2] for z in cutlist)
  part=master[lo*B:hi*B];voice=dry[lo*B:hi*B];bed=part-voice
  if n!=hi-lo:
   # Change only the instrumental bed, preserve pitch and each end of its musical phrase.
   l=n*B
   c=speedmap(bed,len(bed)/l)
   if len(c)<l:c=np.vstack([c,bed[-(l-len(c)):]])
   c=c[:l].copy()
   size=span(.08)
   curve=np.linspace(0,1,size)[:,None];c[:size]=bed[:size]*(1-curve)+c[:size]*curve
   c[-size:]=c[-size:]*(1-curve)+bed[-size:]*curve;bed=c
  if isinstance(snd,list):
   values=[]
   for path,f0,fr in snd:
    w=original(rel(path))[f0*B:(f0+fr)*B]
    if path.name.endswith('_fresh.mp4') and f0==1:
     w=w.copy();w[span(8.27):]=0
     w[span(8.20):span(8.27)]*=np.linspace(1,0,span(8.27)-span(8.20))[:,None]
    if f0==250:
     w=w.copy();w[:span(.14)]=0;w[span(.14):span(.18)]*=np.linspace(0,1,span(.18)-span(.14))[:,None]
    values.append(edge(w,.012,.019)*gain(w,vol))
   raw=np.concatenate(values)
  else:raw=original(rel(snd))[start*B:(start+n)*B].copy()
  assert len(raw)==len(bed)
  target=gain(raw,vol)
  print('sync gain',lo,float(target),round(float(gain(voice,vol)),3))
  buf=edge(raw,.02,.038)*target
  mix.append(buf+bed)
  replacements.append((lo,hi,n-(hi-lo),[(round(a+(pos-start)/24,3),round(b+(pos-start)/24,3),text)for a,b,text in sub]))
  ends=[x[1]for x in nav]+[n+start]
  for (i,v,ti,desc),w in zip(nav,ends[1:]):
   row=rows[i];a=v+pos-start;b=w+pos-start
   row.update(t=a/24,end=b/24,title=' · '.join(row['title'].split(' · ')[:2]+[ti]),note=desc,detail=desc,photoAt=((a+b)//2)/24,badge=f'{(b-a)/24:.2f} 秒')
   ids.append(i)
  pos+=n;previous=hi
 retain(previous,8319,pos);pos+=8319-previous
 lines=write_srt(replacements)
 for i in ids:
  row=rows[i];row['subtitle']=' '.join(x[2] for x in lines if row['t']+.1<x[1] and row['end']-.1>x[0])
 full=np.concatenate(mix)
 assert len(full)==pos*B
 assert np.array_equal(full[:3272*B],master[:3272*B])
 writewav(G/'sound.wav',full)
 for c in q['chapters']:c['t']=next(x['t'] for x in rows if x['chapter']==c['id'])
 q['duration']=pos/24;q['tagline']=f'{round(pos/24)//60} 分 {round(pos/24)%60:02d} 秒 · 720p · 梦中追逐无配乐'
 q['notes'][1]=dict(title='客栈里',items=['李大娘招呼人进屋，随从转向房门。首领打量着逍遥，留在廊上，等掌柜走开才开口。','醉汉靠着门柱讨酒，逍遥怕挨骂，转身听见恳求又迟疑。','听见门口的动静，逍遥停下来，走到醉汉身旁蹲下。'])
 validate(q,pos)
 save(G/'timeline.json',q);save(G/'edit.json',dict(sources=[[rel(src),frame,n,fx,sha(src)]for src,frame,n,fx in shots],frames=pos,voice=replacements,subtitles=lines,fingerprint=qa['sha256']))
 return shots,pos
def emit(shots,n):
 args=[];filts=[]
 for i,(src,start,d,fx)in enumerate(shots):
  assert 'crop=' not in fx and 'scale='not in fx
  v=next(x for x in info(src)if x.get('width'))
  assert int(v['width'])==1280 and int(v['height'])==720
  j=start%24 if src==prior else start
  args+=['-threads',2]+(['-ss',start//24]if src==prior and start>=24 else [])+['-i',src]
  f='' if src==prior else 'fps=24,'
  filts.append(f'[{i}:v:0]'+f+f'trim=start_frame={j}:end_frame={j+d},settb=1/24,setpts=N,{fx},setsar=1,format=yuv420p[z{i}]')
 count=len(filts)
 filts.append(''.join(f'[z{i}]'for i in range(count))+f'concat=n={count}:v=1:a=0,settb=1/24,setpts=N[v]')
 run([*args,'-i','sound.wav','-i','subs.srt','-filter_complex_threads',3,'-filter_complex',';'.join(filts),'-map','[v]','-map',f'{count}:a:0','-map',f'{count+1}:s:0','-af',f'alimiter=limit=0.733:level=false:attack=5:release=88:latency=1,apad,atrim=end_sample={n*B},asetpts=N/SR/TB','-c:v','libx264','-threads:v',10,'-r',24,'-crf',14,'-preset','veryfast','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-g',48,'-c:s','mov_text','-metadata:s:s:0','language=zho','-c:a','aac','-b:a','288k','-movflags','+faststart',res],G)
def inspect_reel():
 edit=rd(G/'edit.json');n=edit['frames']
 crosscheck.Q=G;crosscheck.inspect('act',res,n)
 q=rd(G/'timeline.json')
 frames=[(round((r['t']+r['end'])*12),r['shot'])for r in q['items']]
 for start in [0,40,80]:grid(res,frames[start:start+40],'native/ch'+str(start),5,220)
 picks=[]
 for i in [48,49,50,51,52,53,54,71,72,73,74,75,76,77,78,97,98,99,100,101]:
  r=q['items'][i];a=round(24*r['t']);b=round(24*r['end'])
  for z in [a+2,(a+b)//2,b-3]:picks.append((z,str(z)))
 grid(res,picks,'native/cuts',6,245)
 grid(res,[(k,str(k))for k in [3335,3358,3364,3370,3376,3380,3384,3388,3391,3396,3406,3420,3426,3431,3438,3454,3503,3531,3541,3555]],'native/entry',4,302)
 print(sha(res),flush=True)

