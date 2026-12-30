from base115 import *
from fractions import Fraction
P=read(W/'plan.json')
keys=[g['id'] for g in P['groups']]
scene=E/'previews/ep03_lotus_take115'
def select(count):
 choices=read(W/'trims.json')if(W/'trims.json').exists()else{}
 segments=[];timecode=0
 for g in P['groups'][:count]:
  k=g['id'];d=W/k
  v=d/'original.mp4';info=read(d/'video.json');meta=read(d/'measured.json')
  assert sha(v)==info['sha']==meta['sha'] and info['sid']==read(d/'receipt.json')['submit_id']
  assert read(d/'receipt.json')['prompt']==joined(g)
  i=g['shots'][0]['item'];j=g['shots'][-1]['item']
  a=round(P['items'][i-1]['t']*24)
  b=round(P['items'][j-1]['end']*24)
  pts=sorted(float(p['pts_time'])for p in json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','json',v]))['packets'])
  assert len(pts)==meta['frames']
  media=next(m for m in info['probe']['streams']if m['codec_type']=='video')
  total=min(round(float(media['duration'])*24),24*g['seconds'])
  cut=choices.get(k,{})
  width=cut.get('length',b-a)
  start=cut.get('start',round((total-width)*.40))
  assert start>=0 and start+width<=total,(k,start,width,total)
  slot=dict(key=k,source=rel(v),sha=info['sha'],sid=info['sid'],n=width,first=i,last=j,t0=timecode,t1=timecode+width,origin=start,srcEnd=start+width,trim=[start,total-width-start],expected=[a,b],fps=len(pts)/float(media['duration']),cuts=[round(pts[f]*24)for f in meta['cuts']],adjustments=cut)
  segments.append(slot);timecode+=width
 return segments
def assemble(count):
 slots=select(count)
 output=W/('edit%02d'%count);output.mkdir(exist_ok=True)
 listing=output/'movie.ffconcat';lines=['ffconcat version 1.0']
 for seg in slots:
  k=seg['key'];v=W/k/'original.mp4';f=W/k/('select_%s_%s.mp4'%(seg['origin'],seg['srcEnd']))
  if seg['adjustments'].get('custom'):
   from patches115 import special
   f=f.with_name('shot_'+seg['adjustments']['custom']+'_'+sha(W/'patches115.py')[:8]+'.mp4')
   if not f.exists():special(seg,f)
   assert abs(float(probe(f)['format']['duration'])-seg['n']/24)<.009
  if not f.exists():
   tmp=f.with_suffix('.tmp.mp4')
   vf='fps=24,trim=start_frame=%d:end_frame=%d,setpts=PTS-STARTPTS,scale=1280:720:flags=lanczos,setsar=1,format=yuv420p'%(seg['origin'],seg['srcEnd'])
   sp.run(['ffmpeg','-v','error','-y','-nostdin','-threads','3','-filter_threads','2','-i',v,'-map','0:v','-an','-vf',vf,'-r','24','-c:v','libx264','-crf','14','-preset','veryfast','-threads','4','-g','36','-video_track_timescale','24000',tmp],check=True)
   assert abs(float(probe(tmp)['format']['duration'])-seg['n']/24)<.009
   tmp.replace(f)
  lines.append("file '"+f.resolve().as_posix()+"'")
  lines.append('duration %.9f'%(seg['n']/24))
 listing.write_text('\n'.join(lines)+'\n',encoding='utf8')
 save(output/'timeline.json',slots)
 sp.run(['ffmpeg','-v','error','-y','-nostdin','-f','concat','-safe','0','-i',listing,'-c:v','copy','-an',output/'picture.mp4'],check=True)
 print('selected',len(slots),slots[-1]['t1']/24)
 return output
if __name__=='__main__':assemble(int(sys.argv[1]))
