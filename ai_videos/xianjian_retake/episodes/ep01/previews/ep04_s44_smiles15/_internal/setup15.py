from pathlib import Path
import shutil
z=Path(__file__).resolve().parent
prev=z.parents[1]/'ep04_s44_faces14/_internal'
shutil.copytree(prev/'art',z/'art',dirs_exist_ok=True)
for pat in ['stage*.png','camera*.png','audit*.png','cast/linger_views.png','cast/laolao_faces.png']:
 for p in prev.glob(pat):shutil.copyfile(p,z/p.relative_to(prev))
for f in ['pack.py','directions.py','publish.py','register.py','preflight.py','verify.py','nav.py','negative.py']:
 s=(prev/f).read_text('utf-8-sig').replace('faces14','smiles15').replace('通用表情 14','定妆核对 15').replace("assert 'stage13' in link","assert 'faces14' in link")
 if f=='pack.py':
  s=s.replace("  if r['kind']=='audio':","""  if r['kind']=='audio':
   if n in (3,5):
    portrait=e.parents[1]/'2_世界观人设/characters/c34_赵灵儿/赵灵儿人物卡_LY45/LY45.png'
    assert sha(portrait)=='df5a005ff6b0332686612c329ca83c430a447744918371f7b78a9b028c8f0ecd'
    add(portrait,'赵灵儿 · LY45 定妆原照，正面与双侧面','identity')""")
  s=s.replace("em=add(z/'cast'/(stem+'_faces.png'),who+' · 开心 / 悲伤 / 愤怒'","em=add(z/'cast'/('LY45_faces.png' if who=='赵灵儿' else stem+'_faces.png'),who+(' · LY45 派生' if who=='赵灵儿' else '')+' · 开心 / 悲伤 / 愤怒'")
 if f=='directions.py':
  s=s.replace("else 'views' if","else 'portrait' if '定妆原照' in r['role'] else 'views' if").replace("   elif slot=='views':","""   elif slot=='portrait':
    asset='c34_LY45'
    use='赵灵儿定妆原照，同一人的正面与双侧面。眉眼间距、鼻唇轮廓、颊线和下颌以此为准，三视图只定身形与衣饰，表情板不改变脸型。'
   elif slot=='views':""")
  s=s.replace("use=who+'一人的正、侧、背面，锁定面容、发型、身形和衣着，忽略棚景、姿态和机位。'","use=who+'一人的正、侧、背面，锁定发型、身形和衣着，忽略棚景、姿态和机位。'+('五官按LY45定妆原照。' if n in (3,5) and who=='赵灵儿' else '保持面容不变。')")
 if f=='register.py':s=s.replace("'linger_faces'","'LY45_faces'")
 if f=='preflight.py':
  s=s.replace("3+2*len(keys)","3+2*len(keys)+(n in (3,5))").replace("(['xiaoyao','linger','laolao']","(['xiaoyao','LY45','laolao']")
  s=s.replace(" print(n,len(imgs)"," if n in (3,5):assert imgs[-1]['sha256']=='df5a005ff6b0332686612c329ca83c430a447744918371f7b78a9b028c8f0ecd'\n print(n,len(imgs)")
 if f=='verify.py':
  s=s.replace('length===50','length===52').replace("assert panels.count()==[6,2,4,2,2,2,2,6][i]","assert panels.count()==[6,2,5,2,3,2,2,6][i]").replace("range(0,panels.count(),2)","range(0,panels.count()-1,2)")
 (z/f).write_text(s,'utf8')
