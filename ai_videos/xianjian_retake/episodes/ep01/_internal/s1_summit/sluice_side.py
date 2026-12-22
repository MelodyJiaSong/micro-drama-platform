from sluice_ready import *
k='ep1_s1_st25'
bt=delta/'side';bt.mkdir(exist_ok=True)
if __name__=='__main__':
 T='''真人武侠实拍电影。全景侧拍一名束发米白衣黑靴的男青年竖直站在一柄飞剑上高速冲浪。只有这一柄飞剑，是他脚下的滑板。两只靴底都要贴着剑身，前脚踩在中段，后脚踩在红柄前的剑根，两条小腿直立，膝盖微屈。两手摊开，空手向两侧伸平，像走钢索一样稳住身体。人物头部始终在双腿正上方，绝无手持武器。开头一秒是两只黑靴一起踩牢同一柄银色长剑的侧面特写，剑尖指向画右。摄影机平行高速追拍并拉远，全程拍清他从头顶到脚底的站姿和整柄飞剑。深青岩洞内的万丈深谷，半山腰高处，他的双脚和飞剑下方是数十丈悬空落差，隐约可见深谷云层、垂落的瀑布和一线江水。
一气呵成的追拍，他站在剑上从左向右飞，转动脚踝带剑侧倾绕过拔地而起的第一根石柱，随即反方向扭腰压弯，整个剑身跟随两脚一起倾斜，绕过第二根石柱。刚穿过两座交错石峰之间的缝隙，突然一块巨岩从右上方砸下来，他双膝下蹲，剑头偏向纵深，让过巨石，没能收住横向的惯性。剑尖不慎斜擦右侧崖壁，迸出火星后嵌入石缝，人才从剑上跌到一旁突出的岩台。青年脸型以图二为准，三视图只给服装与发式。真实自然的日光和速度，山岩迎面掠过。
声音：风声，岩石呼啸坠落，意外擦撞的金属铮鸣。无对白、音乐、文字、字幕和水印。'''
 pd=read(pp)
 job=next(j for j in pd['content']['scenes'][0]['shots']if j['id']==k)
 if not (bt/'prompts.json').exists():
  for f in [pp,out/'scope.json',out/'ready.json',pack(k)/'prompt.txt',pack(k)/'manifest.json',out/'ledger'/(k+'.json')]:shutil.copy2(f,bt/f.name)
 job['text']='\n'.join(job['text'].splitlines()[:4])+'\n'+T
 assert not shot_pack.model_problems(job,'seedance2.5')
 save(pp,pd)
 subprocess.run([sys.executable,'tools/shot_pack.py','sync',rel(ep),k],check=True)
 assert shot_pack.state(pack(k),job)=='ok'
 q='补镜复查，仅按提供的图文检查，不调用其他工具或读写文件。第一场原有八段和五个备选机位，因洞内飞行站姿不正确而单独重写 st25，实际只加拍这个机位，与原素材择优拼接。看追击因果、两脚站姿、失控原因、连续性与家庭戏是否明白，有无必须修改的硬伤，愿不愿继续看。给出通过或不通过结论与证据、必改项或无必改。200字以内，不声称看过成片。\n'
 ask('sluice_side',q+'\n\n'.join((pack(k)/'prompt.txt').read_text('utf8')for k in groups+pick),[out/'refs.jpg'])

