from route10 import *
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
   if i==14 and a==5:y[3*48000:round(8.5*48000)]*=1-.52*smooth(np.ones((264000,2),'float32'),.53,.44)
   if i==16 and a==294:y[:9000]*=np.linspace(0.,1.,9000)[:,None]
   if i==16 and a==141:smooth(y,.08,.17)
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
 st=at('s7_st6');y=dec(have(7)['path'],.24,2.25)
 put(foley,st-.47,smooth(gain(filt(y,75,10500),-36),.33,.42))
 fx(10,.22,2.21,t(11)-1.1,-39,.55,.74)
 fx(13,.04,1.77,t(13)-1.1,-37,.45,.47)
 fx(2,3.25,5.84,t(8)-.84,-38,.44,.5)
 fx(2,3.3,5.76,at('s8_st5')-1.3,-39,.45,.73)
 fx(4,15.65,17.04,t(9)-.97,-39,.12,.4)
 fx(16,5.77,7.17,t(16)-.47,-39,.14,.51)
 start=at('s16_st5')
 y=dec(have(16)['path'],.6,5.43);put(foley,start-.1,smooth(gain(filt(y,92,8600),-38.2),.35,.37))
 fx(16,9.57,12.19,start+1.56,-31.8,.09,.16)
 fx(17,.04,1.43,at('s16_st6')-.78,-38,.47,.45)
 for a,off,h,lvl in [(t(14)-1.1,0,4.4,-41),(at('s14_st7')-.23,.27,4.4,-38),(t(18)-.64,3.6,3.14,-41),(at('s18_st8')-.84,1.9,4.06,-38),(t(22)-4.7,.7,5.14,-39)]:
  y=dec(have(14)['path'],off,h);put(foley,a,smooth(gain(filt(y,96,7800),lvl),.4,1.05))


 fx(7,.04,.89,t(22)-.34,-34,.06,.08)
 fx(13,.01,1.7,t(22)+1.46,-42,.46,.52)
 steps=dec(have(8)['path'])
 for j,(a,h) in enumerate([(3.06,3.43),(2.,2.33),(4.04,4.33),(.35,.62)]):
  x=steps[round(a*48000):round(h*48000)].copy()
  put(foley,t(22)-.87+.265*j,smooth(gain(filt(x,140,3250),-42+2.1*j),.021,.058))
 fx(14,2.48,4.32,at('s14_st6')-.43,-39.5,.29,.46)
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
 cue(3,0,t(11)+2.52,4,-37.8,.81,5.1)
 cue(1,t(11)-3.9,t(11)+9.95,.74,-41,1.21,4.25,1750)
 cue(3,t(11)+3.03,t(13)+4.7,88,-37.6,4.29,5.02)
 cue(2,t(13)-1,t(8)+1,45,-38.9,3.53,3.22)
 cue(3,t(8)-2.1,at('s8_st5')+2,130,-38.9,3.2,4.3)
 cue(2,at('s8_st5')+1.5,t(9)+2,117,-38.3,4.51,4.1)
 cue(3,t(9)-.91,at('s16_st6')+1.03,213,-36.4,2.32,3.3)
 cue(2,at('s16_st6')-.65,t(14)+5,7,-36.7,3.8,4.15)
 cue(1,t(14)+.33,t(14)+13.2,1.22,-42.6,2.25,3.8,1430)
 cue(3,t(14)+8,t(18)+13,160,-39.1,4.2,4.2)
 cue(4,t(18)+9,t(18)+36,1.3,-36.2,3.55,4.6)
 cue(2,t(18)+31,t(22)+.08,165,-37.4,4.5,.54)

 # Street music cuts out at the cry. There is no cheery flute under the news.
 cue(2,t(22)+6.65,n/48000,184,-41.6,2.33,.8,720)
 z=d+foley+music;smooth(z,.01,.37)
 il,tp=loud(z);z*=amp(-16.86-il);mx=np.abs(z).max(axis=1);z*=uniform_filter1d(1/np.maximum(1,maximum_filter1d(mx,size=3751)/.73),1961)[:,None]
 sf.write(out/'all.wav',z,48000,subtype='PCM_24');sf.write(out/'town.wav',smooth(z[:o['split']*2000].copy(),0,.52),48000,subtype='PCM_24')
 save(out/'mix.json',dict(edl=sha(out/'edit.json'),wharf=voiced,tracks=tracks,parts=events,all=sha(out/'all.wav'),town=sha(out/'town.wav')))
 print('mix',voiced,loud(z),flush=True)
if __name__=='__main__':score(read(out/'edit.json'))
