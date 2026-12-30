from code import *
p=Path(__file__).with_name('trails688.py')
s=p.read_text('utf-8-sig').split('jobs=')[0].replace("out=dest/f.parent.name","out=dest/label").replace("shutil.copyfile(f.parent/'1.rpg',tmp/'1.rpg')","if slot:shutil.copyfile(startfile,tmp/'1.rpg')").replace("'1','0'","str(slot),'0'").replace("in '!?Q'","in '?Q'").replace("in 'ABCEGHKLMRSU'","in '!ABCEGHKLMRSU'").replace("if i<len(cmds)-3 and (not c.startswith('G') or (i+t)%3==1):continue","if c.startswith('!') and t:continue").replace("start=sha(f.parent/'1.rpg')","start=sha(startfile) if slot else 'boot'")
exec(s)
for label,slot,f,startfile in [('boot',0,g.parent/'G001/r01/raw/inputs.txt',None),('upper',1,g.parent/'G002/r01/raw/inputs.txt',g.parent/'G001/r01/raw/1.rpg'),('rooms',1,g/'dec19_inn/inputs.txt',g.parent/'G002/r01/raw/2.rpg')]:
 for i in (0,1):run((f,i))

