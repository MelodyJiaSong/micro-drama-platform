from cut import *
import bisect, textwrap, math, os
q=p/'ep03_cave140';q.mkdir(exist_ok=True)
b=p/'ep03_spring_ly45/_internal'
old=read(p/'s38_review_v1/preview.json')['items']
def board(k):
 if k<6:return Path(old[k-1]['image'])
 if k<100:return w/f's38_st{k-10}.jpg'
 return b/f's{k//100}_st{k%100:02}.png'
def clock(v):
 t=round(v*100);return f'{t//360000}:{t//6000%60:02}:{t//100%60:02}.{t%100:02}'
def line(start,end,text,x,y,size,color='F3F1E7',align=7):
 if text:ass.append('Dialogue: 0,'+clock(start)+','+clock(end)+r',Base,,0,0,0,,{\an'+str(align)+r'\pos('+str(x)+','+str(y)+r')\fs'+str(size)+r'\c&H'+color[4:]+color[2:4]+color[:2]+r'&}'+text)
poses={14.144:(14.18,176,100,254,80),14.244:(14.29,176,100,254,80),16.8:(17.10,208,118,216,146),17.975:(18.8,384,216,32,30),22.45:(18.8,384,216,32,30),29.76:(29.9,320,180,94,60),30.56:(31.2,272,154,110,94),38.4:(31.2,272,154,110,94),92:(93.4,320,180,198,30)}
def pose(t):
 t0,x,y,l,h=poses[t]
 out=w/f'poseWide{t0}.jpg'
 if not out.exists():sp.run(['ffmpeg','-v','error','-ss',str(t0),'-i',g/'G040/r01/route.mp4','-vf',f'crop={x}:{y}:{l}:{h},scale=960:540:flags=neighbor','-frames:v','1','-q:v','1',out],check=True)
 return out
