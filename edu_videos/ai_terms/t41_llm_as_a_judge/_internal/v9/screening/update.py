from pathlib import Path
import json
d=json.loads(Path('newtext.json').read_text('utf8'))
for i in range(5):
 p=Path(f'c{i+1}.txt')
 a=(Path('../../v8/screening')/p).read_text('utf8').splitlines()
 for j in range(8):
  k=8*i+j+1
  a[j]=d.get(str(k),a[j]).replace('把成绩单交给程序','校验结构化输出')
 if not i:a=[a[0],a[7]]
 p.write_text('\n'.join(a)+'\n','utf8')
