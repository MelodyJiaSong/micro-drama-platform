from conform import *
names={'A':'写实环境原图','B':'写实原图加几何位置图','C':'同机位写实背景'}
def href(path,ver,shot=''):
 return '/episode-preview?path='+path.as_posix()+'&v='+ver+shot
def save(f,obj):
 blob=json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode('utf8')
 assert len(blob)<1048576 and json.loads(blob)==obj
 tmp=f.with_suffix('.new132');tmp.write_bytes(blob);tmp.replace(f)
def put(p,q):
 q.parent.mkdir(parents=True,exist_ok=True)
 if not q.exists():shutil.copyfile(p,q)
 assert sha(p)==sha(q)
def group(label,item):
 src=read(N/'preview.json')['seedance']['groups'][19]
 g=copy.deepcopy(next(g for g in [src,*src['alternatives']] if g['id']=='M020'+label))
 g.pop('alternatives',None)
 r=next(a for a in p2['rows'] if a['group']==g['id'])
 assert r['inputs']==g['inputs'] and all(sha(x['path'])==x['sha256']for x in g['inputs'])
 assert r['shots'][0]['key']==shot and hashlib.sha256(r['prompt'].encode()).hexdigest()==g['promptSha256']==sha(g['promptPath'])
 assert read(Z/g['id']/'video.json')['prompt']==g['promptSha256']
 assert len(g['shots'])==1 and g['shots'][0]['staging']['key']==shot
 g['shots'][0]['item']=item
 g['title']='S34 · ST17 · '+label+' · '+names[label]
 return g
def still(d,tick,num,video):
 f=d/'_internal'/sha(video)[:12]/('still%03d.jpg'%num)
 f.parent.mkdir(parents=True,exist_ok=True)
 cap=cv2.VideoCapture(str(video));cap.set(1,tick);ok,fr=cap.read();cap.release()
 assert ok and cv2.imwrite(str(f),fr,[1,95])
 return f.as_posix()
def trialclip(labels):
 clip=Z/'samples.mp4'
 files=[Z/('M020'+c)/'original.mp4' for c in labels]
 line=[];parts=[];times=[];counts=[]
 for i,(c,f) in enumerate(zip(labels,files)):
  assert sha(f)==read(f.parent/'video.json')['sha']
  info=media(f)
  video,=[s for s in info if s['codec_type']=='video']
  assert any(s['codec_type']=='audio' for s in info)
  times.append(float(video['duration']));counts.append(int(video['nb_frames']))
  assert counts[-1] in [96,97] and 3.99<=times[-1]<=4.05
  line.extend(['-i',f]);parts.append(f'[{i}:a]aresample=48000,apad,atrim=end_sample={round(times[-1]*48000)},asetpts=PTS-STARTPTS[a{i}]')
 (Z/'raw.ffconcat').write_text('ffconcat version 1.0\n'+''.join(f'file M020{c}/original.mp4\nduration {sec:.6f}\n' for c,sec in zip(labels,times)),'utf8')
 run(['-copyts',*line,'-f','concat','-safe','0','-i',Z/'raw.ffconcat','-filter_complex',';'.join(parts)+';'+''.join(f'[a{i}]'for i in range(len(labels)))+f'concat=n={len(labels)}:v=0:a=1[all]','-map',str(len(labels))+':v:0','-map','[all]','-c:v','copy','-c:a','aac','-b:a','256k','-video_track_timescale','15360','-movflags','+faststart',clip])
 info=media(clip)
 print(info)
 assert abs(float(info[0]['start_time']))<.01 and int(info[0]['nb_frames'])==sum(counts) and all(abs(float(s['duration'])-sum(times))<.03 for s in info)
 iv=cv2.VideoCapture(str(clip))
 for c,f,count in zip(labels,files,counts):
  raw=cv2.VideoCapture(str(f))
  for frame in range(count):
   o1,b1=raw.read();o2,b2=iv.read()
   assert o1 and o2 and np.array_equal(b1,b2), (c,frame)
  raw.release()
 iv.release()
 return clip,times,counts
