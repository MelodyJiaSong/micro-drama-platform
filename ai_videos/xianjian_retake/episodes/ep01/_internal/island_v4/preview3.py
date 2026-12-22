from scout import *
F=I/'motion';plan=rd(F/'plan.json');dest=E/'previews/ep03_motion_v1';dest.mkdir(parents=True,exist_ok=True)
out=dest/'island.mp4';TMP=dest/'_internal/frames';TMP.mkdir(exist_ok=True,parents=True)
foot=[];items=[];refs={}
first=next(iter(plan.values()))['a'];total=0
for key,j in plan.items():
 f=F/(key+'.mp4')
 assert sha(f)!=sha(F/'v1'/f.name)
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_streams',f]))['streams']
 assert len(info)==1 and info[0]['width']==1280 and info[0]['height']==720 and int(info[0]['nb_frames'])==j['frames']<720
 assert (F/key/'island.blend').is_file()
 refs[key]=dict(path=rel(f),sha256=sha(f),source=rel(F/key/'island.blend'),frames=j['frames'])
 foot.append("file '"+f.name+"'");total+=j['frames']
 for st in j['shots']:
  z=next(x for x in O['items']if x['chapter']=='s'+str(j['n']) and x['shot']==st)
  sec=(z['t']+z['end'])/2;thumb=TMP/(z['chapter']+'_'+st+'.jpg')
  shutil.copy2(F/key/'frames'/('s%04d.jpg'%round((sec-j['a'])*24)),thumb)
  items.append(dict(shot=z['chapter']+'_'+st,chapter=z['chapter'],title=z['title'],detail=z['detail'],note=z['detail'],t=round(z['t']-first,6),end=round(z['end']-first,6),badge='%.2f 秒'%(z['end']-z['t']),image=rel(thumb),flag='pending'))
assert len(items)==42 and abs(items[-1]['end']-total/24)<.001
(F/'concat.txt').write_text('\n'.join(foot),'utf8')
subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',F/'concat.txt','-ss',str(first),'-t',str(total/24),'-i',O['audio'],'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-af','afade=t=in:d=0.22,afade=t=out:st=%.4f:d=0.65'%(total/24-.65),'-movflags','+faststart',out],check=True)
chapters=[dict(id=z['id'],title=z['title'],t=round(z['t']-first,6))for z in O['chapters']if 32<=int(z['id'][1:])<=37]
page=dict(title='第 3 集 · 林中遇袭与荷叶破阵',lang='zh',version=1,part='ep03',video=rel(out),sha256=sha(out),duration=total/24,tagline='动作白模 · 初审版。只看重心、出手时机、镜头方向与连贯性。白色是逍遥，绿色是叶妖，金色是锤头。',chapters=chapters,items=items,navigation=[dict(label='第 3 集 · 已听审的完整对白',href='/episode-preview?path='+rel(P.parent)+'&audio=1'),dict(label='第 3 集 · ZL60 故事板',href='/episode-preview?path='+rel(P.parent.parent/'ep03_arc_v5')+'&audio=1')],notes=[dict(title='动作审看',items=['林中先用花粉阻住第一扑，受伤后靠树调息。第二次瞄准的是受力的藤，不是挡路的妖。','叶片承重后浮动，锤击分为一、二、二、一。白观音不受击，第六击后锤头脱落，石路才显现。','七段白模分别作为动作参考，均无声音。连播沿用已听审版的临时音轨。手用球体指示，手指和衣褶交给正式表演。'])])
wr(dest/'preview.json',page);wr(F/'proposed.json',dict(video=page['sha256'],refs=refs))
for path in [A/'_internal/review_navigation.json',A/'_internal/continuity.json']:
 org=path.read_bytes();data=rd(path);rows=data['scenePreviews'];card=dict(id='s32-s37',path=rel(dest),part='ep03',title='S32–37 · 林中与荷阵 · 白模审看',audio=False)
 if not any(x['path']==rel(dest) for x in rows):
  rows.insert(next(i for i,x in enumerate(rows)if x.get('part')=='ep03')+1,card)
  bak=I/('before_motion_'+path.name)
  if not bak.exists():bak.write_bytes(org)
  tmp=path.with_suffix('.ep03-tmp');wr(tmp,data);assert path.read_bytes()==org;tmp.replace(path)
print(len(chapters),len(items),total/24,rel(dest),flush=True)
