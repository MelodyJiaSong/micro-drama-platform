import json,shutil
from pathlib import Path
old=Path('../../v7/screening')
d=json.load(open('newtext.json',encoding='utf8'))
for i in range(1,6):
 f=f'c{i}.txt'
 src=(old/f).read_text('utf8').splitlines()
 for j in range(8):
  k=(i-1)*8+j+1
  if str(k) in d:src[j]=d[str(k)]
  else:
   lid=f'l{k:02}'
   dest=Path('audio')/(lid if k!=35 else 'l35b')
   if not dest.exists():shutil.copytree(old/dest,dest)
 Path(f).write_text('\n'.join(src)+'\n','utf8')
