from pathlib import Path
import json,os,shutil
H=Path(__file__).parent;M=H.parent/'lotus_full118'
src=lambda name:(M/name).read_text('utf8')
def put(name,text):(H/name).write_text(text,'utf8')
s=src('build.py').replace('水阵 · 118','水阵 · 119')
s=s[:s.index('   offsets=[(57.29')]+(H/'pickup.src').read_text('utf8')+'\n'+s[s.index('  elif n<=75:'):]
s=s.replace('6:.54,7:.71,29:.53,30:.53,31:.88,32:.39','6:.54,7:.71,29:.53,30:.784,31:.278,32:.39')
put('build.py',s)
for name in ['export.py','main.vert','main.frag','linktest.py','movie.py','reopen.py','contact.py','served.py','opt.py','grid.py','check_pair.py','checkweb.py','realtime.py']:
 put(name,src(name).replace('lotus_full118','lotus_seed119').replace('双层三维预演','雪莲子'))
put('raster.py',src('raster.py').replace("str(H/'.cache')","str(H.parent/'lotus_full118'/'.cache') if (H.parent/'lotus_full118'/'.cache').exists() else str(H/'.cache')"))
put('.gitignore',src('.gitignore')+'\n/models.json\n')
(H/'both').mkdir(exist_ok=True)
for i in range(1,4944):
 if 1418<=i<=1752:continue
 name=f'f{i:04}.png'
 if not(H/'both'/name).exists():os.link(M/'both'/name,H/'both'/name)
