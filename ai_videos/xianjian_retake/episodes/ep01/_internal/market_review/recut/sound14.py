from route14 import *
def sub(a,b):return slice(round(a*48000),round(b*48000))
# Use the same actors' recorded lines in this take. Repair two clipped consonants in the temporary dialogue track.
def cut(d):
 d[sub(186.344,186.434)]=smooth(d[sub(194.637,194.727)].copy()*amp(3.9),.006,.004)
 beg=199.276;tail=199.997
 src=d[sub(182.567,182.567+tail-beg)].copy()
 d[sub(beg,tail)]=smooth(src*amp(-4),.009,.111)
 return d
def score(o):
 n=o['frames']*2000
 d=np.zeros((n,2),'float32');foley=np.zeros_like(d);music=np.zeros_like(d)
 def t(i):return next(z['t']for z in o['chapters']if z['id']=='s'+str(i))
 def at(i):return next(z['t']for z in o['items']if z['shot']==i)
 def put(bus,start,y):
  start=round(start*48000);m=min(len(y),len(bus)-start)
  assert start>=0 and m>0;bus[start:start+m]+=y[:m]
 @lru_cache(None)
 def dry(i):return sf.read(rd/f'dx{i}.wav',dtype='float32')[0]
 def slice0(i,a,h):return dry(i)[round(a*48000):round(h*48000)].copy()
 def fx(i,a,h,start,db,attack=.06,release=.09):
  put(foley,start,smooth(gain(slice0(i,a,h),db),attack,release))
 events=[]
 for j in o['audio']:
  a,h=j['a'],j['b'];i=j['ix'];start=j['at']/24
  if i>=0:
   y=dry(i)[a*2000:h*2000].copy()
   if i==1 and a==172:y[:4100]=0
   if i==4 and a==328:y[:6500]*=np.linspace(0.,1.,6500)[:,None]
   if i==14 and a==30:y[3*48000:round(8.5*48000)]*=1-.52*smooth(np.ones((264000,2),'float32'),.53,.44)
   if i==16 and a==294:y[:9000]*=np.linspace(0.,1.,9000)[:,None]
   if i==16 and a==148:smooth(y,.08,.17)
   if i==16 and a==294:y[:1050]=0
   put(d,start,smooth(y,.014,.026))
  else:
   ch=j['key'].split('_')[0]
   if j['key']=='s21_st4':continue
   u=round((items1[ch+'_st1']['t']-frames0)*24);w=pg/(ch+'_review_v1')/'_internal'
   main,mu=[sf.read(w/(nm+'.wav'),dtype='float32',start=(a-u)*2000,stop=(h-u)*2000)[0]for nm in ('scene','music')]
   y=main-mu
   assert len(y)==2000*(h-a)
   put(d,start,smooth(y,.012,.018)*amp(.4))
  events.append((i,start,len(y)/48000))
 # Emit no invented line or voice. If the job has not completed, keep the question as a review caption.
 wharf=rd/'bridges/wharf/clip.json';voiced=False
 if wharf.exists():
  x=read(wharf);assert sha(x['path'])==x['sha'] and x['line']=='张四哥，今天有鲜虾吗？';y=dec(x['path'])
  nz=np.where(np.max(np.abs(y),axis=1)>.008)[0];y=y[max(0,nz[0]-2100):nz[-1]+3100]
  if len(y)<2.55*48000:
   put(d,t(18)+.035,smooth(gain(y,-22),.02,.04));voiced=True
 # Cross the cut to the next courtyard on birds, then well water. Hold location sound under the women's dialogue.
 st=at('s7_st6');y=dec(have(7)['path'],2.12,1.82)
 put(foley,0,smooth(gain(filt(dec(have(7)['path'],0,1.84),86,11200),-33.5),.14,.72))
 put(foley,st-.47,smooth(gain(filt(y,75,10500),-36),.33,.42))
 fx(2,3.3,4.36,t(11)-.2,-39,.22,.4)
 fx(13,.04,1.77,t(13)-1.1,-37,.45,.47)
 fx(2,3.25,5.84,t(8)-.84,-38,.44,.5)
 fx(2,4.48,6.59,at('s8_st5')-.76,-35.4,.39,.47)
 fx(4,15.65,17.04,t(9)-.97,-39,.12,.4)
 fx(7,.17,1.12,t(16)-.66,-40,.22,.3)
 fx(17,.04,1.29,t(16)-.44,-40.5,.45,.48)
 for a,off,h,lvl in [(t(14)-1.2,4.54,2.34,-42.6),(at('s14_st7')-.46,0,5.7,-40.3),(at('s18_st8')-.44,4.27,2.52,-44.3)]:
  y=dec(have(14)['path'],off,h);put(foley,a,smooth(gain(filt(y,96,7800),lvl),.4,1.05))


 fx(7,.04,.89,t(22)-.34,-34,.06,.08)
 # Keep a soft street bed as she catches her breath.
 town=dec(have(11)['path'],.04,1.35)
 put(foley,t(22)+.48,smooth(gain(filt(town,120,4900),-42),.31,.46))
 fx(13,.08,1.73,t(22)+1.29,-42,.58,.42)
 fx(2,2.06,3.12,t(22)+2.44,-45,.42,.29)
 put(foley,t(22)+2.64,smooth(gain(filt(dec(have(11)['path'],2.91,1.01),105,4200),-45),.45,.37))
 fx(7,.11,1.19,t(22)+3.22,-47,.36,.46)
 fx(13,.22,1.46,t(22)+4.01,-48,.58,.58)

 steps=dec(have(8)['path'])
 for j,(a,h) in enumerate([(.34,.61),(3.06,3.39),(2.01,2.34)]):
  x=steps[round(a*48000):round(h*48000)].copy()
  put(foley,t(22)-1.86+.46*j,smooth(gain(filt(x,100,3000),-39+j*.75),.023,.048))
 for j,(a,h) in enumerate([(3.06,3.43),(2.,2.33),(4.04,4.33),(.35,.62)]):
  x=steps[round(a*48000):round(h*48000)].copy()
  put(foley,t(22)-.61+.249*j,smooth(gain(filt(x,140,3250),-42+2.1*j),.021,.058))
 fx(14,2.78,4.59,at('s14_st6')-.23,-43,.38,.52)
 for ii,(a,h)in enumerate([(2.,2.37),(3.06,3.46),(4.04,4.38),(.33,.63),(3.06,3.43),(2.,2.34),(4.04,4.33)]):
  sample=steps[int(a*48000):int(h*48000)].copy()
  sample=gain(filt(sample,94,3900),-33.8-ii*.96)
  put(foley,at('s22_st6')-.22+(.0,.26,.54,.8,1.08,1.34,1.64)[ii],smooth(sample,.014,.055))
 fx(13,.04,1.76,at('s22_st6')+.67,-42,.32,.81)
 songs=read(b/'mix.json')['tracks'];tracks=[]
 def cue(i,a,h,off,db,attack,fade,hz=None):
  src=songs[i];assert sha(src['file'])==src['sha']
  y=dec(src['file'],off,h-a)
  if hz:y=filt(y,80,hz)
  put(music,a,smooth(gain(y,db),attack,fade));tracks.append([i,src['file'],src['sha'],a,h,off,db])
 # Let each musical phrase finish. The well starts with cloth and water alone.
 cue(1,.38,18.65,1.4,-40.6,.99,3.3,2740)
 cue(3,15.85,t(8)+1.07,71,-37.9,3.8,6.4)
 cue(2,at('s8_st5')+.48,t(9)+1.2,115,-39.9,4.32,3.85)
 cue(3,t(9)-1.2,at('s16_st6')+1.25,207,-38.9,3.46,4.4)
 cue(2,at('s16_st6')-.45,t(14)+2.22,6.15,-38.4,4.15,4.53)
 cue(4,t(14)+2.55,t(18)+5.45,.34,-41.3,4.68,5.6,2150)
 cue(3,t(18)+3.14,t(22)+.14,158,-38.7,4.73,1.73)
 cue(2,t(22)+3.57,n/48000,181.85,-41.7,3.64,1.32,880)
 # Reduce music a little while someone speaks, retaining natural pauses.
 mask=np.ones(n,'float32')
 for c in o['cues']:
  mask[max(round((c['a']-.19)*48000),0):round((c['b']+.18)*48000)]=0
 music*=(.77+.34*uniform_filter1d(mask,64611))[:,None]
 if not voiced:
  assert o['frames']==5579 and o['split']==4046
  prior=sf.read(rd/'mix13/dialogue.wav',dtype='float32')[0]
  assert np.array_equal(prior,d)
  cut(d)
 sf.write(out/'score.wav',music,48000,subtype='FLOAT')
 sf.write(out/'location.wav',foley,48000,subtype='FLOAT')
 sf.write(out/'dialogue.wav',d,48000,subtype='FLOAT')
 z=d+foley+music;smooth(z,.01,.37)
 il,tp=loud(z);z*=amp(-16.86-il);mx=np.abs(z).max(axis=1);z*=uniform_filter1d(1/np.maximum(1,maximum_filter1d(mx,size=3751)/.73),1961)[:,None]
 sf.write(out/'all.wav',z,48000,subtype='PCM_24');sf.write(out/'town.wav',smooth(z[:o['split']*2000].copy(),0,.52),48000,subtype='PCM_24')
 save(out/'mix.json',dict(edl=sha(out/'edit.json'),wharf=voiced,tracks=tracks,parts=events,all=sha(out/'all.wav'),town=sha(out/'town.wav')))
 print('mix',voiced,loud(z),flush=True)
if __name__=='__main__':score(read(out/'edit.json'))
