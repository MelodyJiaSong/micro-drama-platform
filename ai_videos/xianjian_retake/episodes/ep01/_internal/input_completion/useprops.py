from base import *
p=w/'publish.py';s=p.read_text('utf-8-sig').replace("def group(k,pick,r,t,q,rows):","""def group(k,pick,r,t,q,rows):
 props=[assets[x['id']] for x in pick['references'] if assets[x['id']]['slot']=='prop']
 if props:r['props']=[a['title'] for a in props]
 if r['key']=='s37_st5':r['detail']=r['detail'].split('借用本批')[0]
 if r['key']=='s37_st25':r['detail']=r['detail'].replace('白光为后期合成。','白光只照亮相邻石面。')""").replace("  asset=assets[key];slot=", "  asset=assets[key];slot=").replace("role,usage=use[slot]","role,usage=use[slot] if slot!='prop' else ('道具 · '+asset['title'],asset['title']+'只参照器形、尺寸比例、材质和磨损，示例背景不入画。只在动作需要时出现，不遮挡人物面部。')").replace(" for name in r['speakers']:attach"," for prop in props:attach(prop['id'])\n for name in r['speakers']:attach")
p.write_text(s,'utf8')

