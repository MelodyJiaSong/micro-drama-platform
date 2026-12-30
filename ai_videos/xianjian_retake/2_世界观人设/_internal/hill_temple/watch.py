from test_builds import *
if __name__=='__main__':
    name=sys.argv[1]
    groups=sys.argv[2].split(',')
    for k in groups:
        run('rescout.py',['_build/'+k+'_probe.blend',k,'_build/'+name,736,9,*sys.argv[3:]],name+'_'+k+'_dailies')

