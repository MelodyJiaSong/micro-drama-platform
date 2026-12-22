from edit3 import *
dest=E/'previews/ep03_island_cut'
def web(path):return '/episode-preview?path='+rel(path)
def publish():
 p=T/'EP03.mp4';o=rd(T/'edit.json');edit=rd(T/'mix.json')
 hdr=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',p]))
 video=next(t for t in hdr['streams'] if t['codec_type']=='video');audio=next(t for t in hdr['streams']if t['codec_type']=='audio')
 assert len(o['markers'])==140 and len(o['chapters'])==21
 assert int(video['nb_frames'])==o['frames'] and video['width']==1280 and video['height']==720
 assert abs(float(audio['duration'])-int(video['nb_frames'])/24)<.08 and audio['channels']==2
 assert video['avg_frame_rate']=='24/1' and len(o['entries'])==31
 assert not rd(I/'current.json')['failures'] and rd(I/'current.json')['prompt']==sha(E/'prompts.json')
 assert rd(I/'motion/decision.json')['white_model_in_request']==False
 for m in o['entries']:
  assert sha(m['path'])==m['sha'] and '/renders/'in m['path']
  assert sha(Q/m['key']/'state.json')
 assert float(edit['stats']['output_tp'])<=-1.
 sig=sha(p);dest.mkdir(exist_ok=True);f=dest/('EP03_'+sig[:10]+'.mp4')
 if not f.exists():shutil.copy2(p,f)
 frames=dest/'_internal/frames';frames.mkdir(exist_ok=True,parents=True)
 items=[];doc=[]
 for x in o['markers']:
  start=x['frame']/24;stop=x['stop']/24
  assert stop>start
  thumb=T/'thumbs'/(x['shot']+'.webp');dst=frames/(x['shot']+'_'+sha(thumb)[:8]+'.webp')
  if not dst.exists():shutil.copy2(thumb,dst)
  subs=[l['text']for l in o['lines']if l['a']<stop-.15 and l['b']>start+.15]
  items.append(dict(shot=x['shot'],chapter=x['chapter'],title=x['title'],t=start,end=stop,detail=x['detail'],note=x['detail'],subtitle=' '.join(subs),badge='%.2f 秒'%(stop-start),photoAt=(start+stop)/2,image=rel(dst)))
 for m in o['entries']:doc.append(dict(key=m['key'],path=m['path'],sha256=m['sha']))
 notes=[dict(title='本版剪辑',items=['从病床前的求救，到灵儿第一次和人相约去赶庙会。','画面全部取自本轮 Seedance 正式镜头。林中与莲池按文字调度和独立资产拍摄，没有上传白模。','21 场、31 组实拍风格素材。下方 140 个故事节拍对应分镜，部分节拍在同一个长镜头里。','游戏原曲和媒体服务改编配乐交替使用，林中遇袭时切入战斗曲。中文字幕已入画。'])]
 notes[0]['items'].append('病房里逍遥的第一句按原词用锁定声线补录，其余对白取自镜头原声。' if any(l.get('adr')for l in o['lines'])else '病房里逍遥的第一句在原片中只有一个尾音。这版保留他转头的反应，接洪大夫解释病情。')
 nav=[dict(label='上一集 · 我也会去',href=web(E/'previews/ep02_river_soft')),dict(label='对照故事板',href=web(E/'previews/ep03_arc_v5')+'&audio=1'),dict(label='动作白模 · 未上传',href=web(E/'previews/ep03_motion_v1'))]
 page=dict(title='第 3 集 · 仙灵岛',version=dest.name,lang='zh',part='ep03',duration=o['frames']/24,video=rel(f),sha256=sig,chapters=o['chapters'],items=items,notes=notes,navigation=nav,tagline='第一剪 · 待审　他只想为婶婶求一颗药，临走却多了一个约定。')
 wr(dest/'_internal/source.json',dict(takes=doc,edit=rel(T/'edit.json'),music=rel(T/'mix.json'),master=sig));wr(dest/'preview.json',page);print('web',web(dest),o['frames']/24,sig[:12],flush=True)
def navig():
 assert rd(I/'webfilm.json')['errors']==[]
 for f in [A/'_internal/review_navigation.json',A/'_internal/continuity.json']:
  raw=f.read_bytes();v=rd(f);rows=v['sceneCuts']
  row=dict(id='s23-s43',title='第 3 集 · 仙灵岛 · 正片初剪',part='ep03',path=rel(dest))
  if row not in rows:
   assert not any(t['id']==row['id']or t['path']==row['path']for t in rows)
   rows.insert(next((j for j,x in enumerate(rows)if x.get('part')=='ep03'),len(rows)),row)
   backup=I/('before_film_'+f.name)
   if not backup.exists():backup.write_bytes(raw)
   tmp=f.with_suffix('.ep03-tmp');wr(tmp,v);assert f.read_bytes()==raw;tmp.replace(f)
if __name__=='__main__':
 if 'nav' in sys.argv:navig()
 else:publish()
