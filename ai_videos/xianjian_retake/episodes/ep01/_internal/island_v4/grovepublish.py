from groveguide import *
import zipfile
if __name__=='__main__':
 board=Z/'audio_preview.json';q=rd(board);d=rd(U/'selection.json')
 assert d['board']==sha(board)and d['revision']=='glade42_r2'
 before=d.copy();assert q['motionStudy']['approved']==False and not d['allow_submission']
 cuts=rd(F/'parts.json');assert len(cuts)==13 and len(rd(F/'scene_done.json')['shots'])==13
 assert rd(F/'reopen.json')['checked']==13 and rd(F/'scan.json')['frames']==2016
 notes=['第一只守住山道，另一只在高处。先看脚下，再抬眼。','第一只扑近才抬刀。着力后肘往回收，后脚跟着稳住。','第二只从上方掠过。约第 8 到 9 秒只借树一次，然后跨回空地。','顶开第一只，追着它的落点踏步。腰先转，刀跟过去。','等落叶散开，看第二只从哪边过来。','让开低扑的路线，换脚转回来，接一记斜劈。','脚步放慢，手臂垂下。远处裂岩边传来动静。','大妖在空地另一头甩藤。让刀身迎上去，肩和肘接住反冲。','看旋风从哪边来。风压迫使他连退几步，身体下沉后稳住。细线只提示路径。','大妖跃起。先抬刀守胸，再顶住来势往后让半步。','拨开第二鞭，后脚跟抬起，准备抢进。','用前脚掌蹬地，抢过这段距离，前脚落稳才把刀压下去。','把刀收回身侧，绕开倒下的叶甲。']
 markers=[dict(t=(z['start']-1)/48,end=z['end']/48,title='SH%02d · %s'%(z['no'],z['title']),detail=notes[j])for j,z in enumerate(cuts)]
 for x in ['selection.json','tested.json','viewcheck.json']:shutil.copyfile(U/x,F/('before_'+x))
 shutil.copyfile(board,F/'before_board.json')
 clips=[]
 for key,prop,name,note in [('scene','motionSha','林战分镜','13 个机位剪成一条。下方编号与工程、分段视频一致。'),('side','soloSha','单人侧拍','连续看支撑脚、腰肩发力和刀路，节点与主版同步。'),('compare','comparisonSha','两版对比','左为上版，右为新版。可点 SH04 看举刀，点 SH12 看冲刺。')]:
  move=F/(key+'.mp4');info=rd(F/(key+'_done.json'));assert sha(move)==info['sha']
  dest=Z/('flow_'+key+'_'+info['sha'][:12]+'.mp4')
  if not dest.exists():shutil.copyfile(move,dest)
  assert sha(dest)==info['sha'];d[prop]=info['sha']
  clips.append(dict(label=name,note=note,items=markers,video=rel(dest),duration=42))
 q['motionStudy'].update(description='42 秒 · 48 帧/秒 · SH01–13。可切换林间分镜、单人侧拍和同步对比。白模仅供审看，未提交模型。',title='林战 · 分镜动作审看',fps=48,clips=clips,approved=False)
 d.update(blendSha=sha(F/'Run.blend'),soloBlendSha=sha(F/'Solo.blend'),revision='grove48')
 rev=hashlib.sha256((d['blendSha']+d['motionSha']+d['comparisonSha']).encode()).hexdigest()[:12]
 archive=Z/f'blender_grove_13_{rev}.zip'
 with zipfile.ZipFile(archive,'w')as z:
  for p in ['Run.blend','Solo.blend','说明与参考.md','scene.mp4','side.mp4','compare.mp4']:z.write(F/p,p)
  for zc in cuts:
   for sub,x in [('shots',zc['file']),('segments',zc['file'].replace('.blend','.mp4'))]:z.write(F/sub/x,sub+'/'+x)
 with zipfile.ZipFile(archive)as z:assert z.testzip()is None and len(z.namelist())==32
 q['downloads'][1].update(label='下载 13 镜工程、视频与参考笔记',file=archive.name)
 d['archiveSha']=sha(archive);q['editVersion']=rev
 for k in ['main','motion','refs']:d[k]=d[k].split('&v=')[0]+'&v='+rev
 tmp=board.with_suffix('.stage');wr(tmp,q);assert sha(board)==d['board']and rd(U/'selection.json')==before
 tmp.replace(board);d['board']=sha(board);wr(U/'selection.json',d)
 print(d['motion'],archive.stat().st_size,flush=True)
