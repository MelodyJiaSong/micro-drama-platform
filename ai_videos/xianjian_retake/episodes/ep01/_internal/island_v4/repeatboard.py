from springboards import *
import re
for key in sys.argv[1:]:
 k='sp_'+key;f=I/'art'/(k+'.log')
 if not f.exists():continue
 s=f.read_text('utf8',errors='ignore')
 path,refs,prompt=art.jobs[k]
 if path.exists() or not ('429'in s and 'failed'in s):continue
 tid=re.findall('01a[0-9a-f-]{33}',s)[0]
 assert not list((Path.home()/'.codex/generated_images'/tid).glob('*.png'))
 art.jobs[k+'_r2']=(path,refs,prompt+'男主焦虑急切，光线保持雨后的青绿。')
 art.make(k+'_r2')
