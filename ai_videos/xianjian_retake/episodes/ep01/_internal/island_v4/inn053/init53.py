from pathlib import Path
p=Path(__file__).parent
s=(p.parent/'lotus_take115/gate115.py').read_text('utf-8-sig')
s=s[s.index('def send(k):'):].replace("P['groups']","groups").replace("P['model']","read(plan)['model']")
with (p/'gate53.py').open('a',encoding='utf8')as f:f.write('\n'+s)
s=(p.parent/'lotus_take115/jobs115.py').read_text('utf-8-sig').replace('gate115','gate53').replace('verify(True)','verify()').replace('time.sleep(58)','time.sleep(85)')
(p/'jobs53.py').write_text(s,encoding='utf8')
