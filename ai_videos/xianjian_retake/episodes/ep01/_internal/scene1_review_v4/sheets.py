from cut import *
movie=cache/'s1_v4.mp4'
def sheet(tag,frames,cols=4,w=310):
 expr='+'.join('eq(n\\,%d)'%i for i in sorted(set(frames)))
 vf=f"select='{expr}',scale={w}:-2,drawtext=fontfile='C\\:/Windows/Fonts/consola.ttf':text='%{{pts\\:flt}}':x=6:y=h-21:fontsize=14:fontcolor=white:box=1:boxcolor=black@0.5,tile={cols}x{math.ceil(len(set(frames))/cols)}"
 ff('-i',movie,'-vf',vf,'-frames:v','1','-q:v','2',cache/(tag+'.jpg'))
sheet('dream',[400,466,480,510,518,546,555,593,603,620,643,665,710,725,730,742,751,755,759,766,770,781,788,790,801,815,840,900,925,935,938,940])
sheet('room',[1151,1215,1233,1267,1286,1302,1320,1332,1334,1348,1359,1361,1380,1409,1416,1430,1459,1460,1466,1474,1540,1665,1826,1919,1986,2158,2218,2308,2430,2500,2545,2636])
sheet('end',[2656,2694,2710,2749,2770,2800,2822,2867,2903,2920,2940,2978])

