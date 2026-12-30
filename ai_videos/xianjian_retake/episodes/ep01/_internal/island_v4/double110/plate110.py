from common110 import *
from PIL import Image,ImageDraw
B=R/'Pal98/_capture';sys.path.insert(0,str(B));import replay as game
from frames import Frames
L=I/'lotus110';L.mkdir(exist_ok=True)
rec=read(B/'route.json')
def go(label):
 d=game.newfolder(L/label);q=game.Quest(d,0,True)
 rows=[];tiles=[*range(237,265)]
 def step(j,tok):
  q.send(f'K{j}');a=q.time;x,y=q.x,q.y;lm=len(q.moves);begin=len(q.log)
  if tok:q.run(tok)
  q.send('P');path=d/(str(j)+'.png');game.readpic(d).convert('RGB').save(path)
  log=q.log[begin:];r=dict(j=j,op=tok,start=a,end=q.time,before=[x,y],after=[q.x,q.y],sc=q.scene,events=log,moves=q.moves[lm:],dialogue=game.summarize(log,350),objects={k:q.e.get(k)for k in tiles},hammer=q.inv.get(279,0))
  rows.append(r);save(L/(label+'.json'),rows)
  if j in [198,199,200,201,210,239,247] or j>500:print(label,j,tok,q.scene,q.x,q.y,q.time,r['objects'][263],r['dialogue'][:54],flush=True)
 try:
  moves=[]
  for j,(key,acts,_)in enumerate(rec[:199]):moves.extend(['K'+str(j)]+acts)
  q.send(game.compress(moves));assert q.scene==18
  step(198,'')
  for j in range(199,248):
   if j==199 and label in ['five','six']:
    step(698,'g1024:912');step(699,'w12')
   if j==199 and label=='test':
    for jj,tok in enumerate(['244','w6','244','w3'],700):step(jj,tok)
   if label in ['test','five'] and j in [238,239]:continue
   if label=='test' and j==210:
    for jj,tok in enumerate(['~247','~248','~236','~248','~247'],710):step(jj,tok)
   if j==247 and label=='five':
    step(731,'g1024:912');step(732,'w20')
    break
   if j==247 and label=='six':
    step(741,'w18');step(742,'263')
    break
   if label=='test' and j==247:
    step(730,'~263')
    break
   if j in (200,215,219,226,231,238) and label=='clear':step(800+j,'w10')
   step(j,rec[j][0].lstrip('~'))
 finally:
  q.close()
  im=Image.new('RGB',(7*166,122*((len(rows)+6)//7)))
  for i,z in enumerate(rows):
   c=i%7*166;r=i//7*122;im.paste(Image.open(d/f"{z['j']}.png").resize((164,102)),(c,r))
   ImageDraw.Draw(im).text((c,r+102),str(z['j'])+' '+z['op'],fill='white')
  im.save(L/(label+'.jpg'),quality=95)
  f=Frames(d);print(f.n,f.ts[-1],len(f.logs),flush=True);f.close()
if __name__=='__main__':
 for label in sys.argv[1:]:go(label)

