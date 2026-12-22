from touch17 import *
def stream(f,s):
 cmd=['ffmpeg','-loglevel','error','-nostdin','-i',str(f),'-map','0:'+s,'-c','copy','-f','streamhash','-hash','sha256','-']
 return subprocess.check_output(cmd).decode('ascii').strip()
o=read(out/'edit.json');check(o)
assert cut16['cues']==o['cues'] and o['audio']==cut16['audio']
p=read(out/'picture.json');v=out/'all_raw.mp4';f=out/'all.mp4'
assert p['edl']==sha(out/'edit.json') and p['all']==sha(v) and sha(master16)==record16['sha']
ff('-i',v,'-i',master16,'-map','0:v:0','-map','1:a:0','-map','1:s:0','-c','copy','-disposition:s:0','default','-metadata','title=第二集 · 我也会去 · 转场精剪','-movflags','+faststart',f)
st=probe(f);dur=5680/24
assert int(st[0]['nb_frames'])==5680 and st[0]['avg_frame_rate']=='24/1'and abs(float(st[0]['duration'])-dur)<.001
assert st[0]['width']==1280 and st[0]['height']==720 and st[2]['codec_name']=='mov_text'
for x,y in zip(probe(master16),st):
 assert abs(float(x['start_time'])-float(y['start_time']))<.001 and abs(float(x['duration'])-float(y['duration']))<.001
hashes={s:stream(f,s) for s in ('a:0','s:0')}
assert all(hashes[s]==stream(master16,s) for s in hashes)
ff('-xerror','-threads',5,'-i',f,'-map','0:v:0','-map','0:a:0','-f','null','-')
il,tp=loud(dec(f));print(il,tp,flush=True);assert -18.8<il<-15 and tp<-.7
mix=read(base16/'mix.json');assert record16['mix']==sha(base16/'mix.json')
save(out/'mix.json',dict(edl=p['edl'],source=rel(master16),sha=sha(master16),audio=hashes['a:0'],original_mix=record16['mix'],mode='stream_copy'))
r=read(base16/'listening.json');assert r['episode']==sha(master16)
assert Path(r['response']).exists()
save(out/'listening.json',dict(r,episode=sha(f),reused_from=sha(master16),identical_stream=hashes['a:0'],receipt=sha(base16/'listening.json')))
save(out/'verified_all.json',dict(sha=sha(f),frames=5680,duration=dur,lufs=il,peak=tp,edl=p['edl'],mix=sha(out/'mix.json'),picture=sha(out/'picture.json'),streams=hashes,ledger=record16['ledger']))
print('ok',sha(f),flush=True)
