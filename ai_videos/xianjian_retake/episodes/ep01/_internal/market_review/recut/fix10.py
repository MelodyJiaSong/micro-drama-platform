from pathlib import Path
rd=Path(__file__).resolve().parent
def edit(name,pairs):
 f=rd/(name+'.py');s=f.read_text('utf8')
 for a,b in pairs:assert a in s,a;s=s.replace(a,b)
 f.write_text(s,'utf8')
edit('route10',[
 ("sound(14,5,525,[48,49,50,51])","sound(14,5,436,[48,49,50])"),
 ("seg(14,435,525)","seg(14,482,522)"),
 ("鱼嫂的话一落，直接顺着他转头的方向看见水上的船。","他想起出门前的嘱咐，顺着水面望向船家。"),
 ("seg(14,525,574)","seg(14,522,574)"),
 (" boards(21,'回程带走一把刀',[1,2,3,4])",""),
 ("秀兰身后的秘密","院门边的香兰"),
 ("note='香兰追到街上，还是那句李家哥哥，这次说的却是坏消息。'","note='脚步打断河边的闲话。香兰一路跑来，再叫李家哥哥时声音已经变了。'")])
edit('sound10',[
 ("t(21)-4.7","t(22)-4.7"),
 (" fx(16,9.57,10.81,at('s21_st3')-.06,-33,.05,.11)",""),
 (" fx(17,16.46,18.7,at('s21_st4')+.10,-36,.086,.4)",""),
 ("fx(7,.04,.89,t(22)-.42,-32,.06,.08)","fx(7,.04,.89,t(22)-.34,-34,.06,.08)"),
 ("cue(2,t(18)+31,t(21)+1.2,165,-37.4,4.5,3.7)","cue(2,t(18)+31,t(22)+.08,165,-37.4,4.5,.54)"),
 (" cue(3,t(21)-.7,t(22)+.13,57,-37.1,1.67,.38)",""),
 ("steps=dec(have(8)['path'])","""steps=dec(have(8)['path'])
 for j,(a,h) in enumerate([(3.06,3.43),(2.,2.33),(4.04,4.33),(.35,.62)]):
  x=steps[round(a*48000):round(h*48000)].copy()
  put(foley,t(22)-.87+.265*j,smooth(gain(filt(x,140,3250),-42+2.1*j),.021,.058))
 fx(14,2.48,4.32,at('s14_st6')-.43,-39.5,.29,.46)""")])
edit('deliver10',[(",'s21','s22'",",'s22'"),("'s16_st5','s21_st3','s21_st4','s22_st1'","'s16_st5','s22_st1'"),("assert not set(j['id']","assert all(not z['key'].startswith('s21_')for z in v)\n assert not set(j['id']"),("41,42,52,93","41,42,51,52,93")])
edit('publish10',[("前 3 分钟为动态画面","前 2 分 58 秒为动态画面"),("02:59.5","02:57.6"),("铁臂神鹰的往事暂留在上一剪的 S19，方便单独判断放回哪一集。","上一剪保留 S19 的身世往事和 S21 的买刀段落。"),("从灶间到鱼市","从灶间到鱼市")])
edit('web10',[("from timeline9 import *\nd=rd","from route10 import *\nd=out"),("ep02_recut_v3","ep02_river_cut"),("ep02_market_recut","ep02_river_market"),("'browser'+'9'","'browser'+'10'")])
edit('nav10',[("ep02_recut_v3","ep02_river_cut"),("nav_horizon","tenth/nav_final")])
print('done')