def pack(destination,doc,f):
 h=sha(f);v=destination/('video_'+h[:12]+'.mp4');put(f,v)
 doc.update(editVersion=h[:12],sha256=h,video=v.as_posix())
 doc['seedance']['cutSha256']=h
 return href(destination,h[:12])
def release(labels,best):
 notes=read(Z/'notes.json')
 clip,times,counts=trialclip(labels)
 demo=copy.deepcopy(seq)
 demo.update(title='第 3 集 · 荷叶水阵 · S34 ST17 试拍对比',tagline='原片同期声 · 每版 4 秒 · 依次播放 '+'、'.join(labels),chapters=[],items=[],duration=sum(times))
 demo['seedance']['groups']=[]
 for i,c in enumerate(labels):
  g=group(c,i+1)
  demo['seedance']['groups'].append(g)
  id='take'+c.lower()
  demo['chapters'].append(dict(id=id,t=sum(times[:i]),title=c+' · '+names[c]))
  x=copy.deepcopy(seq['items'][18])
  x.update(key=id+'_st17',chapter=id,t=sum(times[:i]),end=sum(times[:i+1]),title=g['title'],image=still(P2,sum(counts[:i])+52,i+1,clip),badge='Seedance · '+c,detail=notes[c],note=notes[c])
  demo['items'].append(x)
 demo.update(notes=[dict(title='对比方法',items=['同一句对白、同一套人物和道具。只改变环境与空间参考。画面保留每版全部原始帧，声音来自各自回片。',*[c+' 版 · '+notes[c] for c in labels]])])
 demoLink=pack(P2,demo,clip)
 before=href(C,seq['editVersion'],'&scene=s34&shot=st16')
 result={'compare':demoLink,'before':before}
 demo['navigation']=[dict(label='查看上版前后镜头',href=before)]
 if best in labels:
  p=Z/('M020'+best);cut=p/'cut.mp4';meta=read(p/'edit.json')
  assert sha(cut)==meta['digest']
  delta=meta['delta'];whole=copy.deepcopy(seq)
  whole['seedance']['groups'][8]=group(best,19)
  whole['items'][18].update(badge='S34 · ST17 · 试拍 '+best,image=still(C2,944,19,cut))
  for i,x in enumerate(whole['items']):
   if i>18:x['t']=(round(x['t']*24)+delta)/24
   if i>=18:x['end']=(round(x['end']*24)+delta)/24
  for ch in whole['chapters']:
   if ch['t']>=989/24:ch['t']+=delta/24
  assert all(y['end']==x['t']for y,x in zip(whole['items'],whole['items'][1:]))
  whole.update(duration=(4170+delta)/24,title='第 3 集 · 荷叶水阵 · 褐叶穿柱',tagline='S34 ST17 补拍 '+best+' · 76 镜 · 720p · Seedance 2.5')
  assert whole['items'][-1]['end']==whole['duration']
  whole['notes'][0]['items'][0]='本轮只更换 S34 ST17 画面和同期声。采用 '+best+' 版，保留其他 75 镜。'
  whole['navigation']=[dict(label='查看试拍对比',href=demoLink),dict(label='比较上版',href=before)]
  main=pack(C2,whole,cut)
  result.update(full=main,insert=main+'&scene=s34&shot=st15',refs=main+'&scene=s34&shot=st17&view=seedance')
  demo['navigation'].insert(0,dict(label='接回正片看 '+best+' 版',href=result['insert']))
  save(C2/'preview.json',whole)
 save(P2/'preview.json',demo)
 links={k:'http://127.0.0.1:8766'+v for k,v in result.items()}
 write(Z/'links.json',links);print(links)
if __name__=='__main__':release(sys.argv[1],sys.argv[2])