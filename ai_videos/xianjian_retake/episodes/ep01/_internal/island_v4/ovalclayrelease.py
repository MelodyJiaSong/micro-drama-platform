from ovalrelease7 import *
def deliver():
 chk=rd(F/'verified.json')
 assert chk['frames']==576 and not chk['non_gray'] and chk['long_bone_error_m']<.00001
 assert .06<chk['lowest_blade_z']<.13 and chk['lsole']==chk['rsole']==0
 assert 0<=chk['lowest_sole']<.008 and chk['highest_support']<.009
 assert len(list((F/'side').glob('act*.jpg')))==576
 assert sha(F/'motion.mp4')==rd(F/'decoded.json')['sha']and sha(F/'solo.mp4')==rd(F/'solo_decoded.json')['sha']
 assert (F/'motion.mp4').stat().st_mtime>(F/'Study.blend').stat().st_mtime
 assert (F/'frames/act_0520.jpg').stat().st_mtime>(F/'Study.blend').stat().st_mtime
 assert len([s for s in (F/'last.log').read_text('utf-16').splitlines()if 'Saved:' in s])==60
 p=Z/'audio_preview.json';cur=sha(p);d=rd(U/'selection.json');q=rd(p)
 assert d['revision']=='wide' and d['board']==cur
 backup('wide_state')
 study=q['motionStudy'];a=study['clips'][0]
 a['label']='林中交手';a['note']='看双方距离、借树和刀锋接触。可按下方节点逐帧定位。'
 a['items'][4]['detail']='重心向后让开低扑，再跨步向前。留意后脚跟何时抬起。'
 a['items'][7]['detail']='风从右向左。后脚先撤，前脚接着退，脚下站稳再抬刀。'
 a['items'][9]['detail']='大妖落地后甩第二鞭。先稳住后脚，手肘回收卸力，再转肩还击。'
 a['items'][10]['detail']='上步、转腰、送肩、斜劈，刀尖在地面上方收住。'
 b=deepcopy(a);b.update(label='单人固定机位',note='同一套骨骼和节奏。去掉树木和对手，专看支撑脚、肩胯和持刀手。')
 for clip,stem in [(a,'motion'),(b,'solo')]:
  f=F/(stem+'.mp4');new=Z/('clay_'+stem+'_'+sha(f)[:12]+'.mp4')
  shutil.copyfile(f,new);assert sha(new)==sha(f)
  clip['video']=rel(new);d[stem+'Sha']=sha(f)
 study.update(approved=False,title='林中突围 · Blender 素模动作预演',description='同一段 24 秒动作，两个机位。人物和武器只用灰白。按下方数字跳转，再逐帧看。仅供审看，不上传模型。工程在「故事板」上方下载。',clips=[a,b])
 readme=(U/'blender/README.txt').read_text('utf-8-sig').replace('Thorn.blend','Study.blend').replace('穿黄衣的动作替身','灰白素模')
 readme=readme.replace('带游戏曲和打击音的版本是 motion.mp4','单人固定视角另见 Solo.blend。两套动作同源，motion.mp4 为林中交手，solo.mp4 为无遮挡的单人机位，二者均带同一条游戏音乐和打击音')
 readme+="""

本版借鉴本机 toyxyz_RGBMocap 的关节校准与脚底接触思路。肩相对胸廓运动，屈肘时保留稳定弯曲方向，支撑脚在踏实期间固定，骨盆在双腿可及范围内随重心移动。用本机 FBX 关节数据和 Blender 关键帧重排，不使用 RGBMoCap 重新跑人体识别。手指与服饰保留简化造型。
"""
 (F/'README.txt').write_text(readme,encoding='utf-8-sig')
 arc=Z/'blender_clay_24s.zip'
 with zipfile.ZipFile(arc,'w')as z:
  for f in ['Study.blend','Solo.blend','motion.mp4','solo.mp4','README.txt']:z.write(F/f,f)
 with zipfile.ZipFile(arc)as z:assert z.testzip()==None
 q['downloads'][1].update(label='下载两套 Blender 工程与视频',file=arc.name)
 d.update(archiveSha=sha(arc),blendSha=sha(F/'Study.blend'),soloBlendSha=sha(F/'Solo.blend'))
 push(q,rd(U/'index.json'),d,cur,'clay')
if __name__=='__main__':deliver()
