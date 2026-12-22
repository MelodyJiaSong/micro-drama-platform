from research16 import *
def mix():
 o=read(out/'edit.json');check(o);n=o['frames']*2000
 def bus(name):
  y,r=sf.read(final/(name+'.wav'),dtype='float32')
  assert r==48000 and len(y)==n;return y
 dx=bus('production');air=bus('ambience');music=bus('score')
 notes=[];stems={}
 def draw(x,points):
  a=int(points[0][0]*48000);b=int(points[-1][0]*48000)
  x[a:b]*=np.interp(np.arange(a,b),[round(t*48000)for t,y in points],[amp(y)for t,y in points])[:,None]
  notes.append(dict(bus='production'if x is dx else 'ambience' if x is air else 'score',fader=points))
 def bridge(i,a,b,t,db,attack=.3,fade=.4,high=7400):
  path=rd/f'dx{i}.wav'if i<18 else raw/f'{i-18}.wav'
  y,r=sf.read(path,start=round(a*48000),stop=round(b*48000),dtype='float32')
  y=filt(y,100,high);assert r==48000 and len(y)>=(b-a)*48000-1.1
  pos=round(t*48000);v=smooth(gain(y,db),attack,fade);air[pos:pos+len(v)]+=v
  notes.append(dict(action='bridge',src=rel(path),sha=sha(path),source=[a,b],at=t,rms=rms(v),ramp=[attack,fade]))
 # Room tone and doorway, maintaining the original spoken parts.
 bridge(18,3.07,4.26,16.56,-45,.33,.45,4900)
 bridge(13,.32,1.78,18.31,-42,.49,.57)
 bridge(4,16.0,16.99,21.44,-44,.43,.39)
 bridge(17,18.43,19.27,42.25,-45,.33,.4)
 # Release the embedded strings early. Keep the score and actual footsteps,
 # bringing up the village well across the outgoing shot.
 draw(dx,[(64.78,0),(65.5,-3),(67.68,-3),(68.41,-6),(69.02,-17),(69.44,-40),(70.37,-45),(70.42,-4),(71.24,0)])
 draw(air,[(69.05,0),(69.6,3),(70.45,3),(71.3,0)])
 bridge(13,.02,1.79,68.18,-42,.58,.76)
 bridge(17,.09,1.15,84.11,-43,.4,.43)
 # The gossip carries over the listener instead of cutting to a new wall of sound.
 draw(dx,[(96.13,0),(96.35,-11),(96.49,-18),(96.51,-7),(96.68,0)])
 bridge(14,2.51,3.64,95.89,-43.5,.36,.55,5800)
 bridge(18,3.13,4.27,105.27,-44,.43,.52)
 draw(dx,[(108.19,0),(108.72,-3.7),(109.13,0)])
 bridge(13,.02,1.77,107.73,-42,.6,.7)
 bridge(7,5.7,6.33,114.13,-45,.22,.27)
 draw(air,[(125.38,0),(125.8,-3),(126.56,-3),(127.61,0)])
 draw(dx,[(126.21,0),(126.31,-8),(126.8,-5),(127.45,0)])
 bridge(13,.13,1.69,125.66,-42.3,.52,.58)
 # The river starts underneath the turn and is still audible at the fish stall.
 bridge(14,.64,1.24,146.22,-41,.27,.28)
 draw(dx,[(148.38,0),(149.02,-3.4),(149.35,-7.5),(149.79,-4.5),(151.44,-2.6),(154.77,0)])
 bridge(17,18.29,19.47,148.64,-39.5,.23,.62)
 bridge(14,1.1,3.67,162.84,-43,.9,1.1,5600)
 bridge(17,.08,1.09,172.13,-45,.44,.46)
 bridge(18,3.1,4.35,177.77,-44.5,.47,.52)
 bridge(17,18.4,19.42,201.07,-46,.38,.51,6100)
 bridge(18,9.32,9.93,201.13,-36,.09,.19,5800)
 # Smooth the change from the distant quay to rushing footsteps.
 draw(dx,[(216.3,0),(217.1,-2.5),(217.41,-3.8),(218.39,0)])
 bridge(13,.05,1.64,216.88,-46,.53,.58)
 z=dx+air+music;smooth(z,.016,.32)
 il,tp=loud(z);z*=amp(-16.9-il)
 peak=np.abs(z).max(axis=1);z*=uniform_filter1d(1/np.maximum(1,maximum_filter1d(peak,size=3751)/.73),1961)[:,None]
 for name,y in [('production',dx),('ambience',air),('score',music),('all',z)]:sf.write(out/(name+'.wav'),y,48000,subtype='PCM_24')
 meta=read(final/'mix.json')
 meta.update(edl=sha(out/'edit.json'),all=sha(out/'all.wav'),parent=sha(final/'mix.json'),mix_changes=notes,inputs={k:sha(final/k)for k in ['production.wav','ambience.wav','score.wav']})
 save(out/'mix.json',meta);print(loud(z),len(notes),flush=True)
if __name__=='__main__':mix()
