from prep import *
pick=['ep1_s1_'+k for k in ['st19','st21']]
selected=['ep1_s1_'+k for k in ['g1','g3','g8']]+pick
scopeid='real_flight_action_v2'
def readquestion():
 return '请作为本次独立观众，看完整的第一场文稿、镜组拍摄稿、两条床尾插镜与参考资料。观众从想象中的大侠连出险招到回房拿家人开玩笑，先笑后不舍的体验能否成立？追击、斜擦的因果和卧房开关、通道有无矛盾，能否看清谁在何处？明确给通过或不通过，写明必须修改项，没有则写无必改，限320字。只审图文与获导演确认的白模抽样，不宣称观看了成片。保留既有起床与家人讲话，只换床脚插镜。两段新开场均为一镜到底，图像仅定身份与实景材质。请勿调用任何工具或写文件。\n'+(ep/'木头剑.md').read_text('utf8').split('## 二')[0][:1630]+'\n\n'+'\n\n'.join((pack(k)/'prompt.txt').read_text('utf8')for k in groups+pick)
if __name__=='__main__':
 refs=[]
 for k in groups+pick:
  p=pack(k);m=read(p/'manifest.json')
  for r in m['refs']:
   if r['kind']=='image' and root/r['src'] not in refs:refs.append(root/r['src'])
 show(refs,'real_aud',330,210,4)
 shutil.copy2(delta/'real_aud.jpg',z/'refs.jpg')
 show([root/i['image']for i in read(white/'preview.json')['items']],'real_motion',304,175,4)
 shutil.copy2(delta/'real_motion.jpg',z/'motion.jpg')
 ask(scopeid,readquestion(),[z/'refs.jpg',z/'motion.jpg'])

