"""本组唯一路径选择，不为同一地点的不同目的复制母工程。"""
from spatial import HERE,SITES
import os
REV='m09' if os.environ.get('XJ_HILL_M09_730')=='1' else 'm08'
if os.environ.get('XJ_HILL_M10_730')=='1':REV='m10'
if os.environ.get('XJ_HILL_M11_730')=='1':REV='m11'
PICKS={'m01':{'hill':'m01','temple':'m01'},'m02':{'hill':'m01','temple':'m02'},'m03':{'hill':'m03','temple':'m03'}}
PICKS['m04']={'hill':'m04','temple':'m04'}
PICKS['m05']=dict(hill='m05',temple='m05')
PICKS['m06']=dict(hill='m06',temple='m06')
PICKS['m07']=dict(hill='m07',temple='m07')
PICKS['m08']=dict(hill='m07',temple='m08')
PICKS['m09']=dict(hill='m09',temple='m09')
PICKS['m10']=dict(hill='m09',temple='m10')
PICKS['m11']=dict(hill='m11',temple='m11')
def version(area,cut=REV):
    return PICKS[cut][SITES[area]]
def stage(area,cut=REV):
    return HERE/version(area,cut)
def master(area,cut=REV):
    return stage(area,cut)/(SITES[area]+'.blend')
def layout(area,cut=REV):
    return stage(area,cut)/(SITES[area]+'_layout.json')
