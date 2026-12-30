from base import *
file=w/'script.py'
s=file.read_text('utf-8-sig').replace('def describe',"""transitions={
 's1_st5':{'李逍遥':'他从床沿滑到地上，手肘回搭床边，重心由床面转到地面。'},
 's1_st8':{'李逍遥':'承接上一镜扶床起身的动作，他已经站稳，两脚踩实地面。'},
 's50_st5':{'李大娘':'从服药后到入夜，李大娘已经自行下床，站到逍遥身边。','李逍遥':'头晕后他沿桌边滑坐在地，入夜才醒转。'},
 's50_st6':{'李逍遥':'听见婶婶的声音，他撑地起身，重心回到双脚。'}}
def describe""").replace("  if st=='s1_st2' and name=='李逍遥':pose='床上侧卧'","  if st in ['s1_st2','s1_st3','s1_st4'] and name=='李逍遥':pose='床上侧卧'").replace("  appearance=", """  if pose=='坐稳' and name=='李逍遥' and st.startswith(('s1_','s50_')):contacts[name]='床边地面坐姿'
  appearance=""").replace(" stage+='。以'", " stage+='。'+''.join(transitions.get(st,{}).values())+'以'")
file.write_text(s,'utf8')
file=w/'publish.py'
s=file.read_text('utf-8-sig').replace("local=w/'layouts'/k/", "local=Path(geo['path']).parent/").replace("contacts=contacts)","contacts=contacts,changes=transitions.get(r['key'],{}))").replace("rows=read(w/'layouts'/k/'projection.json')","rows=read(Path(assets[next(iter(mapping[k].values()))[-1]]['path']).parent/'projection.json')").replace("if binding.exists() and 'refresh' not in sys.argv:return 'bound'","""if binding.exists() and 'refresh' not in sys.argv:
  if k not in read(w/'revised.json'):return 'bound'
  prior=read(Path(read(binding)['source']))
  if prior['seedance']['groups'][0]['space']['sha256']==assets[next(iter(mapping[k].values()))[-1]]['sha256']:return 'bound'""")
file.write_text(s,'utf8')

