from audience import *
t=z/'natural'
selected=['ep1_s1_g1','ep1_s1_g3']
scopeid='real_flight_material_v3'
def query2():
 return '独立图文审稿。开场上次实拍把预演布条照搬成硬块。这次只补拍开场两镜，仍然使用导演确认的同一套动作、帧序与机位，关闭了误读的衣摆长条、树冠和岩面裂片。请检查新拍摄稿和实际动作、外形参考，是否存在阻止拍摄的矛盾。以下为整场上下文，注意只评价本次送拍两镜是否能接回床戏。给明确通过或不通过判断，没有必须修改写无必改。不要调用工具。300 字内。\n'+readquestion()
def allrefs():
 return [z/'refs.jpg',z/'linen.png',t/'real_motion.jpg']
if __name__=='__main__':
 show([z/'proxy_frames'/f's{i:04d}.jpg' for i in (5,68,116,169,215,244,279,344,391,446,469,530,569,611,649,669,683,706,721,747,775,822)],'real_motion_pass',278,160,4)
 shutil.copy2(delta/'real_motion_pass.jpg',t/'real_motion.jpg')
 ask(scopeid,query2(),allrefs())

