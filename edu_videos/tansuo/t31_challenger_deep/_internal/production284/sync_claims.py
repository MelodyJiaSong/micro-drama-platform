import json
from pathlib import Path

TOPIC=Path(__file__).resolve().parents[2]
path=TOPIC/'claims.json'
data=json.loads(path.read_text(encoding='utf-8'))
mapping={'G01':['l03','l22'],'G02':[],'G03':['l23','l24'],'G04':['l02','l24'],'G05':['l06'],'G06':[],'G07':['l17'],'G08':['l17','l30','l31'],'G09':[],'G10':['l17'],'G11':[],'G12':[],'G13':['l33'],'G14':['l34'],'BIO01':['l06'],'BIO02':['l08'],'BIO03':['l08','l09'],'BIO04':['l11','l29'],'BIO05':['l18'],'BIO06':['l18'],'BIO07':['l20'],'BIO08':[],'BIO09':['l27'],'BIO10':['l29'],'BIO11':[],'BIO12':[],'BIO13':['l29'],'BIO14':['l31']}
for claim in data['claims']:
 if claim['id'] in mapping:claim['lines']=mapping[claim['id']]
new=[
 {'id':'VIS01','claim':'多波束声呐使用声波往返时间测深，多个测量经处理可形成三维水深地图。近底高分辨调查与已有区域底图是不同尺度，数据采集和处理不能冒充瞬间照亮整个海沟。','source':'https://oceanexplorer.noaa.gov/technology/sonar-multibeam/','sources':['VS01'],'lines':['l02','l24'],'visual':'调查过程加速示意，局部数据与区域地图区分','do_not_say':'蓝光扫描整片海沟后立刻得到全海深高精度三维地图','status':'pending_independent_delta_review'},
 {'id':'VIS02','claim':'2016年NOAA在Enigma海山约3700米拍到Crossota水母。触手伸展和停悬姿态提示可能伏击捕食，原片未记录成功捕获；这是马里亚纳区域另次调查，不是挑战者深渊底部。','source':'https://www.noaa.gov/stories/beauty-in-motion-jellyfish-thats-turning-heads','sources':['VS02'],'lines':['l12','l14','l15'],'visual':'以原始形态参考做科学重建；人工灯照颜色不当作自发光','do_not_say':'该水母在10.9公里底部被本艇发现，或视频确认捕食成功','status':'pending_independent_delta_review'},
 {'id':'VIS03','claim':'本期三维区域地形使用官方ETOPO2022综合栅格导出与等距投影近似，栅格样点不等于原始声呐回波。当前图采用3倍纵向显示，且最小样本约10581米不能代表10935米极值或本次真实即时测量。','source':'https://www.ncei.noaa.gov/products/etopo-global-relief-model','sources':['VS03'],'lines':[],'visual':'ETOPO2022来源、纵向×3常驻标识；10935米只据另一精测研究解释，不能伪装由此模型读出','do_not_say':'模型为原始回波点云或万米最深点精测','status':'pending_independent_delta_review'}
]
for claim in new:
 claim['as_of']='2026-12-06'
 if claim['id'] not in {c['id'] for c in data['claims']}:data['claims'].append(claim)
for id,title,url in [('VS01','NOAA Multibeam Sonar',new[0]['source']),('VS02','NOAA Crossota at Enigma Seamount',new[1]['source']),('VS03','NOAA ETOPO Global Relief Model',new[2]['source'])]:
 if id not in {s['id'] for s in data['sources']}:data['sources'].append({'id':id,'title':title,'url':url,'as_of':'2026-12-06','source_type':'institutional_primary','read_status':'read','read_scope':'正文；本期来源补充与下载证据见_internal/production283/visual_sources.json及production284/bathymetry/prepared.json'})
data['visual2_status']='Current dialogue line mapping updated; new VIS01–VIS03 pending independent delta review.'
path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print('Mapped current dialogue claims and added three visual-research claims.')
