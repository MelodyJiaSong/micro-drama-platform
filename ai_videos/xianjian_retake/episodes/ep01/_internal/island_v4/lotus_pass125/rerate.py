from core import *
from datetime import datetime
a=Path('.audit/adhoc_agents/2026-12-25').resolve()
J=a/'lotus125c'
k=sys.argv[1]
f=H/'metadata.json'; imgs=[J/f'prev{i}.jpg'for i in range(10)]
tid,folder,name,question={
'cold':('01a2acaa-78be-7481-a40f-3425dfa3ee1e','lotus125cold','recheck','请作为原审看观众，按原标准复查本次125修订段落。只看本次图文判断困惑是否仍在，所取物品、破阵因果、路线转折、可见性是否还有阻碍理解的硬伤。台词按文字审，音频不在本次审查内。最后两张补充第四尊、取符与踩砖过程。前文已交代要为病重的婶婶求药。区分必修问题和表现建议。'),
'game':('01a2ac32-2e80-7a30-ae08-89aa131e48d2','lotus125c','second','作为原游戏观察者，请按最初独立记录的实机内容，复核这批新画面中各关键事件的一致与改编差异。图1–5是全段，之后是过程抽帧。对看不清处请如实指出，区分确定冲突、合理改编、无法判定。'),
'views':('01a2ac83-c721-7041-b9c1-86aa18ba4bf9','lotus125views','match','请按原标准复审发生调整的主图、位置图、提示词与工程记录。上下左右以图为准，简化色块表示位置。定位修改后仍存在的硬冲突，区分建议，未能验证的不要声称通过。')
}[k]
d=a/folder;d.mkdir(exist_ok=True,parents=True)
q=question+'不要调用工具或访问文件，简明中文，不超过600字。\n'
if k!='game':
 data=read(f)
 if k=='views':
  from PIL import ImageDraw
  imgs=[d/'changed.jpg']
  z=Image.new('RGB',(1056,9*216),'#142131')
  for row,i in enumerate([45,46,47,48,49,59,71,78,79]):
   g=data['seedance']['groups'][i-1];r=shots[i-1]
   ImageDraw.Draw(z).text((2,1+row*216),g['id'])
   for j,file in enumerate([next(a for a in g['inputs']if a['role'].startswith('场景主图'))['path'],g['inputs'][0]['path'],pp(r['mid'])]):
    z.paste(Image.open(file).convert('RGB').resize((352,198)),(j*352,16+row*216))
   q+=g['id']+' '+g['shots'][0]['text']+' '+str(r['sample']['p'])+'\n'
  z.save(imgs[0],quality=95)
  q+='左为场地主图，中为实际位置图，右为同帧电影预演。'
 else:
  for i,item in enumerate(data['items'],1):
   q+=f"M{i:03} {item['t']:.2f}–{item['end']:.2f} "+item['detail']+'\n'
   if i==24:q+='回忆里的声音响起，延续到下一镜前半「拿这柄破天锤，把阵中六具石像逐一敲碎。」\n'
dest=d/(name+'.txt')
log=d/(name+'.jsonl')
write(d/(name+'.input.json'),dict(at=datetime.now().isoformat(),source=sha(f) if k!='game'else sha(H/'track.json'),thread=tid,question=q,images={str(img):sha(img)for img in imgs}))
cmd=[shutil.which('codex.cmd'),'exec','resume',tid,'--json','-o',str(dest)]+[v for img in imgs for v in ('-i',str(img))]+['-']
if k=='cold':
 from tools.review_codex import task_permissions
 args,perms=task_permissions(Path.cwd(),d,d)
 write(d/'permissions.json',perms)
 cmd[2:2]=args
with log.open('xb') as out,(d/(name+'.err')).open('xb')as err:
 proc=subprocess.run(cmd,input=q.encode('utf8'),cwd=d if k=='cold' else Path.cwd(),stdout=out,stderr=err,timeout=480)
print(proc.returncode,dest.read_text('utf8')[-420:] if dest.exists() else (d/(name+'.err')).read_text('utf8')[-300:])
