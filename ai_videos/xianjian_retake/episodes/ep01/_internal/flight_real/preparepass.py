from prep import *
t=z/'natural'
s=(z/'authorize.py').read_text('utf8')
s=s.replace('from audience import *','from natview import *').replace("motion=read(z/'videos.json')","motion=read(t/'videos.json')").replace("motion['reelA']","motion['approved']['A']['source']").replace("motion['reelB']","motion['approved']['B']['source']").replace("z/'videos.json',z/'models.json'","t/'videos.json',t/'real_motion.jpg',z/'linen.png',z/'proxy_pass.py',z/'models.json'").replace('q[\'question\']==readquestion()', "q['question']==query2()")
s=s.replace("save(z/'pickup.json',dict(zip(pick,['内扣与单杆','闭板复位'])))","assert len(vids)==3 and motion['frames']==[244,224,359]").replace("z/'scope.json'","t/'scope.json'").replace("z/'ready.json'","t/'ready.json'").replace('S1 白模两镜、密道主镜及开启、合拢两条细节。其余原片保留。','S1 开场两镜，第一轮出现衣摆硬条、岩片和树冠复制，保持动作和机位不变，仅修实拍质感。').replace('两镜白模获用户许可。崖上按原帧序无损分段，洞中整条。普通卧房只给静物空景和定妆。','用户确认的动作、机位、帧数均沿用。此次对模型隐藏误读为实物的辅助衣摆和树冠，非用户复审。仅修正两条实拍。').replace("[z/'motion.jpg',z/'videos.json',z/'board.json'","[t/'real_motion.jpg',t/'videos.json',z/'board.json'").replace('限 S1 梦境与密道关联镜头','本轮仅补拍 S1 梦境两镜').replace('当前拍摄稿、插镜、白模抽样和素材','本次两条拍摄稿、白模抽样和素材')
(z/'authorizepass.py').write_text(s,'utf8')
s=(z/'produce.py').read_text('utf8').replace('from audience import *','from natview import *').replace('shoot.work=z','shoot.work=t').replace("z/'scope.json'","t/'scope.json'").replace("z/'ready.json'","t/'ready.json'")
(z/'submitpass.py').write_text(s,'utf8')

