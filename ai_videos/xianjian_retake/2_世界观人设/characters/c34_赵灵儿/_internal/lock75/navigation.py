from asset import *
def normalize(book):
 group=book['scenePreviews']
 entries={'fight-source':('s33-s33','ep03_guard_study'),'forest-blade':('s32-s33','ep03_forest_blade'),'lotus-path':('s34-s37','ep04_lotus_path')}
 for q in list(group):
  if q['id']not in entries:continue
  alias,expected=entries[q['id']]
  assert q['path'].endswith('/'+expected)
  where=book['sceneCuts']if any(t['id']==alias for t in group) else group
  if where is not group:
   group.remove(q)
   if any(t['path']==q['path']for t in where):continue
   assert not any(t['id']==alias for t in where)
   where.append(q)
  q.update(sourceId=q['id'],id=alias)
if __name__=='__main__':updateobj(nav,normalize)
