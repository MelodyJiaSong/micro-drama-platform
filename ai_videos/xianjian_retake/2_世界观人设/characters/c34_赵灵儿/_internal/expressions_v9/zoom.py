from testsetup import *
html=read('gallery.html') if False else (folder/'gallery.html').read_text(encoding='utf8')
html=html.replace('</style>',"""
#expressions{justify-content:center;gap:5px;margin:0 auto 10px}#expressions button{font-size:13px;padding:3px 8px}
#stage .tile{display:block;overflow:hidden;width:min(82vw,67vh);height:min(82vw,67vh);position:relative}
#stage.pair .tile{width:min(42vw,65vh);height:min(42vw,65vh)}
#stage .tile img{width:100%;height:100%;max-width:none;max-height:none}
#stage.zoom .tile img{position:absolute;width:200%;height:200%;left:var(--dx);top:var(--dy)}
@media(max-width:700px){#stage.pair .tile{width:min(80vw,30vh);height:min(80vw,30vh)}#expressions button{font-size:12px;padding:3px 5px}}
</style>""").replace('<div id="stage">','<nav id="expressions"></nav><div id="stage">')
html=html.replace('function pop(indices){',"""
function detail(k){
 stage.classList.toggle('zoom',k!==4);
 stage.style.setProperty('--dx',k%2?'-100%':'0%');
 stage.style.setProperty('--dy',k>1?'-100%':'0%');
 document.querySelectorAll('#expressions button').forEach((b,i)=>b.setAttribute('aria-pressed',k===i));
}
['正脸','右上','左下','笑容','四格'].forEach((v,i)=>{let b=document.createElement('button');b.textContent=v;b.onclick=()=>detail(i);$('#expressions').append(b)});
function pop(indices){
 if(!dialog.open)detail(4);
""").replace('target="_blank"><img src="\'+path(i)','target="_blank"><span class="tile"><img src="\'+path(i)').replace('alt="查看原图">','alt="查看原图"></span>')
write('gallery.html',html)
b=(folder/'browser.py').read_text(encoding='utf8')
b=b.replace("  pg.screenshot(path=str(work/f'pair{wid}.jpg'))","""  for idx in range(5):
   pg.locator('#expressions button').nth(idx).click()
   assert pg.locator('#stage .tile').count()==2
   assert pg.locator('dialog').evaluate("(d)=>d.scrollWidth<=d.clientWidth+2")
   if idx==0: pg.screenshot(path=str(work/f'pair{wid}.jpg'))""")
write('browser.py',b)

