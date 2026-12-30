"""分地点串行使用 Cycles，摄影机、俯视、逐镜投影与细部节点。"""
from screenings import render,load,run,sys,SITES,TITLES,ANG
from edition import version,REV,stage
def one(k):
    ver=version(k);folder=stage(k)
    for label in ['walk','lenses']:
        assert load(folder/f'{k}_{label}.json')['issues']==[]
    for name,part,shots,width,samples in [
        ('views','scout',[card+'_'+angle for card in TITLES if SITES[card]==k for angle in ANG],1920,36),
        ('story','details',('temple_topology gate_cross broken_wood well_side southern_bend structure rear east_cut altar_detail lateral_walk ceramics'if k=='temple'else'hill_topology town_edge slope_sign branch_high herb_violet herb_vermilion').split(),1440,28)]:
        render(name,k,ver,ver+'/'+part,shots,width,samples)
    for mode in ('alternate','panorama'):
        run('weather.py',[k,mode],ver+'_'+k+'_'+mode,4)
if __name__=='__main__':
    for k in sys.argv[1:]:one(k)
