from proof import *
Z=I/'spar5'
def mix():
 plan=rd(Z/'plan.json')
 subs=[(.63,3.08,'风是往那边吹的……叶子怎么倒着走？'),(3.53,5.08,'这是什么妖怪？'),(5.86,8.68,'完了，剑法还一招都没学呢！'),(11.69,13.64,'别慌，等它甩出藤……'),(14.89,15.69,'就是现在！')]
 sub=[(a,b,'（心声）'+s)for a,b,s in subs]
 old=rd(w/'preview.json')
 if not (Z/'earlier.json').exists():wr(Z/'earlier.json',old)
 out=w/'_internal';items=[];chs=[];files=[];foot=[]
 for k,v in plan.items():
  path=Z/(k+'.mp4');blend=Z/k/'island.blend';foot.append("file '"+path.name+"'")
  files.append(dict(video=rel(path),sha256=sha(path),blend=rel(blend),source=sha(blend),frames=v['frames']))
  id='s'+str(v['n']);chs.append(dict(id=id,title='小妖突然跃起'if id=='s32'else'风咒破防，双藤夹攻',t=v['offset']))
  for j,(title,a0,b0)in enumerate(zip(v['shots'],v['times'],v['times'][1:]+[v['frames']/24])):
   a0+=v['offset'];b0+=v['offset']
   frame={'扑面格挡':130,'迎扑斜劈':179,'架开藤尖':319,'近身削断':375,'反斩落地':426,'蹲身避左藤':338,'低头擦过':398}.get(title,round((a0+b0)*12))
   jpg=out/f'spar_{id}_{j:02d}.jpg';shutil.copy2(Z/k/'frames'/('s%04d.jpg'%(frame-round(v['offset']*24))),jpg)
   text=' '.join(s for a,b,s in sub if a<b0 and b>a0)
   items.append(dict(chapter=id,t=a0,end=b0,title=title,shot=jpg.stem,image=rel(jpg),badge='%.2f 秒'%(b0-a0),subtitle=text,note=title,detail=title))
 (Z/'concat.txt').write_text('\n'.join(foot),'utf8')
 y=np.zeros((512*B,2),'f');captions(Z,sub)
 def put(seg,t,level,attack=.012,tail=.09):
  pos=round(t*sr);portion=y[pos:pos+len(seg)];portion+=edge(seg.copy(),attack,tail)[:len(portion)]*gain(seg,level)
 put(score(70,'A',5.45,-26,3),0,-25,.22,.62)
 put(score(37,'B',15.8,-19,4.5),4.2,-21,.62,1.65)
 put(score(77,'game',3,-26),18.29,-25,.68,.31)
 s=[wav(raw(p))for p in ['32_g1','33_g1','33_g2']]
 events=[(0,4.4,6.8,.06,-30),(0,6.58,7.33,2.12,-25),(0,8.62,9.1,3.4,-22),(0,9.12,9.87,4.45,-23),(0,10.39,11.16,5.27,-15),(0,14,14.6,5.71,-24),(2,2.39,3.38,7.09,-15),(1,2.4,4.2,8.31,-27),(1,5.8,6.7,9.74,-23),(0,15.73,17.36,10.38,-18),(0,21.56,22.55,11.28,-23),(1,7.88,8.48,12.68,-22),(0,10.39,11.04,13.18,-16),(2,.23,.91,13.8,-20),(1,8.04,8.57,15.25,-22),(2,2.68,3.33,15.54,-16),(1,9.95,10.64,16.18,-20),(2,6.54,7.82,17.42,-15.7),(2,11.98,14.83,18.46,-28)]
 for i,start,end,t,level in events:put(s[i][round(start*sr):round(end*sr)],t,level)
 voiced=(X/'spar-parts.json').exists()
 if voiced:
  for i,(start,b,txt)in enumerate(subs):
   seg=wav(X/f'spar{i}.wav');assert len(seg)<(b-start+.15)*sr
   put(seg,start,-13)
 sf.write(Z/'mix.wav',y,sr,subtype='FLOAT')
 rec=dict(clips=files,monologue=subs,voiced=voiced,sound=events)
 wr(out/'sources.json',rec);mov=w/('spar_final_'+sha(out/'sources.json')[:10]+'.mp4')
 subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','concat.txt','-i','mix.wav','-vf','subtitles=words.ass','-af','loudnorm=I=-17:TP=-1.8:LRA=11,aresample=48000,apad,atrim=end_sample=1024000,asetpts=N/SR/TB','-c:v','libx264','-preset','veryfast','-threads','5','-g','24','-crf','15','-c:a','aac','-b:a','192k','-movflags','+faststart',mov],cwd=Z,check=True)
 publish(w,mov,'林中遇袭 · 实速剑战白模','ep03',items,chs,'21.33 秒 · '+('独白已配音'if voiced else'内心话暂用字幕')+'。小妖先扑，大妖再用风咒破防。普通长剑，未学剑法。',['第一扑用 7 帧，接触后手肘回收，后脚卸力。再扑就斜劈。','第二只先吹翻重心，接着一藤格开、一藤低头让过，趁藤回收抢步。躲开反扫，最后近身砍落。','格挡、受伤与风咒取自实机。双藤、主动闪避和抢步是改编。两段白模重新计算动作，按正常速度播放。'],[('对照游戏慢放',game),('救婶试剪',r)])
if __name__=='__main__':mix()
