"""救场白模的人工低变化判读。文件、时钟和对应关系变化后必须重新检查。"""
from book import HOME_R,M,digest,stamp,load
def adjudicate(rev,cue,k,spans,p,swords,contacts):
    if (cue,k)!=('k6003','white') or rev not in ('v007','v008') or spans!=[[181,209 if rev=='v007' else 214]]:return None
    t=M/'takes'/rev/cue
    flags={'white.mp4':'1b900422a643a08cf7be321ebef92b20188840b991098111045281ccbc5e3c38',
        'pose.csv':'6c89881babc8a636e3bb67e9eecc9a981991566179d154661ec905aa9a0914ed',
        'swords.csv':'58458ce4cfd582b2dee846151d3c8ea545e68bc2c35569f684a0e3f0226e1c69',
        'contact.csv':'8a6fe0f7b20859574feac42a1357b6a4123b313997de64af1aeda39b06f00a87',
        'quality.json':'f4ffe4e2517d760b6c6ebc9db6e868a2fee1d03addc4dc66840d361c2b636498'}
    if rev=='v008':
        flags.update({'white.mp4':'b4dc7dc53d0f7d2d699bb9fc2d81cb11217a0fb87be391c277429e9409c2c0eb',
        'pose.csv':'9156472b34c4505bc08a84f974933d5e5ee713847ce7f505793e36c45162da5d',
        'contact.csv':'f13ec4f237eafc4854a56acbac949c2761e361ce024f8ec89c9cfb2d949b2e4d',
        'quality.json':'f23458a2cba3714d4a3f625ea5c72a40cd8f64578a5881eafd2030486cf5880c'})
    assert all(digest(t/f)==h for f,h in flags.items())
    assert stamp('forest',1945)=='01:36.914' and stamp('forest',1992)=='01:38.954'
    assert all(not int(r['visible']) for r in p[177:215]) and int(p[215]['visible'])
    strip=[w for w in swords if 177<=int(w['frame'])<215]
    assert [int(s['frame']) for s in strip]==list(range(177,215))
    assert all(abs(float(s[f])-v)<.0001 for s in strip for f,v in [('tipY',-.034),('tipX',-.66),('tipZ',.012),('gripY',.866)])
    assert load(t/'quality.json')['exceptions']['spiderMargin']==[[114,176]]
    img=M/'work'/('hold8.jpg' if rev=='v008' else 'hold3.jpg')
    return dict(track=k,frames=spans,clock=digest(HOME_R/'baseline/forest/scan.csv'),files=flags,
        inspected=[154,177,181,197,209,214,215,230] if rev=='v007'else [154,177,181,197,209,214,215,216,221,227,228,229,235,242,250,283],plate=digest(img),by='作者核片，独立复审另计',
        rationale='forest F1945–1991 剑独留，F1992 人始露。查看同帧双片及轨道。U176 后无蛛，U177–214 插剑停位，U215 人入画。白模无浮尘，低变化符合停顿设计。场间留白已压缩，非原片等时。')
