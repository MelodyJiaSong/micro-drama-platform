from role import *
make('reverse','''局部修改第二张横向16:9剧照最左边前景虚化的蓝色发带与后脑。第一张是发饰的依据。请让画面左缘被裁去大部分的女孩后脑上显出浅蓝色细发带与一小簇精致的白色小珠花，依然虚焦，同样幅度地遮挡。保持原构图，不要露出年轻女子的脸。绝不修改焦点中祖母的面容、视线和表情，完全保留光影、构图、景深和色彩。无文字。''',[sheet,root/rows[471]['orig']])
if (w/'reverse.png').exists():
 ff('-i',w/'reverse.png','-vf','scale=816:460,crop=816:459:0:0:exact=1','-frames:v',1,get(471))
 ff('-i',get(471),'-vf','scale=460:-2',w/'reverse.jpg')
