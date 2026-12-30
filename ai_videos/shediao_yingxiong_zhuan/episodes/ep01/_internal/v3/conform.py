"""只在 ep01 第三版建立剪辑时轴。制片人员的参考说明不会烧进画面。"""
from edition import *
from math import ceil,floor
names={'1':'张十五','2':'郭啸天','3':'杨铁心','4':'曲三','5':'李萍','6':'包惜弱','7':'丘处机','8':'颜烈','9':'段天德','x':'军士','y':'店伴'}
def visible(c,sid):
 if c=='8':
  if sid<'d04':return '黑衣青年'
  if sid<'e33':return '白帽公子'
 if c=='7' and sid<'b28':return '道人'
 if c=='9' and sid<'d05':return '军官'
 if c=='x':return ('黑衣人' if sid.startswith(('c','e'))else '侍卫' if sid.startswith('a') else '军士')
 return names[c]
def speaker(c):return {'x':10,'y':14}.get(c,int(c) if str(c).isdigit()else 0)
def split_text(t):
 if len(t)<=18:return [t]
 b=[j for j in range(5,len(t)-4)if t[j-1]in'。！？，……、'and t[j]not in'。，？！…、']
 pos=min(b or list(range(6,len(t)-5)),key=lambda k:abs(k-len(t)*.5)+(0 if t[k-1]in'。？！'else .7))
 return split_text(t[:pos])+split_text(t[pos:])
def tt(n,srt=False):
 scale=1000 if srt else 100;x=round(n*scale/24)
 return ('%02d:%02d:%02d,%03d' if srt else '%d:%02d:%02d.%02d')%(x//(scale*3600),x//(60*scale)%60,x//scale%60,x%scale)
def pace(txt,who,sid):
 normal=4.9 if who in '172' else 5.1
 if sid[0]=='d'and int(sid[1:3])>=11:normal=5.95
 if sid[0]=='e'and int(sid[1:3])>24:normal=4.52
 import unicodedata
 n=sum(unicodedata.category(c)=='Lo'for c in txt)
 return max(21,ceil(24*(n/normal+.11*txt.count('，')+.19*txt.count('……')+.09*(txt.count('。')+txt.count('？')))))
def generate():
 seq=script();subs=[];cues=[];t=0
 header=(I/'board.ass').read_text('utf-8-sig').split('Dialogue:')[0]
 header=header.replace('Microsoft YaHei,64','Microsoft YaHei,39').replace('Microsoft YaHei,30','Microsoft YaHei,23').replace('1,3,2,2,40,40,44','1,2,1,2,40,40,41').replace('1,2,1,2,40,40,121','1,1.1,1,2,40,40,91').replace('KaiTi,98','KaiTi,86')
 events=[header]
 def overlay(a,b,style,txt):
  events.append(f'Dialogue: 0,{tt(a)},{tt(b)},{style},,0,0,0,,{txt}\n')
 anchors=dict(a10='曲三酒店',a27='三更　村西七里',b01='入冬　牛家村',c27='杨家后院',c39='次日清早',d01='数月后　春夜',d04='当夜稍早　临安城外',d09='牛家村　午夜',e01='黎明前　村外岔路',e10='左岔路　林中',e18='岔口　老柳树下',e12='回到老柳树',e19='官道上',e23='当日傍晚　村外民宅',e25='次日清晨',f01='次晨',f03='长安镇',f08='次日　官道',f14='嘉兴　秀水客栈')
 pages=['# 第一集　风雪惊变','', '## 第三版分场','', '从江边说书到嘉兴客栈。每场按播放顺序列出入点和人物。方括号是剪辑定位号，人物称谓随观众此时掌握的信息变化。','']
 for r in seq:
  sid=r['sid'];lines=r['cues'];idx=r['n']
  def lookup():
   for k in r['cast']:
    if k in '123456789xy':return speaker(k)
   return 0
  r.update(speaker='、'.join(visible(c,sid)for c,x in lines),who=speaker(lines[0][0])if lines else 0,lead=lookup(),text=' / '.join(x for c,x in lines))
  leadin=4 if lines else 0;tail=4 if lines else 0;gap=3
  if sid in ('d37','e04','e27','e29','f18','e35','e36','c23','c38','d07','a04'):leadin=9;tail=10
  if r['base']<=2.6:leadin=2;tail=2
  dur=[pace(x,c,sid)for c,x in lines]
  minimum=sum(dur)+max(0,len(dur)-1)*gap+leadin+tail
  frames=max(int(round(24*r['base'])),minimum)
  if sid in ('a01','f20'):frames=max(94,frames)
  extra=frames-minimum
  if lines:leadin+=min(9,int(extra*.18))
  r.update(frame=t,start=t/24,frames=frames,duration=frames/24)
  if sid=='a01':
   overlay(t,t+frames-2,'Book',r'{\fad(550,350)}射雕英雄传')
   overlay(t+5,t+frames-2,'Scene',r'{\fad(500,220)}第一集　风雪惊变')
  if sid=='a02':anchors[sid]='南宋　临安府 · 牛家村'
  if sid in anchors:overlay(t+1,t+min(frames,72),'Scene',r'{\fad(190,180)}'+anchors[sid])
  if r['id']=='st1':pages.extend(['','## '+tt(t)[2:7]+'　'+r['heading'],'',r['location']+' · '+r['time'],''])
  pages.append('**['+sid+'] '+r['title']+'**　'+('　'.join(f'{visible(c,sid)}「{x}」'for c,x in lines) if lines else '无对白')+'  ')
  cursor=t+leadin;T=t+frames-tail
  for j,((c,txt),length) in enumerate(zip(lines,dur)):
   role=visible(c,sid);chunk=split_text(txt)
   end=cursor+length+round(max(0,extra-(leadin-4))*length/sum(dur)) if j+1<len(lines)else T
   end=min(T,end)
   r0=dict(id=sid+'_'+str(j+1),who=speaker(c),voice=c,take=names[c],speaker=role,sid=sid,words=txt,enter=cursor,exit=end)
   assert end>cursor and end<=t+frames
   cues.append(r0);sub_start=cursor
   for n,x in enumerate(chunk):
    sub_end=end if n+1==len(chunk) else cursor+round((end-cursor)*sum(len(y)for y in chunk[:n+1])/len(txt))
    v=x.rstrip('，。')
    if len(v)==1 and x.endswith('。'):v=x
    assert sub_end>sub_start+7,(sid,v,sub_start,sub_end)
    overlay(sub_start,sub_end,'Name',role)
    overlay(sub_start,sub_end,'Speak',v)
    subs.append(str(len(subs)+1)+'\n'+tt(sub_start,1)+' --> '+tt(sub_end,1)+'\n'+role+'　'+v+'\n')
    sub_start=sub_end
   cursor=end+gap
  t+=frames
 write(V/'dialogue.ass',''.join(events));write(V/'dialogue.srt','\n'.join(subs));write(E/'第三版分场.md','\n'.join(pages)+'\n')
 dump(V/'edit.json',seq);dump(V/'voices.json',cues)
 print(len(seq),t,t/24,len(cues),'lines',len(subs),'subs',len(set(r['scene']for r in seq)),'scenes',max(r['duration']for r in seq))
if __name__=='__main__':generate()
