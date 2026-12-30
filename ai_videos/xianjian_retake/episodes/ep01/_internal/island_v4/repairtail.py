from scout import *
f=I/'renderjoined.py'
s=f.read_text('utf8')
s=s.replace(",(85,5,(1.19,.64,.42),'水面没有动静')","")
s=s.replace(' # Patch stream',""" # Recut the whole water passage so no dissolve can bring a broken guardian back.
 boundary=len(spans)
 clean={85:(R/ori[41]['path'],(1.56,.87,.96),'水面没有动静'),
 86:(R/ori[39]['path'],(1.41,.14,.94),'等水落下'),
 88:(st[9],(1.34,.24,.96),'来时那两片叶子'),
 92:(mist('fork'),(1.90,.39,.90),'盯着水里的倒影'),
 96:(st[7],(1.32,.02,.14),'他退后了几步'),
 97:(R/ori[45]['path'],(1.55,.51,.53),'远望阵心'),
 98:(R/ori[45]['path'],(2.11,.39,.51),'最先经过的圆台'),
 100:(st[0],(1.53,.12,.98),'倒换回去'),
 101:(R/ori[47]['path'],(1.55,.12,.86),'叶子将他带回原地'),
 102:(R/ori[41]['path'],(2.3,.65,.76),'让第一片叶子过去'),
 103:(R/ori[48]['path'],(1.39,.17,.98),'等到第二片')}
 start=patch.t
 low=mid['edits'][84]['t'];high=mid['edits'][104]['end']
 for j in range(85,106):
  z=mid['edits'][j-1];file,crop,title=clean.get(j,(R/z['path'],z['crop'],z['title']))
  base=patch.t
  patch.chapter('fix'+str(j),title)
  patch.add(title,file,z['end']-z['t'],crop=crop,blend=0 if j==85 else z['blend'])
  spans.append(dict(offset=round(base*24),at=round(z['t']*24),frames=patch.n-round(base*24),i=j,src=rel(file),sha=sha(file),crop=crop,title=title))
 for q,q1,line in mid['subs']:
  if low<=q<high:patch.cue(start+q-low,q1-q,line)
 assert abs(patch.t-start-high+low)<.02
 # Patch stream""")
s=s.replace(' for j,x in enumerate(spans):',""" streams=spans[:boundary]+[dict(spans[boundary],frames=round((high-low)*24))]
 for j,x in enumerate(streams):""")
assert 'boundary=' in s and 'streams='in s
f.write_text(s,'utf8')
