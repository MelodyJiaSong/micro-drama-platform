from cut import *
def replace(src):
 a=src.index("lift=panel")
 b=src.index("dust=segment",a)
 return src[:a]+"""lift=panel('rise',17,(2.21,2.12),.306,.645,'撑床沿的手和膝盖受力，给起身一个支点。')
straight=segment('g5',34,67,'切到逍遥压低的脑袋，跟着他抬身。婶婶的拾剑动作全程在画外。',"crop=624:352:'600+50*max(0,1-n/10)':'max(0,178-5.55*n)',scale=1280:720:flags=lanczos,eq=saturation=0.915:brightness=0.003:contrast=1.006,colorbalance=rm=-0.007:bm=0.009")
glance=segment('g5',102,123,'接新的双人机位，先交代站位，再顺婶婶的视线找木剑。','eq=saturation=0.915:brightness=0.003:contrast=1.006,colorbalance=rm=-0.007:bm=0.009')
wood=segment('v8',1844,1873,'顺视线落到柜边的木剑上。','crop=880:495:0:48,scale=1280:720:flags=lanczos')
"""+src[b:].replace("point(34,wood","point(35,straight,'站直身子','逍遥撑起身子，抬头看向婶婶。')\n  point(36,glance,'一个眼神','婶婶往柜边看了一眼。')\n  point(34,wood")
if __name__=='__main__':
 ns={'__file__':str(here/'cut.py'),'__name__':'alt'}
 exec(replace((here/'cut.py').read_text(encoding='utf8')),ns)
 shots=[cut(item) for item in ns['edl'] if 1333<=item['at']<1460]
 (cache/'alt.txt').write_text(''.join("file '"+f.name+"'\n" for f in shots),encoding='ascii')
 ff('-f','concat','-safe',0,'-i',cache/'alt.txt','-c','copy',cache/'alt.mp4')
 exec((here/'sheets.py').read_text(encoding='utf-8').split("sheet('dream")[0])
 movie=cache/'alt.mp4'
 sheet('alt',[0,26,27,43,44,48,54,62,68,75,76,77,84,96,98,125],4,350)

