from scout import *
import bisect
from score3 import wav,sr,edge,gain,np,sf
d=I/'lotus2';z=rd(d/'alt.json');origin=z[0]['start']
holds=[(21.,2.5),(49.46,1.75),(62.77,2.5),(92.88,1.9),(107.56,2.),(137.14,3.5),(165.32,2.2),(183.81,2.),(210.85,2),(221.84,2.2),(225.65,2.5),(313.91,2.2)]
fps=24
def at(t):return round((t+sum(d for a,d in holds if t>a))*fps)
stops=[at(t)for t,x in holds]
def inverse(n):return (n-sum(min(round(fps*d),max(0,n-i))for i,(t,d)in zip(stops,holds)))/fps
duration=at(314.2)/fps
raw="""0|一  赶路|沿岸一镜。远处有石像，脚下的堤却先断了。
5|第一脚|他用靴尖压叶边，水漫上来。脚刚收，叶子已往外滑。
10.5|追不上|想纵身跳过去。看一眼深水，改成等两片厚叶擦身再换脚。
16.2|站稳|长堤就在前面。右手收剑，落到石台才卸下布包里的锤。
20.3|第一尊|第一记敲下。他扭头看水面，等一条近路。
23.4|二  走直线|水纹平了，路没来。他盯着下一个石台，挑离它最近的叶子。
30.75|被带走|侧跟。身子朝着石像，脚下的叶子却把人送向另一排石柱。
37.4|三个岔口|俯拍。三片褐叶挤在一起，他追着眼前的台基换乘。
43.8|近在眼前|石像隔水露出来。看得见，靠不过去。
48.6|雪莲子|他摘下一颗雪莲子，想起病床上的婶婶，拿布角裹好。
51.4|认错了路|他认准去时那根独柱。镜头不切，看它慢慢退到背后。
56.3|怎么又是这里|远处又有一朵莲蓬。他探手去摘。
61.35|空的|指腹摸到空壳。他从衣襟摸出刚才那颗莲子，愣住了。
64|三  换一种走法|“这不又绕回来了？” 他抬脚想追，忍住了。
70|先别动|低机位盯着水线。看的是脚下这片叶子最终停在哪根柱边。
76|等一趟|迎面来了另一片。先让离石像更近的那片过去。
81|从背面走|他改走反方向，从背面绕上长堤。原来同一座石台有两头。
88.7|第二尊|终于踩上干石。第二记敲下，水声沿着窄堤传回来。
95.35|趁势|沿刚才的水路倒乘。脚下的叶子把他送到了另一条堤边。
102.4|第三尊|他先看一眼回程的落脚点，才砸下第三锤。这一次没再等。
110|四  还有一半|他默数三下，松开的手又握住锤柄。天色更暗了。
117.2|分岔|高机位跟到石柱夹出的窄口。石道挡住去路。
124.7|白影|柱后露出一截浅色的衣摆。他以为又找到了阵眼。
132.8|观音像|锤举到一半停住。推近刻字。“苦海无涯，回头是岸。”
137.5|回头|往回就是码头。手下意识捏住衣里的莲子。他朝岸看了一会儿。
144.4|没说出口|他把锤换到另一只手，擦干掌心，再次看向来时的水面。
151|五  反着找|这回他不找下一尊。先看哪片叶子能带自己回到这条岔道。
157.6|绕过柱墙|横移。石柱一根根退出前景，另一整块台地终于露出来。
164.1|第四尊|第四下落锤。给他半拍喘息，声音里留一道短促的金属颤音。
168.5|对岸|背靠石台看回去，隔水还有一尊。两台之间没有桥。
175.3|倒乘|他等到叶子靠拢才前脚换重心，后脚跟着离开。
182.1|第五尊|第五记。余震传到手腕，他差点把锤掉进水里。
186.3|六  只剩一个|拇指探过锤头的细纹。他把手往上挪了一寸，握住木柄。
193.3|找最后一条堤|狭窄水道，两边的叶子往不同方向走。他记住那排弯柱。
200|绕到另一侧|过肩。叶丛里有纸角。背后是那座还没上去过的小平台。
208|五张灵符|他取出五张灵符，包进内袋。锤仍在手里。
212|停一停|眼前只剩一尊。他没急着动手，回头记住返程要经过的两片褐叶。
218.8|第六尊|近看手腕收紧，锤子落下。这次的脆响和前五次不同。
223|断了|锤头落地。他看向空了的手，又看向脚下。石台尽头仍然是水。
226.1|七  路呢|留出沉默。他走到堤头又折回来。风还在吹。
232.3|把锤留在身后|他不再找第七座。沿刚记住的两片叶子倒换回去。
240|空平台|回到先前来过的柱墙。用相同机位，给观众先认出来。
248|慌了|切脚步。他走快几步，差点踏空。这一刻他想的还是家里那张床。
255.6|回头是岸|“回头……” 他回过身，沿视线重新看一遍走过的路。
263|不是回家|他把莲子放回衣里。后退几步，让石柱间原来被挡住的水面露出来。
271|认柱子|高处长镜。先找成排的白柱，再从白柱退回到三片褐叶相接的地方。
280|八  走回去|他踏回第一趟经过的水道。给足时间让人看清这是原路。
287.7|数错的是方向|叶子把他送回岔路。他没再盯着最后一座空台。
295|不抢那一步|第一片擦身过去。他站定，等第二片把他送向阵心。
301.6|水里有路|贴水面看石柱倒影。镜头抬起，回到他刚进阵时瞥过的圆台。
308|到了|脚从软叶踩回石面。先让观众看见那道石路，他才沿着路抬眼。
312.15|走|他没有欢呼，只把包带勒紧，往里跑。切在脚离开圆台的一刻。"""
beats=[(float(a),s,x)for a,s,x in (r.split('|')for r in raw.splitlines())]
chapters=[];items=[]
dest=E/'previews/ep04_lotus_path';dest.mkdir(exist_ok=True)
out=dest/'_internal';out.mkdir(exist_ok=True)
title='荷叶阵 · 回头是岸'
for ix,(t,name,desc)in enumerate(beats):
 a=at(t)/24;b=at(beats[ix+1][0])/24 if ix+1<len(beats)else duration
 if '  'in name:chapters.append(dict(id='m%02d'%(len(chapters)+1),title=name,t=a))
 key='lotus_%02d'%(ix+1)
 items.append(dict(shot=key,title=name,chapter=chapters[-1]['id'],t=a,end=b,note=desc,detail=desc,image=rel(out/(key+'.png')),badge='%.1f 秒'%(b-a)))
