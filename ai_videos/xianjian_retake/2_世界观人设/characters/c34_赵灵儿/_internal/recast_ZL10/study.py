from common34 import *
from zipfile import ZipFile,ZIP_STORED
eye=chars/'c1_李逍遥/_internal/recast_X48/eye_review'
og=chars/'_internal/casting/G001/v6/X48.png'
letters='ABC'
def ref(f,label):
 assert f.is_file() and f.stat().st_size>0,f
 return dict(label=label,path=rel(f))
def portable(groups,f):
 rows={}
 for g in groups:
  for i in g['pictures']:
   rows[i['path']]=g['label']+'/'+i['label']+Path(i['path']).suffix
 with ZipFile(f.with_suffix('.tmp'),'w',compression=ZIP_STORED)as z:
  for p,n in rows.items():z.write(root/p,n)
 f.with_suffix('.tmp').replace(f)
def male(full=True):
 title=['A · 自然舒展','B · 眉眼机敏','C · 明朗浅笑']
 rows=[dict(label='原照与三版',pictures=[ref(og,'X48 · 原照')]+[ref(eye/('X48'+k+'.png'),title[i])for i,k in enumerate(letters)])]
 for n,label in [(0,'正脸'),(5,'侧脸'),(6,'正侧背全身'),(1,'会心一笑'),(2,'露齿笑'),(3,'警觉'),(4,'惦念')]:
  fs=[eye/k/f'{k}_{n}.png' for k in letters]
  if not full and not all(f.is_file()for f in fs):continue
  rows.append(dict(label=label,pictures=[ref(f,k+' · '+label)for k,f in zip(letters,fs)]))
 return dict(title='李逍遥 · X48 眼神与表情对照',note='先看原照与三版，再切换同一角度或情绪。比较眼睛自然睁开的程度、眼下肤色和笑意。点图可放大。下方视频仍是调整前的 X48。',groups=rows)
def female():
 rows=[dict(label='表情',pictures=[ref(work/'expressions'/('ZL10_'+str(i)+'.png'),s)for i,s in enumerate(['平静','好奇','喜悦','警觉','委屈','护人'])])]
 return dict(title='赵灵儿 · ZL10 表情照',note='对照眉眼、唇形和侧脸。拍摄时以平静定妆和三视图为准，特殊情绪按镜头单独选取。',groups=rows)
def commit(f,d):
 s=json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n'
 assert len(s.encode('utf8'))<1000000
 txt(f,s)
def update(full=True):
 s=male(full);backup(cc);g=read(cc);card(g,'c1')['studies']=s
 if full:portable(s['groups'],eye/'X48_ABC.zip')
 commit(cc,g)
 print('display',len(s['groups']))
if __name__=='__main__':update('first' not in sys.argv)

