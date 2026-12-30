from make import *
def page():
 html=(refs/'index.html').read_text(encoding='utf8')
 html=html.replace('白衣试镜','蓝白试装').replace('第十轮','第十一轮').replace('赵灵儿 · 白衣玉簪','赵灵儿 · 仙灵岛').replace('LY11-20.zip','LY21-30.zip').replace('String(k+11)','String(k+21)').replace('按住看原照','按住看白衣')
 html=html.replace('<a href="overview.jpg"', '<a href="source.png" target="_blank">最初原照</a><a href="overview.jpg"').replace('<img src="source.png" alt="白衣玉簪原照"><span class="label">原照 · 白衣玉簪</span>','<img id="white" alt="白衣试镜"><span class="label" id="before"></span>')
 html=html.replace('let i=0',"""let i=0,left=false
 const original=k=>'LY'+(k+11)""").replace("i=(k+10)%10;","i=(k+10)%10;q('white').src=original(i)+'.png';q('before').textContent=original(i)+' · 白衣玉簪';").replace("if(modal.open)zoom(false)","if(modal.open)zoom(left)").replace("function zoom(src){","function zoom(src){left=src;").replace("'source.png'","original(i)+'.png'").replace("'白衣原照'","q('before').textContent").replace("'原照 · 白衣玉簪'","q('before').textContent")
 html=html.replace('原图与新图用相同的裁切范围。','左侧为白衣底图，右侧为同角度换装照。').replace('下载十张原图','下载十张换装照')
 html=html.replace('};pick(0)',"""};const initial=labels.findIndex((_,k)=>location.hash==='#'+id(k));pick(initial<0?0:initial)""").replace('if(modal.open)zoom(left)',"""if(modal.open)zoom(left);if(location.protocol!=='file:')history.replaceState(null,'','#'+id(i))""")
 html=html.replace('<footer>', '<footer><p>试装细节　LY21 是短比甲，LY22–24 和 LY27 加了蓝腰封，LY25 的衣摆较长。LY29 有四对盘扣，LY30 使用花形盘扣。珠花位置略有不同。</p>')
 return html