def encode():
 sys.path.insert(0,str(R/'Pal98/_capture'));from frames import Frames
 os.chdir(R)
 f=Frames(d/'alt')
 for m in items:
  src=inverse(round(12*(m['t']+m['end'])))
  f.still(f.at(origin+int(src*1000))).save(m['image'])
 f.close();f=Frames(d/'alt')
 lines=[]
 def ts(x):
  k=round(x*100);return '%d:%02d:%02d.%02d'%(k//360000,k//6000%60,k//100%60,k%100)
 for i,m in enumerate(items):
  chap=next(x for x in chapters if x['id']==m['chapter'])
  header=chap['title'].replace('  ','   ')+'      /      '+m['title'] if m['title']!=chap['title']else chap['title']
  lines.append(f"Dialogue: 0,{ts(m['t'])},{ts(m['end'])},Heading,,0,0,0,,{header}")
  lines.append(f"Dialogue: 0,{ts(m['t'])},{ts(m['end'])},Main,,0,0,0,,{m['detail']}")
 header="""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Microsoft YaHei,28,&H00F3F9F9,&H00FFFFFF,&H200E0C09,&H83000000,0,0,0,0,100,100,1,0,1,1,0,2,36,36,21,1
Style: Heading,Microsoft YaHei,27,&H00B0DCC0,&H00FFFFFF,&H200E0C09,&H83000000,0,0,0,0,100,100,2,0,1,1,0,8,20,20,9,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
 (d/'script.ass').write_text(header+'\n'.join(lines),'utf-8-sig')
 p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s','320x200','-framerate','24','-i','pipe:0','-vf','scale=960:600:flags=neighbor,pad=1280:720:160:46:0x0B191F,subtitles=script.ass,format=yuv420p','-c:v','libx264','-threads','6','-crf','15','-g','48','-preset','veryfast','game.mp4'],stdin=subprocess.PIPE,cwd=d)
 for n in range(round(duration*24)):
  fr=f.at(round(origin+1000*inverse(n)))
  p.stdin.write(f.frame(fr).tobytes())
 p.stdin.close();assert p.wait()==0;f.close()
def soundtrack():
 y=np.zeros((round(duration*sr),2),'f');root=D/'_internal/music'
 marks=[0,at(64)/24,at(132.8)/24,at(186.3)/24,at(226.1)/24,at(280)/24,duration]
 for j,(a,b)in enumerate(zip(marks,marks[1:])):
  i=int(max(0,a-1.35)*sr);k=int(min(b+1.35,duration)*sr)
  track=['game','A','game','B','game','A'][j];p=root/('original/077.wav' if track=='game' else 'arrangements/077/'+track+'/music.wav')
  w=wav(p);start=min((j*9)*sr,max(0,len(w)-(k-i)))
  if len(w)<k-i:
   u=len(w);fade=min(sr*2,u//5)
   while len(w)<k-i:w=np.concatenate([w[:-fade],w[-fade:]*np.linspace(1,0,fade)[:,None]+w[:fade]*np.linspace(0,1,fade)[:,None],w[fade:]])
  wave=w[start:start+k-i].copy();y[i:k]+=edge(wave,2.3,2.9)*gain(wave,-20 if j!=4 else -24)
 sf.write(d/'study.wav',y/max(1.,np.max(abs(y))*1.2),sr,subtype='PCM_24')
if __name__=='__main__':
 if not 'mux' in sys.argv:encode()
 soundtrack();mov=dest/'lotus.mp4'
 subprocess.run(['ffmpeg','-y','-v','error','-i',d/'game.mp4','-i',d/'study.wav','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',mov],check=True)
 page=dict(title=title,part='ep04',version=2,lang='zh',video=rel(mov),sha256=sha(mov),duration=duration,chapters=chapters,items=items,tagline='独立一集 · 实机走位与影视分镜对照。上方是这次复玩的游戏实录，下方是拟拍动作与人物心思，尚未拍成真人镜头。',notes=[dict(title='这一次怎么走',items=['第二次实机探索经过同一朵莲蓬两次，第一次拿雪莲子，第二次只剩空壳。观音像有题字，不属于六座阵眼。','第六尊和锤一起碎。最后一段保留倒乘、找柱和回到阵心的过程。台词、失足、心境和认路方法是影视改编。','实机原画比例，关键画面延长供审读。配乐使用游戏 077 与媒体服务改编版。'])])
 wr(dest/'preview.json',page);wr(out/'route.json',dict(game=sha(R/'Pal98/_capture/pal_rec.exe'),runs=[sha(d/(k+'.json'))for k in ['quest','alt']],holds=holds,steps=z,story=beats))
 print(len(items),duration)
