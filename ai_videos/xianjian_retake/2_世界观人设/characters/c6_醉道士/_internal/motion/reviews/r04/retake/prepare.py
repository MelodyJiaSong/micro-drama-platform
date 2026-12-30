from evidence import *
v=read(r/'blindplay.py')
v='from evidence import *\n'+v[:v.index('B=R.parents')]+'def now():return datetime.datetime.now().astimezone().isoformat()\n'+v[v.index('from playwright.sync_api'):]
v=v.replace("{'width':720,'height':500}","{'width':1280,'height':720}")
v=v.replace("for key in ['altar','sleep','forest']:\n  p=B/key/'play.mp4'","for key,p in [(s.name[:5]+'_'+v,s/f'ref/unity/v008/{v}.mp4') for s in S for v in ['color','white']]:\n  if (R/(key+'_play.json')).is_file() and js(R/(key+'_play.json'))['sha256']==sha(p):continue\n  old(p,js(x/'inputs.json')[p.relative_to(c).as_posix()])")
(x/'play.py').write_text(v,encoding='utf8')
v=read(r/'details.py').replace('from links import *','from evidence import *\nr=x').replace('r04_open7','r04_open8').replace('v007','v008')
v=v.replace('0,73,74,97,113,114,120,129,154,176,177,209,214,215,223,241,242,249,250,255,261,278,287,353','0,73,74,97,113,114,120,129,154,176,177,181,197,209,212,213,214,215,216,217,218,219,220,221,222,223,224,225,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,241,242,243,244,245,246,247,248,249,250,251,252,253,254,255,256,257,258,259,260,261,262,263,264,265,270,277,278,282,283,286,287,288,300,307,333,353')
v=v.replace("k=0;delta=[];last=None;grey=[]","k=0;delta=[];last=None;grey=[];actor=[];ref214=None;static=[]")
v=v.replace("if k==pk:", """if key=='k6003':
    if k==214: ref214=frame.copy()
    if 214<=k<=254:
     # Compare the actor's half of the frame against the last empty frame.
     roi=cv.absdiff(frame[:550,665:1100],ref214[:550,665:1100]).max(axis=2)
     ys,xs=np.where(roi>=24)
     actor.append([k,len(ys),int(np.min(ys)) if len(ys) else None,int(np.max(ys)) if len(ys) else None])
  """+" if k==pk:")
v=v.replace('last=mono', 'if delta and delta[-1]==0:static.append(k)\n   last=mono').replace("'stream':stream", "'stream':stream,'static':static")
v=v.replace("print(data,flush=True);notes.append(data)","print(data,flush=True);notes.append(data)\n  if actor:put(r/(key+'_'+ver+'_actor.json'),actor)")
(x/'decode.py').write_text(v,encoding='utf8')
