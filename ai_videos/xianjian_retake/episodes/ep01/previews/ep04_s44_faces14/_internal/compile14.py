from pathlib import Path
z=Path(__file__).resolve().parent
p=z/'pack.py'
s=p.read_text('utf-8-sig')
s=s[:s.index(" prefix='写实")]+s[s.index(' faces={'):]
s=s[:s.index("   prefix+=")]+s[s.index('   continue'):]
s=s[:s.index('  prefix+=')]+""" from directions import build,VERSION
 plan['schemaVersion']=VERSION
 build(n,shot,g,refs,faces,d['items'][n-1])
 prefix=g['prefix']
"""+s[s.index(' assert len([r for r in refs'):];p.write_text(s,'utf8')
p=z/'preflight.py';p.write_text(p.read_text('utf8').replace('link.update(source=', 'link.update(requireSchema=True,source='),'utf8')
