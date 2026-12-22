from b_next import *
review=ep/'previews'/'bend_review_s1';imgs=review/'_internal/frames'
imgs.mkdir(exist_ok=True,parents=True)
names=['双脚踏稳，绕过石笋','岩柱挡住了弯后的出口','避开落石，剑锋擦上外壁']
notes=['前脚在剑身中段，后脚在护手前。转弯时两脚一起压低。','入弯只看见前方透亮。绕过柱子，才发现碎石正在封口。','他贴外弯避开石块，收剑时已经没有横向余量。']
def route(k):
 def tone(n):return '#f7ce8a' if n==k else '#879799'
 def alpha(n):return 1 if n<=k else .15
 curve=['M 75,275 C 195,270 190,438 360,438','M 360,438 C 521,438 487,248 680,249','M680,249 C 815,246 817,456 981,448 L1088 442']
 content=''.join(f'<path d="{c}" opacity="{alpha(n)}" stroke="#e7c17b" stroke-width="8" stroke-linecap="round" fill="none"/>'for n,c in enumerate(curve))
 path=[(227,369,42),(557,304,-43),(891,418,31)][k]
 return f'''<main><svg viewBox="0 0 1280 720" xmlns="http://www.w3.org/2000/svg">
 <rect width="1280" height="720" fill="#0f1c22"/>
 <text x="68" y="62" fill="#a1bbbf" font-size="21" letter-spacing="3">洞内俯视　 /　走位示意 　　0{k+1}  /  03</text>
 <text x="68" y="132" font-size="47" fill="#fff7e8" font-weight="600">{names[k]}</text>
 <g transform="translate(0,27)">
 <path fill="#233941" d="M0 169H1280V517L1170 493L1115 435L956 466L823 405L683 377L558 528L510 550H0V393L152 489L325 503L480 447L546 347L650 376L761 346L1014 358L1097 308L1235 332L1280 346V164H0Z"/>
 <path fill="#344950" d="M251 250L294 211L375 235L399 277L345 356L263 331Z M452 523L497 421L623 314L696 342L773 480L710 541Z"/>
 <path fill="#20353d" d="M285 258L327 239L372 265L346 316L304 311Z M521 476L582 375L624 350L684 376L703 421L641 469Z"/>
 <path stroke="#729c9f" stroke-width="4" fill="none" d="M53 213Q135 181 194 230 M48 332Q86 338 118 377 M745 208Q901 217 1040 260" />
 <path d="M966 467L1098 453L1128 466L1160 378L1228 389L1280 363V555H982Z" fill="#506066"/>
 <path d="M1004 458L1088 442L1145 451L1168 407" fill="none" stroke="#bac7c4" stroke-width="3"/>
 <path d="M705 245L1117 248" stroke="#89d4ce" stroke-width="4" stroke-dasharray="9 8" opacity="{alpha(1)}"/>
 <g opacity="{alpha(1)}" fill="#e18767">
 <path d="M855 229L899 175L936 216L928 251L887 270Z M934 290L945 253L983 252L1000 296L967 323Z M913 281L934 299L915 322L880 298Z M978 210L1020 239L1010 265L982 241Z"/>
 </g>
 {content}
 <g transform="translate({path[0]} {path[1]}) rotate({path[2]})">
 <path d="M-62 -12H74L108 0L74 12H-62Z" fill="#c2dedb" stroke="#091318" stroke-width="2"/>
 <path d="M-103 0H-62" stroke="#d4624d" stroke-width="9"/><path d="M-62 -22V22" stroke="#dfc28d" stroke-width="6"/>
 <rect x="-50" y="-8" width="37" height="16" rx="6" fill="#111b1f"/><rect x="6" y="-8" width="37" height="16" rx="6" fill="#111b1f"/>
 </g>
 <g font-size="23" fill="#dce6e4"><text x="55" y="238">水幕</text><text x="296" y="283">石笋</text><text x="580" y="432">岩柱</text>
 <text x="1052" y="226">出口</text><text x="862" y="357" fill="#f9ab86" opacity="{alpha(1)}">落石</text><text x="1058" y="510">外壁斜缝</text></g>
 </g>
 <path d="M66 604H1214" stroke="#496068" stroke-width="1"/>
 <text x="68" y="665" font-size="27" fill="#ffdda8">{notes[k]}</text>
 </svg></main>'''
def frames():
 movie=root/read(ep/'previews/s1_x48_cut/preview.json')['video']
 for n,t in [(2,36.05),(3,41.09),(4,44.76),(5,46.02),(6,47.25)]:
  run(['ffmpeg','-nostdin','-loglevel','error','-y','-ss',t,'-i',movie,'-frames:v',1,'-q:v',2,imgs/f'st{n}.jpg'])
 with sync_playwright()as pw:
  b=pw.chromium.launch(channel='chrome')
  p=b.new_page(viewport={'width':1280,'height':720})
  for i in range(3):
   p.set_content('<meta charset="utf-8"><style>body{margin:0;font-family:"Microsoft YaHei UI",sans-serif}svg{display:block}</style>'+route(i))
   p.screenshot(path=str(imgs/f'turn{i}.png'))
  b.close()
if __name__=='__main__':frames()
