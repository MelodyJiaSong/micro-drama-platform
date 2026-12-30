from states import *
def revise():
 for k in ('six_guardianward','risen_lotusmaze'):
  _,card=keys[k]
  source=file(card,'front')
  proof=file(k,'front',1)
  assert source.is_file() and proof.is_file()
  path=file(k,'front',2)
  if path.is_file() or path.with_suffix('.log').exists():continue
  yield k,'front',base+theme[k]+'图二是上一版变景，光色参考图二，其余以图一为准。'+('删除图二地上所有断石块及底座。'if k.startswith('six')else '恢复图二错误漏掉的旁支与石台，完整保留图一的布局。'),[source,proof],'hd02'
if __name__=='__main__':parallel(list(revise()))