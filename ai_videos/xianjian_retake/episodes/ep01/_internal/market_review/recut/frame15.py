from inspect15 import *
i=sys.argv[1];f=raw/Path(read(raw/f'{i}.json')['norm']).name if i.isdigit()else (prior/'town.mp4' if i=='front'else out/'all.mp4')
ix=list(map(int,sys.argv[2:]));sheet('frame15_'+i,take(f,ix),[(k,str(k))for k in ix],3,395)
