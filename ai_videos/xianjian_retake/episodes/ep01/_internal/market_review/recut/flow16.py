from research16 import *
def recut():
 o=copy.deepcopy(prev);v=[];u=0
 def add(i,l=None,h=None,fx=None):
  nonlocal u
  z=C[i].copy();a,y=z['frames'];a=l if l is not None else a;y=h if h is not None else y
  z.update(frames=[a,y],at=u,count=y-a,fx=fx if fx is not None else z['fx']);v.append(z);u+=y-a
 def same(i,j):
  for k in range(i,j+1):add(k)
 def match(i):assert u==C[i]['at'],(i,u,C[i]['at'])
 # Establish who is at the stove. Cut away to the steam only once as he stands.
 add(1,0,23);add(1,49,329);add(3);add(4,183,264);add(6,333,384);add(7)
 match(8)
 add(9,2,367);add(13,3,66);add(14,435,504);match(15)
 # She releases the pepper before the other sister speaks from the doorway.
 add(13,67,96);add(15,31,286);add(18);add(19);add(20,517,614);add(22);match(23)
 add(23,110,452);add(26,52,87);add(27,15,264);match(29)
 # Brief cut back to the listener as the woman begins her answer. Keep the
 # absent passerby outside the frame. Allow the call to lead into the market.
 add(30,1,36);add(29,36,100);add(30,100,133);add(31,133,212);add(32,217,257)
 add(33,360,437);add(34,36,138);match(35)
 add(35,168,453);add(35,138,168);add(38,42,121,'crop=704:396:146:28,scale=1280:720:flags=lanczos');add(39);match(40)
 add(40);add(41)
 # Ride the actual dolly/pan toward the river. No reveal of the discontinuous bag.
 motion="scale=3264:1836:flags=lanczos,zoompan=z='1+0.42857*(1+cos(PI*clip((on-25)/55,0,1)))/2':x='(iw-iw/zoom)*0.46':y='0':d=1:s=1280x720:fps=24"
 add(42,337,504,motion);match(44)
 # The approaching dock is now seen from his POV, with an oar at work.
 add(51,8,67);add(45,89,434);add(49,481,600);match(52)
 # Preserve the real turn and real change of camera rather than a synthetic close-up.
 add(52,10,48);add(53,68,264);match(56)
 add(56,11,350);add(56,350,388,'crop=736:414:544:16,scale=1280:720:flags=lanczos')
 add(57,0,191);add(59,240,607);match(62)
 add(62,fx="eq=gamma='1+0.37*clip((n-300)/40,0,1)':eval=frame");add(63);assert u==o['frames']==5680
 o['clips']=v
 marks={'s7_st9':405,'s11_st5':954,'s13_st1':1052,'s8_st8':2567,'s9_st4':2637,'s16_st6':3061,'s14_st6':3927,'s18_st9':4842}
 notes={'s13_st1':'秀兰放下辣椒，香兰在院门外叫住逍遥。','s8_st7':'旺财嫂讲起小虎求药的事，来福婶停下来听。','s8_st8':'逍遥听见小虎的名字回头，紧接着听见孩子喊他。','s9_st7':'逍遥没有答应明天的事。小虎还抬头等着他。','s14_st1':'逍遥往渡口看去，一只小船正撑离石岸。','s14_st7':'他循着水面望过去，栈桥边停着渔船。','s18_st1':'逍遥在背后喊张四，问他有没有鲜虾。','s18_st9':'听见栈桥上的脚步声，张四走近，忍不住插话。'}
 for j in o['items']:
  if j['shot']in marks:j['t']=marks[j['shot']]/24
  if j['shot']in notes:j.update(note=notes[j['shot']],detail=notes[j['shot']])
 for j,x in enumerate(o['items']):
  h=o['items'][j+1]['t']if j+1<len(o['items'])else u/24
  if x['shot']in marks or h!=x['end']:
   x.update(end=h,photoAt=x['t']+.47*(h-x['t']),badge='%.2f 秒'%(h-x['t']))
 for c in o['chapters']:c['t']=next(z['t']for z in o['items']if z['chapter']==c['id'])
 o['bridges']=[dict(at=3281,kind='memory',inside=36,handles=6)]
 check(o);save(out/'edit.json',o);return o
def memory(v,paths):
 # Use six extra live frames of the kitchen on either side for the flashback;
 # neither faces nor the underlying sound are frozen.
 j=next(j for j,z in enumerate(v)if z['at']==3281)
 a,b,c=v[j-1:j+2]
 assert (a['count'],b['count'],c['count'])==(141,36,39)
 p=part(dict(b,frames=[0,48],count=48))
 m=out/'memory.mp4'
 seq=[paths[j-1],p,paths[j+1]]
 vf=';'.join(f'[{i}:v]settb=1/24,setpts=N,format=yuv444p[v{i}]'for i in range(3))
 vf+=";[v0][v1]xfade=transition=fade:duration=0.25:offset=5.625[m];[m][v2]xfade=transition=fade:duration=0.25:offset=7.375,format=yuv420p[v]"
 ff('-i',seq[0],'-i',seq[1],'-i',seq[2],'-filter_complex_threads',3,'-filter_complex',vf,'-map','[v]','-an','-c:v','libx264','-crf',13,'-preset','veryfast','-threads',4,'-g',24,'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale',24000,m)
 assert int(probe(m)[0]['nb_frames'])==216,probe(m)[0]['nb_frames']
 pairs=[(p,z['count']) for p,z in zip(paths,v)];pairs[j-1:j+2]=[(m,216)];return pairs
def build(o):
 with ThreadPoolExecutor(4)as pool:parts=list(pool.map(part,o['clips']))
 paths=memory(o['clips'],parts)
 txt=out/'all.txt';txt.write_text(''.join("file '%s'\nduration %.9f\n"%(p.as_posix(),n/24)for p,n in paths),'utf8')
 ff('-f','concat','-safe','0','-i',txt,'-map','0:v','-c','copy','-an','-video_track_timescale',24000,out/'all_raw.mp4')
 assert int(probe(out/'all_raw.mp4')[0]['nb_frames'])==o['frames']
 save(out/'picture.json',dict(edl=sha(out/'edit.json'),all=sha(out/'all_raw.mp4'),cuts=[dict(src=rel(p),frames=n,sha=sha(p))for p,n in paths]))
 print('picture',len(paths),o['frames'],flush=True)
if __name__=='__main__':build(recut())
