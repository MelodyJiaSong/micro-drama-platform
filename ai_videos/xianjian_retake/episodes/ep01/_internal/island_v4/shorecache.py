from scout import *
import os
f=(I/'airweb2.py').read_text('utf8')
validation="""  movie=Path(q['video']).resolve()
  print('playback live',out[f.name],flush=True)
  assert sha(movie)==q['sha256']
  pg.evaluate('''()=>{let el=document.createElement("input");el.type="file";el.id="verify-input";document.body.appendChild(el)}''')
  pg.locator('#verify-input').set_input_files(str(movie))
  v.evaluate('''async v=>{let obj=document.querySelector("#verify-input").files[0];let loaded=new Promise(ok=>v.addEventListener("loadeddata",ok,{once:true}));v.preload='auto';v.src=URL.createObjectURL(obj);v.load();v.play().catch(()=>{});await Promise.race([loaded,new Promise(r=>setTimeout(r,3000))]);v.pause();if(v.readyState<2)throw Error([v.readyState,v.currentSrc,v.error?.message].join('|'))}''')
  print('cached for full seek',movie.name,flush=True)"""
f=f.replace("  assert links.count()==len(q['items'])", "  assert links.count()==len(q['items'])\n"+validation)
f=f.replace('timeout=3000','timeout=7000').replace("'seekfull_'","'seekcache_'")
exec(f)

