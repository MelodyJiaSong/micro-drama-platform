from assemble7 import *
def change():
 work=cut/'first';work.mkdir(exist_ok=True)
 for f in ['edl.json','screen.json','decode.json','sound.json','notes.json','market.mp4']:
  if not(work/f).exists():shutil.copy2(cut/f,work/f)
 ops=options()
 def setfilter(k,v,why):
  r=ops['ep1_s'+k];r.update(filter=v,note=r['note']+why)
 def mirror(x,w,h,y,start,end):
  return ("split[orig][fore];[fore]crop=%d:%d:'%s':%d,hflip,format=yuva420p,geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='255*clip(min(min(X,W-X),min(Y,H-Y))/14,0,1)'[lay];[orig][lay]overlay=x='%s':y=%d:enable='between(n,%d,%d)'")%(w,h,x,y,x.replace('n','(n-1)').replace('tru(n-1)c','trunc'),y,start,end)
 strip1=mirror("620",92,96,244,1,215)
 x="2*trunc((if(lt(n,476),552+(n-441)*0.48,if(lt(n,519),569+(n-476)*1.16,619+(n-519)*0.36)))/2)"
 y="2*trunc((if(lt(n,520),329-(n-441)*1.12,240-(n-520)*0.416))/2)"
 strip2=mirror(x,98,116,888,442,623).replace(":888,hflip",":'"+y+"',hflip").replace(":y=888:",":y='"+y.replace('n','(n-1)').replace('tru(n-1)c','trunc')+"':")
 setfilter('8_g3',"hflip=enable='between(n,344,440)',"+strip1+','+strip2,'回身的中景校正店巾。两人洗衣的远处单独校正后景，不改变两名街坊的位置。')
 for key in ('11_g2','12_g1','14_g1'):setfilter(key,'hflip','整段调整画面左右方向，保持右肩白巾。')
 ops['ep1_s10_g1'].update(trim=[1,519],note='人物转虚前先过到秀兰家的门口，丁伯的最后一句留在画外。')
 ops['ep1_s11_g1'].update(trim=[0,496],note='开场三秒多先听到丁伯说完，秀兰才接话。')
 save(cut/'notes.json',ops)
if __name__=='__main__':change()
