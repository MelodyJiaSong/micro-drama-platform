from pathlib import Path
w=Path(__file__).parent
s=(w/'browser_test.py').read_text('utf8')
s=s.replace("   if n=='B':",'''   if n=='joined':
    assert video().evaluate('v=>v.paused')
    t=video().evaluate('v=>v.currentTime')
    button('下一帧')
    pg.wait_for_timeout(240)
    assert abs(video().evaluate('v=>v.currentTime')-t-1/24)<.001
    button('上一帧')
    pg.wait_for_timeout(240)
    assert abs(video().evaluate('v=>v.currentTime')-t)<.001
    print("frame stepping OK",flush=True)
    pg.locator('.sr-motion-images summary').click()
    pg.locator('.sr-motion-images').scroll_into_view_if_needed()
    wait('[...document.querySelectorAll(".sr-motion-images img")].filter(im=>im.naturalWidth>0).length===4')
    assert pg.locator('.sr-motion-tools a').count()==1
    pg.locator('.sr-motion-images summary').click()
   if n=='B':''')
s=s.replace("if r.status>=400 else None","if r.status>=400 and not (r.status==404 and r.url.endswith('%2Ffilming.json')) else None")
s=s.replace("  print('OK',report,errors,flush=True)","  assert not errors,errors\n  print('OK',report,errors,flush=True)")
exec(compile(s,'browser_test.py','exec'))

