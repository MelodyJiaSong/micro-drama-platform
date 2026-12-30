"""与实际差分及首审逐项对照后签发栏目。单次出具，未通过或依据已变的项目不可继承。"""
from rollover735 import *
from pathlib import Path
def verify_records():
    d=load(ROOT/'两版依赖实测.json')
    for k,worker in NEW.items():
        p=unique(worker)
        assert load(p/'start.json')['area']==k and (p/'sealed.json').is_file()
        assert sha(p/'blind.md')==dict(hill='90defb969248517fda42f4abb548013f5f17f8f541262508dbd1eab8d3d8281f',
            temple='49b02853dfbc50a2ea27c7319cf639c59e4536fa429ab0e88773221933a6c4fe',
            shrine_hall='4823e3c987a4702b335c61de66e4a66814cd94d2fce88ec8a8194d9c140dc46e')[k]
        assert not (p/'offered.json').exists()
    assert d['hill']['walk']['unchanged'] and d['hill']['layout']['changed']==['materials']
    assert not d['hill']['anchors']['changed'] and not d['hill']['layout']['cameras']
    assert d['hill']['walk']['cells']==5855 and d['hill']['walk']['neighbours']==10930
    assert not set(['石井','枯木','矮几','白瓶','浅盘'])-set(d['temple']['anchors']['same'])
    assert not d['temple']['body']['accessChanged'] and d['temple']['walk']['cells']==3140
    assert d['shrine_hall']['walk']['cells']==382 and d['shrine_hall']['walk']['neighbours']==699
    assert d['shrine_hall']['anchors']['changed']==['西墙矮方木件']
    assert d['shrine_hall']['walk']['landingSame']and d['shrine_hall']['walk']['unchanged']
    assert len(d['shrine_hall']['wood']['stations'])==4
    assert all(r['station']['turn']for r in d['shrine_hall']['wood']['stations'])
    assert all(d[k]['body']['sameStations']and d[k]['body']['sameEnvelope']for k in NEW)
    assert d['joint']['vertices']==604 and d['joint']['samples']==445 and d['joint']['error']==0
    return d
keep={
 'hill':{
   1:'原实机路线、连接和地标格未改，山径五向沿用相同原件。修订只影响原有植株的细部连接和表面表现，路向与出现关系不变。',
   2:'5855 个格点、10930 条邻边、落地面、相机、人体站位和原始尺度未变。走格和静态包络逐项相等。'},
 '@hill':{1:'同一实机依据下两条山道、主岔、草药格、路牌和出入口均在原处，照片和实例标识不变，连接端点复测一致。',
   2:'两版山径可通行格、相邻边、相反方向的遮挡测试和全套站位未换位置，接缝复算相同。'},
 'temple.court':{3:'石井、枯木、矮几、白瓶、浅盘的锚点不变。井、几、瓶、盘的静态触及记录逐项相同。台阶和窗的修改列入还原、空间、光影与可用性复测。'},
 '@temple':{},
 'temple.hall':{2:'正殿尺寸、机位、六扇格窗占用、敞门净宽净高与通道实测一致，382 格及 699 条邻边、旧站位与落地面未变。补件位于原阻挡格，另核邻位及动作可用性。'}}
notes={
 'hill':'接触面和色泽同时修改，家具道具、材质、画面、静态触及及全套新文件复查。',
 '@hill':'工程重存、植物与湿地改动、新版联景及简化级需按实例重开，连同下载与呈现检查。',
 'temple.court':'平台外沿、下层落差、窗板暗缺、正向取景与五张定装变化，覆盖全部受影响栏目。',
 '@temple':'内外同一实物，平台、格窗、补件、门光与定装联动，实例全部重查。',
 'temple.hall':'灯、龛、炉与短脚木件涉及实机、物件细节、触及与遮挡。朝门方向、格窗、晨光、相邻素材和工程版本一并复核。'}
actions={
 'h08_v2_hill':'按花穗和叶柄交接位置补接两种药草，按叶片方向重做表面。降低路面整片反光，保留零散亮石和浅洼。重开并测过草药位置、两档光线与路面亮度。',
 'h08_v2_court':'补齐台面及四周的落差，按同一西中窗复原两处暗缺，重测门洞与窗扇。重拍外坪五方向并统一门外横路、井和山嘴。取正殿同版的两灯一匾、六窗、单碗、像前烛座与偏西门光联查。',
 'h08_743_hall':'实机另走西墙 13 个停步点，按倒灯和断栏间的阻挡格补矮方木件，逐脚贴合砖高并增加四个转身检查点。重制炉耳、牌面纹饰和陶像面部。五向定装复核窗数、倒匾、残灯、烛与碗所在层级及门光方向。'}
if __name__=='__main__':
    verify_records()
    assign(keep,notes,actions)
