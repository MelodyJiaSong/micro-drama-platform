from verify_inn import *
import copy,urllib.request
def install():
 result=rd(W/'verified.json')
 hh=sha(F);ver=hh[:12]
 assert result['sha']==hh and result['frames']==8319
 path=P/'preview.json'
 prev=W/'previous/preview.json'
 if not prev.exists():
  assert rd(path)['sha256']==sha(V)
  shutil.copy2(path,prev)
 q=rd(prev)
 assert q['sha256']==sha(V)
 target=P/f'screen_{ver}.mp4'
 if not target.exists():shutil.copy2(F,target)
 assert sha(target)==hh
 q.update(tagline='5 分 47 秒 · 720p · 婶婶反问入乐、苗人同期声、门柱修订',video=rel(target),sha256=hh,editVersion=ver)
 q['notes'][0]['items'][1]='00:38.33 婶婶反问“鬼婆？”时，客栈音乐和“鬼”字同时起。提起逍遥的爹娘时，转入《床脚那片木楔》。'
 q['notes'][1]['items'][1]='03:10 酒剑仙初次露面，倚在客栈右侧的木柱下。03:37 听见他又讨一小口，逍遥停下来。'
 q['notes'][1]['items'][2]='苗人首领与两名随从的 11 句对白均取自各自的 Seedance 原片。03:44 至 04:44 恢复客房、退酒和吃鸡的 8 句同期声。'
 q['notes'].append(dict(title='剪辑审看',items=['保留原剪辑时长与切点。只修订本集成片，单场旧版保留。尚未锁片。']))
 thumbs=P/'_internal'/ver;thumbs.mkdir(exist_ok=True,parents=True)
 rows=q['items']
 for shot,frame in [('s2_st21',4566),('s2_st22',4592)]:
  j=next(i for i,r in enumerate(rows)if r['shot']==shot)
  rows[j-1]['end']=rows[j]['t']=frame/24
  for x in rows[j-1:j+1]:
   x['badge']=f"{x['end']-x['t']:.2f} 秒"
 for j,item in enumerate(rows):
  p=thumbs/f'still{j:03}.jpg'
  shutil.copy2(W/'stills'/p.name,p)
  item['image']=rel(p)
  assert item['t']<=item['photoAt']<item['end']
  assert abs(item['end']-(rows[j+1]['t']if j+1<len(rows) else q['duration']))<.001
  if item['shot']=='s2_st21':item['detail']=item['note']='右侧木柱下坐着个醉汉，一条腿沿着门槛伸出去。'
 temp=thumbs/'install.json'
 temp.write_text(json.dumps(q,ensure_ascii=False,indent=1)+'\n','utf8')
 assert rd(path) in (rd(prev),q)
 with urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8766/api/media?path='+q['video'],headers={'Range':'bytes=0-4095'}))as u:
  assert u.status==206 and u.read()==target.open('rb').read(4096)
 os.replace(temp,path)
 print('http://127.0.0.1:8766/episode-preview?path='+rel(P)+'&v='+ver)
if __name__=='__main__':install()

