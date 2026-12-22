from assemble7 import *
archive=cut/'second';archive.mkdir(exist_ok=True)
for f in ['decode.json','screen.json','edl.json','sound.json','notes.json','market.mp4']:
 if not(archive/f).exists():shutil.copy2(cut/f,archive/f)
ops=options();o=ops['ep1_s16_g2'];o['filter']="scale=w='32*round(40*(1+if(lt(n,108),0.47,if(between(n,324,363),0.46*(1+cos(PI*clip((n-331)/32,0,1)))/2,0))))':h=-2:flags=lanczos:eval=frame,crop=1280:720:'trunc((iw-1280)*0.7/2)*2':0"
o['note']='老杨和逍遥先收中景，保留果摊收钱递一枚红果。离摊时镜头随他转向水面，避开多生成的一大袋苹果。'
save(cut/'notes.json',ops)
render()
