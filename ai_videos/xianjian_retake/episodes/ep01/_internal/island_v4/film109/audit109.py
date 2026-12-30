from common109 import *
from audience109 import review
k=sys.argv[1]
if k=='take':
 refs=[W/'G10.jpg',W/'G11.jpg']
 p=W/'takes.json';save(p,dict(files=[read(W/k/'video.json')for k in keys],frames=[sha(r)for r in refs]))
 q='独立审看两段新生成的实拍风格镜头。按行时间递增，左上角为秒数。看这些原片抽帧，核查正面艰难格挡风咒、喊后抢步前跃重劈、大妖何时倒下、前后各自站位和可剪性。只评画面，声音由主剪另核。说明动作或空间问题的实际严重度，有何可行剪辑建议。开头写通过或退回并给1-5分，300字内。仅看附图，不访问其他数据和工具。'
else:
 refs=[W/'cutA.jpg',W/'cutB.jpg',W/'cutC.jpg']
 p=W/'final.json'
 q='你是独立观众。只按图中成片的抽帧判断这场渡海救亲遇险的戏从船到最后大妖倒下能不能看明白。看方向和连续性，特别是小妖从树下经过少年身后、硬挡风和冲跳一刀。不要宣称听过声音，指出还会影响理解的硬伤、可改进之处。首行给通过或退回，1至5分及具体证据，300字内。不运行工具。'
review(k,p,q,refs)
