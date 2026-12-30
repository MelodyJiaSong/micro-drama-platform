"""主殿失败回执已核实。统一四向接续，先出迷阵主图。"""
from axial import *
def plate():
 for k,a,p,refs,z in directions():
  if k=='palace' and a=='wide':
   record=locate(k,a,z).with_suffix('.log').read_text('utf8')
   assert all(s in record for s in ('exec-26812a56-5ef3-40c3-9a98-df5a8e9d72be','FAILED: image generation failed: connection failed','failed'))
   yield k,a,p,refs,'hd05'
 for n in 'lotusmaze:hd02 leafboard:hd01 leafride:hd01 leafturn:hd01 guardianward:hd02 mazepost:hd02 mazestart:hd01 mazeleaf:hd01 mercy:hd01'.split():yield from tasks(n)
if __name__=='__main__':
 parallel(list(plate()))
 parallel([job for c in ['leafboard','leafride','leafturn','lotusmaze'] if locate(c).is_file()for job in tasks(c+':hd01:own')])
