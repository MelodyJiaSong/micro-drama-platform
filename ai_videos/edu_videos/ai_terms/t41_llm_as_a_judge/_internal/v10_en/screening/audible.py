from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as p:
    b=p.chromium.launch(channel="msedge")
    t=b.new_page()
    t.goto(sys.argv[1])
    t.wait_for_function("document.querySelector('audio')?.duration>0",timeout=5000)
    t.evaluate("""()=>{window.ctx=new AudioContext();window.an=ctx.createAnalyser();ctx.createMediaElementSource(audio).connect(an);an.connect(ctx.destination);document.addEventListener('click',()=>ctx.resume(),{once:true})}""")
    t.click('#start')
    t.wait_for_function("audio.currentTime>.3 && !audio.muted && audio.volume>0",timeout=5000)
    for k in [0,t.evaluate('Math.floor(S.length/2)'),t.evaluate('S.length-1')]:
        t.evaluate('k=>jump(S[k].start+.35)',k)
        t.wait_for_function('!audio.seeking && audio.readyState>=3')
        values=t.evaluate("""async()=>{let a=new Float32Array(an.fftSize),v=[];for(let i=0;i<16;i++){await new Promise(r=>setTimeout(r,50));an.getFloatTimeDomainData(a);v.push(Math.sqrt(a.reduce((x,y)=>x+y*y,0)/a.length))}return [audio.currentTime,Math.max(...v)]}""")
        print(k+1,values,flush=True)
        assert values[1]>.005
    print(t.evaluate('[audio.duration,audio.muted,audio.volume]'))
    b.close()