items=[];chapters=[];source=[];overall=0
for n in (38,39,40):
 dr=g/f'G0{n}/r01';ev=read(dr/'evidence.json');v=dr/'route.mp4';assert sha(v)==ev['sha256'][v.name]
 total=round((ev['take']['end']-ev['take']['start'])/40)/25
 pages=ev['pages'];ts=[(a['t0']-ev['take']['start'])/1000 for a in pages]
 name={38:'一股力量',39:'隔树求丹',40:'你和我一样'}[n];chapters.append(dict(id=f's{n}',title=f'S{n} · {name}',t=overall))
 rows=[]
 def add(t,k,action,txt='',speaker=''):
  rows.append([t,k,action,txt,speaker])
 def page(j,k,a,s):
  add(ts[j-1],k,a,pages[j-1]['text'],s)
 if n==38:
  add(0,1,'沿石柱过水，转向有栏杆的石桥')
  add(3.6,12,'他在桥边停步，低头看石面')
  page(1,14,'从逍遥眼前看清石上四字','李逍遥')
  add(9.77,3801,'穿过桥头，进桃林')
  actions=['沿石岸向上走，先在树下停住','折到水边，搜第二棵树','向东北绕过池角，摘第一颗鼠儿果','绕到北侧，俯身辨草','穿过小径，走向下一棵树','转向东侧树丛','顺池边下行，停在枝下','绕过水湾，搜最后一棵树','他被弹回桥外，脚下踉跄','站住，回望刚才挡住他的桥','折回南边，绕到池畔','沿小池外缘下行','在相邻树下再找一次','到南端折返，沿水寻找出路']
  count=0
  for j,(k,a) in enumerate(zip([1,3805,1,3802,1,3805,1,3805,3803,3804,1,3805,1,3805],actions),2):
   if j not in [10,11]:count+=1;a=f'采集 {count:02}  ·  '+a
   page(j,k,a,'李逍遥' if j==11 else '实机提示')
  add(56,3805,'他绕向两座石像守着的桥')
  add(61.6,1,'向桥上迈步，路就在眼前')
 if n==39:
  add(0,3806,'绕过池边，树桩上有一件蓝衫')
  actions=['先见衣物，停住脚步','视线从树桩移向水面','他猜自己遇上了仙女','念头一转，目光落回树桩','少女听见动静','她发现树桩空了','逍遥拿着蓝衫出声','少女隔着树追问','他以归还衣物为条件求药','她说出仙丹的来历，拒绝给药','逍遥继续要挟','她答应给药，要他先归还衣物','他没料到她答应得这么快','少女喝止他','逍遥急忙转开脸','她从五丈改口到十丈','再叮嘱一遍','把蓝衫放下，他仍惦记着仙丹','到了远处才开口','等不到回答，又喊了一声']
  for j,(k,a) in enumerate(zip([3807,3806,3814,3807,3812,3909,3816,3902,3816,3904,3907,3906,3814,3813,3907,3906,3904,3901,3910,3909],actions),1):
   page(j,k,a,'少女' if j in [5,6,8,10,12,14,16,17] else '李逍遥')
  add(10.116,3808,'视线越过树丛，水上飘着花瓣')
  add(14.3,3811,'隔水看见一张陌生的脸')
  add(25.964,3816,'取走外衫，退回树旁')
  add(32.5,3909,'树桩上已经空了')
  add(88.9,3908,'背过身，走到远处')
 if n==40:
  add(0,3911,'他沿原路回来，先往树后找')
  page(1,3909,'人和衣物都不见了','李逍遥')
  hits=[e['ms']/1000 for e in ev['events']if e['op']=='sfx' and e['a']==107]
  assert len(hits)==8
  for j,(t,k,a) in enumerate(zip(hits,[4001,4003,4004,4005,4005,4006,4007,4001],['树桩旁骤然一亮','另一侧也落了雷','退路被截','第一声紧雷','相隔一瞬，再落一道','他弯腰护头','最后一响把他击倒','他刚站起，又挨了一道雷']),1):add(t,k,f'第{j}响  ·  '+a)
  add(10.052,4002,'抬眼找雷声的来处','怎么～突然打起雷了？！','李逍遥')
  add(15.05,4006,'他退向池边','哇…这！？','李逍遥')
  add(16.8,4008,'倒在地上，第一次求饶','雷公饶命啊！下次不敢了！','李逍遥')
  add(17.975,4010,'光圈亮起，少女现身','雷公饶命啊！下次不敢了！','李逍遥')
  add(20.175,4011,'她气得说不下去','你…你好不要脸！怎么可以…可以…。','少女')
  add(22.45,4010,'她追问来意','你到底是谁？你为何来此？','少女')
  for j,(k,a) in enumerate(zip([4009,4010,4011,4012,4012,4014,4013,4012,4015,4016,4015,4016,4017,4018],['站起身，认定她是仙女','这次他跪下，改向少女求饶','她要他从实招来','他先拿好话求饶','说出婶婶病危','他愿以命换药','她听到「亲人」，语气变了','说起上岛求药的缘由','她追问婶婶对他好不好','他答得毫不迟疑','她问起他的爹娘','逍遥说起身世','她听出了自己的身世','少女终于肯带他去拿药']),3):
   page(j,k,a,'少女' if j in [5,9,11,13,15,16] else '李逍遥')
  add(92,4017,'两人靠近，先后转身')
  add(95.7,4018,'她带他走向桥头')
 rows.sort();ass=['''[Script Info]
ScriptType: v4.00+
PlayResX: 1440
PlayResY: 810
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Base,Microsoft YaHei,40,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text''']
 line(0,total,'仙剑奇侠传   /   仙灵岛      ·      '+name,48,34,37)
 line(0,total,'实机原声    /    '+('原文与分镜' if n==39 else '左  实机      右  分镜'),1392,42,26,'A9C3BB',9)
 listing=['ffconcat version 1.0'];cache=w/'uniform';cache.mkdir(exist_ok=True)
 for j,(t,k,a,txt,speaker)in enumerate(rows):
  end=rows[j+1][0] if j+1<len(rows) else total
  exact=n==40 and t in poses
  file=pose(t) if exact else board(k);assert file.is_file()
  out=cache/(file.name if exact else f'{k}.jpg')
  if not out.exists():
   vf="crop=iw:ih*0.79:0:0," if not exact and k in [3908,4009,3907,3910,3814,3802] else ""
   sp.run(['ffmpeg','-loglevel','error','-y','-i',file,'-vf',vf+'scale=960:540:force_original_aspect_ratio=increase,crop=960:540,setsar=1','-pix_fmt','yuvj420p','-q:v','2','-frames:v','1',out],check=True)
  listing += ["file '"+out.resolve().as_posix()+"'",f'duration {end-t:.4f}']
  label=f'S{n}   /   {j+1:02d}';start=round(t*25)/25;stop=round(end*25)/25
  line(start,stop,label,48,573,31,'DDB780');line(start,stop,a,255,566,40)
  if exact:line(start,stop,'实机动作局部',768,100,24,'EFCF96')
  if n==38 and 12.14<=t:
   locs=read(w.parent/'lotus2/spring.json')[1:14]
   pts=[(835+round((x['after'][0]-544)*.445),182+round((x['after'][1]-176)*.214)) for x in locs]
   idx=bisect.bisect_right([x for a1,x in enumerate(ts) if a1 not in (0,10)],t)-1
   def geom(data,c,alpha='00'):
    ass.append('Dialogue: 0,'+clock(start)+','+clock(stop)+r',Base,,0,0,0,,{\an7\pos(0,0)\p1\c&H'+c+r'&\alpha&H'+alpha+'&}'+data)
   if k in [1,3805]:
    geom('m 768 140 l 1408 140 1408 500 768 500','141109','5D')
    for h,(x,y) in enumerate(pts[:idx+1]):
     if h:
      xx,yy=pts[h-1]
      geom(f'm {xx-1} {yy-1} l {xx+2} {yy-1} {x+2} {y-1} {x-1} {y+2} {xx-1} {yy+2}','BCD5CC')
     size=7 if h==idx else 4
     geom(f'm {x-size} {y} l {x} {y-size} {x+size} {y} {x} {y+size}','73CAFF' if h==idx else 'F1EAE0')
    line(start,stop,'桃林   /   已到位置',790,152,22,'F0E7CC')
    line(start,stop,'桥口' if idx==8 else '第 '+str(idx+1 if idx<8 else idx)+' 处',1385,452,25,'FFD888',9)
  if txt:
   line(start,stop,speaker,48,663,32,'8ECCBC')
   line(start,stop,r'\N'.join(textwrap.wrap(txt,24)),255,649,45)
  items.append(dict(t=round(overall+start,3),end=round(overall+stop,3),title=f'S{n} · st{j+1} · '+a,chapter=f's{n}',shot=f'st{j+1}',key=f's{n}_st{j+1}',image=out.as_posix(),detail=a,note=f'实机 G0{n}  {t:.3f} 秒   '+speaker+('「'+txt+'」' if txt else ''),badge='实机对照',subtitle=txt,referenceUse='preview-only'))
  source.append(dict(scene=n,ms=round(t*1000),action=a,board=file.as_posix(),line=txt))
 listing.append(listing[-2]);(w/f'{n}.txt').write_text('\n'.join(listing),'utf8');(w/f'{n}.ass').write_text('\n'.join(ass),'utf8')
 if n==39:
  fx='[1:v]fps=25,scale=800:450,pad=1440:810:320:94:color=0x0E1B1C[bg]'
 else:
  fx='[0:v]fps=25,scale=704:440:flags=neighbor,pad=1440:810:32:100:color=0x0E1B1C[base];[1:v]fps=25,scale=640:360[panel];[base][panel]overlay=768:140[bg]'
 fx+=';[bg]drawbox=x=48:y=630:w=1344:h=1:c=0x425655:t=fill,ass='+str(n)+'.ass[v]'
 dest=w/('wide40.mp4' if n==40 else f'timed{n}.mp4')
 cmd=['ffmpeg','-loglevel','error','-y','-i',v.resolve(),'-safe','0','-i',f'{n}.txt','-filter_complex',fx,'-map','[v]','-map','0:a:0','-t',str(total),'-c:v','libx264','-threads','6','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-b:a','224k',dest.resolve()]
 if not dest.exists():sp.run(cmd,cwd=w,check=True)
 overall=round(overall+total,3)
 print(n,len(rows),total,flush=True)
vid=q/'scene140.mp4'
(w/'join.txt').write_text(''.join(f"file 'timed{j}.mp4'\n"for j in (38,39,40)).replace('timed40','wide40'),'utf8')
sp.run(['ffmpeg','-v','error','-y','-f','concat','-i',w/'join.txt',*[a for j in (38,39,40) for a in ['-i',g/f'G0{j}/r01/route.mp4']],'-filter_complex','[1:a]atrim=end=92.84,asetpts=PTS-STARTPTS[a];[2:a]apad,atrim=end=100.52,asetpts=PTS-STARTPTS[b];[3:a]atrim=end=99.04,asetpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=0:a=1[aout]','-map','0:v:0','-map','[aout]','-c:v','copy','-bsf:v','setts=pts=PTS-STARTPTS:dts=DTS-STARTPTS','-c:a','aac','-ar','48000','-b:a','224k','-movflags','+faststart',vid],check=True)
dump(w/'conform.json',source)
export(q,'桃林初遇 · 从读碑到带路','实机对照稿 140 · 原录音乐与音效 · 对白看原文，未配音',items,chapters,vid)

