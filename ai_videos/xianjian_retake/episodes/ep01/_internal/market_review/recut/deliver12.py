from route12 import *
from join9 import tc
def test(o):
 v=o['clips'];dx=o['audio'];lines=o['cues'];items=o['items']
 assert [u['id']for u in o['chapters']]==['s7','s11','s13','s8','s9','s16','s14','s18','s22']
 assert sum(y['count']for y in v)==o['frames']
 assert all(not z['key'].startswith('s21_')for z in v)
 assert not set(j['id']for j in lines)&{0,2,3,6,14,15,16,17,18,23,24,25,26,36,37,38,39,40,41,42,51,52,93}
 assert not any(z['id'] in (57,58) for z in lines)
 assert not any(z['ix']==16 for z in v)
 assert not any('回想'in z['speaker']for z in lines)
 assert all(z['key']not in ('ep1_s8_st5','ep1_s9_g1','ep1_s9_g3','ep1_s10_st1','ep1_s12_g1')for z in v)
 assert all(z['frames'][1]<=442 and (z['frames'][0]>=217 or z['fx'].startswith('crop=512:288:740')or z['fx'].startswith('crop=576:324:0'))for z in v if z['ix']==4)
 assert not any(i['ix']in (5,6,8,9,11,12,15) for i in dx)
 assert all(x['at']+x['count']==y['at']for x,y in zip(v,v[1:]))
 assert all(x['b']<=y['a']+.01 for x,y in zip(lines,lines[1:]))
 assert all(x['t']<x['photoAt']<x['end']and abs(x['end']-y['t'])<.001 for x,y in zip(items,items[1:]+[dict(t=o['frames']/24)]))
 assert len(items)==len(set(v['shot']for v in items))
 for k in ['s16_st6','s22_st1']:assert any(i['shot']==k for i in items)
def subtitles(o):
 entries=[]
 for z in o['cues']:
  if z['a']>=o['split']/24:continue
  msg=z['text'];a=z['a'];b=z['b'];chunks=[]
  for x in re.findall(r'.+?(?:[，。！、？…]+|$)',msg):
   if chunks and len(chunks[-1]+x)<=16:chunks[-1]+=x
   else:chunks.append(x)
  if len(chunks)>1 and len(chunks[-1])<4:chunks[-2:]=[''.join(chunks[-2:])]
  cur=a
  for i,x in enumerate(chunks):
   end=cur+(b-a)*len(x)/len(msg) if i<len(chunks)-1 else b
   entries.append(str(len(entries)+1)+'\n'+tc(cur)+' --> '+tc(end)+'\n'+x.rstrip('，。')+'\n\n');cur=end
 (out/'town.srt').write_text(''.join(entries),'utf8')
def run():
 o=read(out/'edit.json');meta=read(out/'mix.json');test(o);subtitles(o)
 assert meta['edl']==sha(out/'edit.json')
 rec=dict(edl=sha(out/'edit.json'),mix=sha(out/'mix.json'),wharf=meta['wharf'],source_board=board['input'])
 for k in ['all','town']:
  f=out/(k+'.mp4');vid=out/(k+'_raw.mp4');a=out/(k+'.wav')
  assert sha(a)==meta[k]
  ff('-i',vid,'-i',a,'-i',out/'town.srt','-map','0:v:0','-map','1:a:0','-map','2:s:0','-c:v','copy','-c:a','aac','-b:a','256k','-c:s','mov_text','-disposition:s:0','default','-metadata:s:s:0','language=zho','-movflags','+faststart',f)
  st=probe(f);frames=o['frames']if k=='all'else o['split'];duration=frames/24
  assert int(st[0]['nb_frames'])==frames and abs(float(st[0]['duration'])-duration)<.001 and abs(float(st[1]['duration'])-duration)<.024
  ff('-xerror','-threads',5,'-i',f,'-map','0:v:0','-map','0:a:0','-f','null','-')
  il,tp=loud(dec(f));print(k,duration,il,tp,flush=True);assert -18.8<il<-15 and tp<-.7
  rec[k]=dict(sha=sha(f),frames=frames,duration=duration,lufs=il,peak=tp)
  save(out/('verified_'+k+'.json'),rec[k])
 save(out/'decode.json',rec)
if __name__=='__main__':run()
