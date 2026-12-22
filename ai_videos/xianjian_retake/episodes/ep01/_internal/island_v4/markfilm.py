from edit3 import *
o=rd(T/'edit.json')
marks={
'23_g1':([0,4.5,149/24,12.32],'病床前 转头看大夫 一直瞒着你 多少钱都行'),
'27_g1':([0,5.7,7.4,9.42],'交代六处阵眼 通路 你怎么知道的 孝心'),
'27_g2':([0,4.17,6,9.33,11.12],'另一颗药 瘴气 救婶心切 我相信你 吞药接锤'),
'32_g1':([0,1.88,5,8.5,9.75,11.29,12.73,14.29,16.8,19.42,21.96],'林间小径 咬一口果子 觉察异动 叶下的眼睛 回身防备 刀光挡住花粉 落果 肩伤 气疗术 眼神稳住 树后探看'),
'33_g1':([0,2,5.375,8.17,10.17,14.5],'落果 藤梢卷起 大妖守路 挥刀退向树干 身后有树 寻找空隙'),
'33_g2':([0,1.83,4,7.67,11.21],'越过树枝 贴身交锋 掌心聚气 破开包围 林尽见水'),
'34_g1':([0,5.13,8.63,13,17.2],'莲池迷阵 试踩厚荷叶 踏上石台 第一击 落进水中'),
'35_g1':([0,3.4,6.46,8.71,11.46],'握紧锤柄 看准落点 第二击 借叶渡水 第三击'),
'36_g1':([0,1.21,2.71,4.25,5.84],'回身举锤 第四击 另一处石台 第五击 取走灵符'),
'37_g1':([0,2.76,5.25,7.33,10.92],'走近最后一座 第六座石像 锤头特写 最后一击断锤 桃林通路'),
'38_g1':([0,3.4,6.5,10,13.35],'走出石门 桃花水岸 回看 来处的动静 仙灵洞天'),
'40_g2':([0,3,7.7,13,17.66,20.08],'她像我的爹娘 那你呢 一个人带大 和我一样 跟我来 石径另一端'),
'41_g1':([0,7.08,12.4,16.21,21.71],'莲池石桥 趁姥姥不在 要拜观音吗 怕她回来 走进石室'),
'42_g1':([0,3,6.17,13.79],'水中光影 莲花 俯身看倒影 好清的水'),
'43_g1':([0,7.6,12.3,16,18.05],'灵儿回来了 紫金丹 道谢 真当我是仙女 菩萨娘娘'),
}
for e in o['entries']:
 k=e['key'][5:]
 if k not in marks:continue
 ts,labels=marks[k];mm=[x for x in o['markers']if x['key']==e['key']]
 assert len(ts)==len(mm)==len(labels.split()),(k,mm)
 for x,t,txt in zip(mm,ts,labels.split()):
  x['frame']=e['start']+round(24*t);x['title']=x['title'].rsplit(' · ',1)[0]+' · '+txt;x['detail']=txt
for j,x in enumerate(o['markers']):
 x['stop']=o['markers'][j+1]['frame'] if j+1<len(o['markers'])else o['frames']
 assert x['stop']-x['frame']>=9,x
print(len(o['markers']),flush=True)
wr(T/'edit.json',o)
wanted={(q['frame']+q['stop'])//2:q['shot']for q in o['markers']}
p=subprocess.Popen(['ffmpeg','-v','error','-threads','5','-i',str(T/'picture.mp4'),'-filter_threads','3','-vf','scale=480:270','-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE)
for j in range(o['frames']):
 b=p.stdout.read(480*270*3)
 if j in wanted:cv2.imencode('.webp',np.frombuffer(b,np.uint8).reshape(270,480,3),[cv2.IMWRITE_WEBP_QUALITY,86])[1].tofile(str(T/'thumbs'/(wanted[j]+'.webp')))
assert p.wait()==0
print('ready')
