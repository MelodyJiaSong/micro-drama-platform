from airdraft import *
from airnav import write
T=I/'production45';T.mkdir(exist_ok=True)
old=I/'island_release'
keys=rd(old/'keys.json')
def pack(k):return sp.shot_dir(E,k.split('_')[1],k)/sp.PACK
def motion():
 h=sha(PR);p=rd(PR)
 if not(T/'before_prompts.json').exists():shutil.copy2(PR,T/'before_prompts.json')
 seen=rd(ash/'_internal/sources.json')['inputs']
 for s,j,n in [(32,177,384),(33,260,546)]:
  g=sc(p,s)['groups'][0];k=g['id']
  mov=W/(k+'.mp4');assert sha(mov)==seen[k]['footage']
  if any(q['kind']=='video'for q in g['refs']):continue
  assert len(info(mov))==1
  lines=g['text'].splitlines()
  for no,(x,y)in enumerate(((0,j),(j,n)),1):
   name=f'm{no}_林战第{s}场第{no}段';dst=T/(k+f'_part{no}.mp4')
   run(['-i',mov,'-vf',f'trim=start_frame={x}:end_frame={y},setpts=PTS-STARTPTS','-an','-c:v','libx264','-preset','veryfast','-threads',4,'-pix_fmt','yuv420p','-crf','13',dst])
   st=info(dst);assert len(st)==1 and int(st[0]['nb_frames'])==y-x and 2<float(st[0]['duration'])<=15
   lines[3]+='、'+chr(96)+name+'=>@'+chr(96)
   g['refs'].append(dict(key=name,path=rel(dst),role='仅动作走位、受力和机位，白模无声',kind='video'))
  lines.insert(6,'两段无声预演是一次连续交手，第一段结束立即接第二段，动作只发生一遍。仅参考步法、空间轨迹、受力时刻与镜头。根据实景和定妆重建景物与人物，脸、手指、腕部、前臂与表演自然发挥，手始终握实刀柄。画面没有白模球、关节、色块或字幕。')
  g['text']='\n'.join(lines)
 write(PR,p,h)
 print('motion refs',flush=True)
if __name__=='__main__':motion()

