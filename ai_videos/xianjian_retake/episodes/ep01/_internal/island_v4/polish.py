from authornav import *
from concurrent.futures import ThreadPoolExecutor
import shutil
def polish(dest):
 base=dest/'preview.json';d=dest/'_internal'
 original=d/'pre_titling.json'
 if not original.exists():shutil.copy2(base,original)
 z=rd(original);rows=z['items'];orig=R/z['video'];assert z['sha256']==sha(orig)
 events=[]
 def label(t,stop,label,alignment=8,fs=29):
  events.append((t,stop,label,alignment,fs))
 def note(i,txt):
  e=rows[i];e['detail']=e['note']=txt
 if dest==r:
  label(127.08,129.19,'他把破天锤裹进布包，系紧包带。',2,31);note(29,'接锤，包进布袋，抽紧包带后奔向码头。')
  z['tagline']='试剪 · 原有角色镜头、环境图和实速剑战白模。锤子入包以动作字幕预演。'
 elif dest==meeting:
  label(67.31,69.73,'（心声）走了？就回头看一眼。',2,32);label(69.95,72.11,'说好了不许回头！',2,34)
  note(21,'他等不到回答，违背约定回头去看。');note(22,'灵儿见他回头，怒斥他不守约，雷光先在掌心出现。')
  z['notes'][0]['items'].append('回头前的犹豫和灵儿的警告暂用字幕。')
 elif dest==a:
  # Actual game holds. Advance the editorial counter as the held game frame releases.
  counts=[4,17,19,28,31,37];ends=[23.64,101.78,118.29,181.76,202.13,244.31]
  for j,(idx,t)in enumerate(zip(counts,ends)):
   row=rows[idx]
   label(row['t'],t,'第'+str(j+1)+'尊  ·  '+['初试','绕上长堤','记住来路','回身再寻','锤柄开裂','最后一击'][j],7,27)
   label(t,min(rows[idx+1]['end'],t+4.9),('阵眼已破   '+str(j+1)+' / 6')if j!=5 else'六尊俱碎  ·  破天锤也断了',7,27)
   note(idx,row['detail']+' 本次击破第'+str(j+1)+'尊。')
  label(rows[23]['t'],rows[23]['end'],'观音像  ·  不是阵眼',7,26)
  label(336.77,340.91,'石路一过，风雨都被隔在了阵外。',7,27)
  note(51,'他勒紧包带迈过阵界。云中仍下着雨，脚下石阶却已干透，前方落下第一片桃花。')
  z['notes'][0]['items'].append('左上角标记石像顺序。破阵、碎锤和穿过阵界以实机与动作字幕交代。')
 def clock(x):
  a=round(x*100);return '%d:%02d:%02d.%02d'%(a//360000,a//6000%60,a//100%60,a%100)
 head=(T/'zh.ass').read_text('utf-8-sig').split('Dialogue:')[0]
 for x,y,s,al,size in events:
  head+=f'Dialogue: 0,{clock(x)},{clock(y)},Main,,0,0,0,,{{\\an{al}\\fs{size}\\bord2\\shad1\\c&HEDFAFF&}}'+(r'{\pos(34,72)}'if al==7 else'')+s+'\n'
 (d/'pass.ass').write_text(head,'utf-8-sig')
 mov=dest/('context_'+sha(d/'pass.ass')[:8]+'_'+sha(orig)[:6]+'.mp4')
 subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-i',orig,'-vf','subtitles=pass.ass','-c:a','copy','-c:v','libx264','-crf','15','-preset','veryfast','-threads','4','-g','36','-movflags','+faststart',mov],cwd=d,check=True)
 streams=json.loads(subprocess.check_output(['ffprobe','-of','json','-v','error','-show_entries','stream=duration',mov]))['streams']
 assert len(streams)==2 and max(abs(float(t['duration'])-z['duration'])for t in streams)<.035
 z.update(video=rel(mov),sha256=sha(mov),navigation=rd(base)['navigation'])
 wr(d/'polish.json',dict(base=rel(orig),sha256=sha(orig),labels=events,review=sha(mov)))
 path=dest/'preview.tmp';wr(path,z);path.replace(base)
 print(dest.name,z['duration'],flush=True)
with ThreadPoolExecutor(2)as pool:list(pool.map(polish,[meeting,r,a]))
