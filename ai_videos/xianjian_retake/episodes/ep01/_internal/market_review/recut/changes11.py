from pathlib import Path
rd=Path(__file__).resolve().parent
def change(old,new,subs):
 s=(rd/(old+'.py')).read_text('utf8')
 for a,b in subs:
  assert a in s,a
  s=s.replace(a,b)
 (rd/(new+'.py')).write_text(s,'utf8')
change('route10','route11',[
 ("out=rd/'tenth'","out=rd/'finish'"),
 ("sound(0,49,331,[1])","seg(1,4,27,extra=7)\n sound(0,49,329,[1])"),
 ("seg(0,194,331)","seg(0,194,329)"),
 ("sound(1,172,270,[4,5],delta=15)","sound(1,172,270,[4,5],delta=10)"),
 ("seg(1,16,46,extra=7);seg(1,187,213)","seg(1,47,68,extra=7);seg(1,183,209)"),
 ("shot(7,'要新鲜的');seg(1,213,270)","shot(7,'要新鲜的');seg(1,209,270)"),
 ("sound(10,57,499","sound(10,27,499"),
 ("seg(10,57,163)","seg(10,27,163)"),
 ("seg(10,349,365);seg(10,14,84,extra=11)","seg(10,349,367);seg(10,14,82,extra=11)"),
 ("sound(13,18,669","sound(13,2,669"),
 ("seg(13,18,56)","seg(13,2,56)"),
 ("crop(864,290,34)","crop(992,230,34)"),
 ("sound(2,100,452","sound(2,110,452"),
 ("seg(2,100,323)","seg(2,110,323)"),
 ("sound(3,1,264,[10,11]);seg(3,1,181)","seg(3,56,77,crop(640,96,360))\n sound(3,1,264,[10,11]);seg(3,1,181)"),
 ("seg(4,217,239)","seg(4,219,241)"),
 ("sound(7,6,138,[19]);seg(7,6,138)","sound(7,2,138,[19]);seg(7,2,138)"),
 ("sound(7,177,285,[20]);seg(7,177,285)","sound(7,168,285,[20]);seg(7,168,285)"),
 ("sound(16,141,232,[57]);seg(16,103,142,crop(512,16,432))","sound(16,148,232,[57]);seg(16,106,138,crop(544,10,410))"),
 ("seg(16,180,232,crop(768,128,0))","seg(16,180,232,crop(864,122,0))"),
 ("seg(16,16,142,extra=16)","seg(16,27,139,extra=16)"),
 ("seg(17,14,121,crop(1152,56,0))","seg(17,14,121,crop(1024,130,0))"),
 ("seg(17,337,383,crop(992,160,0))","seg(17,337,383,crop(896,176,0))"),
 ("sound(14,5,436,[48,49,50]);seg(14,5,89)","sound(14,30,436,[48,49,50]);seg(14,30,89)"),
 ("seg(14,522,574);seg(14,9,68,extra=14)","seg(14,522,562);seg(14,12,50,extra=14)"),
 ("if key=='s18_st1':label=", "if key=='s22_st3':note='听到李大娘三个字，逍遥眉头一紧，急忙向香兰追问。'\n   if key=='s18_st1':label="),
 ("if key=='s21_st4':label=", "if key=='s18_st11':note='逍遥瞥向水面，转身踏上石岸，向街口走去。'\n   if key=='s21_st4':label=")
])
change('sound10','sound11',[
 ("from route10","from route11"),("i==14 and a==5","i==14 and a==30"),("i==16 and a==141","i==16 and a==148"),
 ("st=at('s7_st6');y=dec(have(7)['path'],.24,2.25)","""st=at('s7_st6');y=dec(have(7)['path'],2.12,1.82)
 put(foley,0,smooth(gain(filt(dec(have(7)['path'],0,1.84),86,11200),-33.5),.14,.72))"""),
 ("fx(2,3.3,5.76,at('s8_st5')-1.3,-39,.45,.73)","fx(2,4.48,6.59,at('s8_st5')-.76,-35.4,.39,.47)"),
 ("y=dec(have(16)['path'],.6,5.43)","y=dec(have(16)['path'],1.02,4.7)"),
 ("fx(16,9.57,12.19,start+1.56,-31.8,.09,.16)","fx(16,9.92,11.995,start+1.74,-36.9,.16,.2)"),
 ("(t(14)-1.1,0,4.4,-41),(at('s14_st7')-.23,.27,4.4,-38),(t(18)-.64,3.6,3.14,-41),(at('s18_st8')-.84,1.9,4.06,-38),(t(22)-4.7,.7,5.14,-39)","(t(14)-1.2,4.54,2.34,-42.6),(at('s14_st7')-.46,0,5.7,-40.3),(at('s18_st8')-.44,4.27,2.52,-44.3)"),
 ("fx(14,2.48,4.32,at('s14_st6')-.43,-39.5,.29,.46)","fx(14,2.78,4.59,at('s14_st6')-.23,-43,.38,.52)"),
 (" cue(3,0,t(11)+2.52", " cue(3,0,t(11)+2.52")
])
s=(rd/'sound11.py').read_text('utf8')
s=s[:s.index(' cue(3,0,t(11)')]+''' # Let each musical phrase finish. The well starts with cloth and water alone.
 cue(1,.38,18.65,1.4,-40.6,.99,3.3,2740)
 cue(3,15.85,t(8)+1.07,71,-37.9,3.8,6.4)
 cue(2,at('s8_st5')+.48,t(9)+1.2,115,-39.9,4.32,3.85)
 cue(3,t(9)-1.2,at('s16_st6')-.87,207,-38.1,3.46,4.4)
 cue(2,at('s16_st6')+.1,t(14)+2.22,6.15,-37.1,4.15,4.53)
 cue(4,t(14)+2.55,t(18)+5.45,.34,-41.3,4.68,5.6,2150)
 cue(3,t(18)+3.14,t(22)+.14,158,-38.7,4.73,1.73)
 cue(2,t(22)+7.58,n/48000,185,-40.6,2.29,1.01,1140)
 # Reduce music a little while someone speaks, retaining natural pauses.
 mask=np.ones(n,'float32')
 for c in o['cues']:
  mask[max(round((c['a']-.19)*48000),0):round((c['b']+.18)*48000)]=0
 music*=(.77+.34*uniform_filter1d(mask,64611))[:,None]
 sf.write(out/'score.wav',music,48000,subtype='FLOAT')
 sf.write(out/'location.wav',foley,48000,subtype='FLOAT')
 sf.write(out/'dialogue.wav',d,48000,subtype='FLOAT')
'''+s[s.index(' z=d+foley+music;'):]
(rd/'sound11.py').write_text(s,'utf8')
change('deliver10','deliver11',[('from route10','from route11')])
change('listen10','listen11',[("parent/'tenth'","parent/'finish'")])
change('review10','review11',[('from route10','from route11'),('screen10_','screen11_')])

