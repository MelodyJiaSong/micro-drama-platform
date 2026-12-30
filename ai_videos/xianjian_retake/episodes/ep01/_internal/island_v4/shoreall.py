from scout import *
f=(I/'airweb2.py').read_text('utf8')
f=f.replace("timeout=3000","timeout=13000").replace("pg.set_default_timeout(15000)","pg.set_default_timeout(30000)").replace("if not pos%25:print('seeking',pos,flush=True)","if not pos%10:print('seeking',pos,flush=True)")
exec(f)

