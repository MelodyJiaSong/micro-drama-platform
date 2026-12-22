from ingest7 import *
from scipy.interpolate import interp1d
def hz(t):return re.sub('[^一-鿿]','',t.replace('25','二十五').replace('50','五十').replace('12','十二').replace('3','三').replace('2','二').replace('1','一'))
def words(k):
 r=read(cut/(k+'_words.json'));assert sha(file(k))==r['sha']
 return r['words']
def spans7(k):return [i for i in book['items']if i['chapter']==keyn(k) and i['shot']in spans[k]['shots']]
def times(k):
 sp=spans[k];cues=cuein(k);ws=words(k)
 t0=sp['start'];t1=sp['end'];maxdur=read(cut/(k+'.json'))['seconds']
 if k=='ep1_s12_g1':cues=[cues[0],cues[2],cues[3],dict(cues[1],shot='st5'),cues[4]]
 if k=='ep1_s15_g1':cues=[cues[0],cues[2],cues[3]]
 target='';src=[];ref=''
 for i in cues:target+=hz(i['text'])
 for w in ws:
  g=hz(w['text']);src.extend([w]*len(g));ref+=g
 d=SequenceMatcher(None,target,ref,autojunk=False);align={}
 for i,j,n in d.get_matching_blocks():align.update({i+h:j+h for h in range(n)})
 idx=0;fixed=[];origin=0
 manual=read(cut/'notes.json').get(k,{})if(cut/'notes.json').exists()else{}
 for ic,c in enumerate(cues):
  msg=hz(c['text']);a=idx;idx+=len(msg);ids=[align[j]for j in range(a,idx)if j in align]
  if ids:
   s=src[ids[0]]['start'];e=src[ids[-1]]['end']
   if a not in align and (a==0 or a-1 not in align or align[a-1]<ids[0]-1)and ids[0]>0:s=max(src[ids[0]-1]['start'],s-.24)
   if idx-1 not in align and (idx not in align or align[idx]>ids[-1]+1)and ids[-1]+1<len(src):e=min(src[ids[-1]+1]['end'],e+.24)
  else:s=(c['t']-t0)/(t1-t0)*maxdur;e=(c['end']-t0)/(t1-t0)*maxdur
  c=dict(c);ratio=len(ids)/max(1,len(msg));custom=manual.get('cues',{}).get(str(ic))
  if custom:
   s,e=custom[:2]
   if len(custom)>2:c['text']=custom[2]
  s=max(0,s);e=min(e,maxdur)
  fixed.append(dict(**c,a=s,b=e,ratio=round(ratio,3),heard=ref[ids[0]:ids[-1]+1]if ids else'',id=ic))
 return fixed
def edges(k):
 cues=times(k);info=read(cut/(k+'.json'));maxdur=info['seconds']
 option=read(cut/'notes.json').get(k,{})if(cut/'notes.json').exists()else{}
 start,end=option.get('trim',[round(min(.22,max(0,cues[0]['a']-.23))*24),round((maxdur-min(.64,max(0,maxdur-cues[-1]['b']-.58)))*24)])
 return start,end
if __name__=='__main__':
 for k in keys:
  if not (cut/(k+'_words.json')).exists():continue
  a0,b0=edges(k);fixed=times(k)
  print(k[4:],a0,b0,'of',spans[k]['seconds']*24,' '.join('%s/%s'%(c['a'],c['b'])for c in fixed))
  for c in fixed:
   if c['ratio']<.91:print(' ',c['id'],c['text'],c['heard'])
  for c,n in zip(fixed,fixed[1:]):
   if c['b']>n['a']+.12:print('overlap',c['id'],n['id'])
  if fixed[0]['a']<a0/24 or fixed[-1]['b']>b0/24:print('trim')

