from breezerefs import *
import viewer
d=rd(T/'dispatch.json')
viewer.directory=R/d['work']
viewer.work=T
brief=(viewer.directory/'review.txt').read_text('utf8')+'\n只给独立投拍意见，不使用工具，不改文件。'
viewer.ask('cold_'+d['hash'],brief,[R/f for f in d['files']if f.endswith('.jpg')])

