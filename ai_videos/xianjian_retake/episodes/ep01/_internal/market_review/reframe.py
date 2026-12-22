from plan5 import *
import plan5,mix5,copy
def rerender():
 original=b/'prior_read';original.mkdir(exist_ok=True)
 for f in [b/'review.json',b/'asr.json',b/'mix.json',b/'voices.json',dest/'s7-s16.json']:
  if f.is_file()and not(original/f.name).exists():shutil.copy2(f,original/f.name)
 adds[12,1]+=54;adds[14,7]=48
 cutaways[12,1]=[(1.13,snapshot(8,7)),(3.19,scenery(60)),(5.18,snapshot(12,1))]
 cutaways[14,7]=[(2.35,scenery(48))]
 notes[11,6]='秀兰把自己的礼物藏在背后，说好晚些再来拿。姐姐的甜粥是另一件事。'
 notes[11,7]='逍遥停步回头应下，答应忙完再来，今天还没拿到秀兰的礼物。'
 notes[12,1]='药柜、候诊的老人，让逍遥想起井边的两句话。要是连大夫都治不好，岛上的仙丹真有用？他停下来想问个究竟。'
 notes[12,5]='被大夫当成了病人。逍遥摆出笑脸说没事，终究没问仙丹，空手走了。'
 notes[14,7]='逍遥没有买鱼。想起婶婶让他再问问船家，他越过河边的摊子望向码头。'
 notes[15,1]='沿着摊位去找船家，隔壁肉案的张大叔叫住逍遥。'
 notes[16,9]='逍遥终于抬头说完“我也会去”。镜头越过他，落到接下来要去打听虾货的码头，水路从那里通向仙灵岛。'
 build()
 q=read(dest/'s7-s16.json');vv=read(b/'voices.json')
 def place_line(n,k,src,tt,start,end,words,who,echo=False):
  z=next(x for x in q['items']if x['chapter']=='s'+str(n)and x['shot']=='st'+str(k))
  v=copy.deepcopy(next(u for u in vv if u['id']==src));l=z['t']+tt;r=l+end-start
  assert z['t']<=l<r<=z['end'],(l,r,z['end'])
  q['cues'].append(dict(t=round(l,4),end=round(r,4),who=who,text=words,chapter=z['chapter'],shot=z['shot']))
  v.update(text=words,at=l-start,begin=start,end=end,speaker=who,echo=echo,trimmed=True,origin=src,id='s%d_%02d_%s'%(n,k,src))
  vv.append(v)
 place_line(11,7,'s13_04',.35,.235,.663,'好呀。','李逍遥')
 place_line(12,1,'s8_05',.98,9.968,11.775,'所有大夫都说没得医了。','旺财嫂（回想）',True)
 place_line(12,1,'s8_07',3.05,6.17,8.456,'岛上的仙女给他一颗仙丹。','旺财嫂（回想）',True)
 place_line(12,5,'s7_06',.31,.272,.987,'没事。','李逍遥')
 place_line(14,7,'s7_02',.52,7.339,9.44,'就向打渔的船家们问看看。','李大娘（回想）',True)
 vv.sort(key=lambda v:v['at']+v['begin']);q['cues'].sort(key=lambda v:v['t'])
 for i in q['items']:
  i['subtitle']='　'.join(v['who']+'：'+v['text']for v in q['cues']if v['chapter']==i['chapter']and v['shot']==i['shot'])
  if i['chapter']=='s12'and i['shot']=='st5':i['title']='st5 · 没事'
  if i['chapter']=='s14'and i['shot']=='st7':i['title']='st7 · 再问船家'
  if i['chapter']=='s11'and i['shot']=='st7':i['title']='st7 · 说好等会儿来'
 save(b/'voices.json',vv);save(dest/'s7-s16.json',q)
 for n in ns:
  path=dest/('s%d.json'%n);s=section(q,n,n);x=read(path)
  x.update({k:s[k]for k in ['cues','items','duration','chapters']});save(path,x)
 print('revised',len(vv),q['duration'],sum(len(i['frames'])for i in q['items']),flush=True)
 mix5.start()
if __name__=='__main__':rerender()
