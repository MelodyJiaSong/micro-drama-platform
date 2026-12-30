from base import *
b=reg['buildings']['yuhang']
l=read(Path(assets[b['layout']['id']]['path']))
for k in ['bed','sickbed','middle','west','annex','lower']:
 print(k,{a:r for a,r in l[k]['anchors'].items() if a in ['帐顶','床榻']})
print(l['bed'].keys());print(reg['environments']['bed']['anchors'])
print(assets[b['blender']['id']]['status'],assets[b['layout']['id']]['status'])
print(len(reg['assets']))

