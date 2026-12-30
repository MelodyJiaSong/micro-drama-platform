from code import *
p=Path("tools/tests/test_asset_registry.py")
p.write_text(p.read_text("utf8")+'''

def test_spatial_parent_and_passage_integrity():
    from tools.asset_registry import SpatialCatalog
    from types import SimpleNamespace
    empty=SimpleNamespace(assets=[],buildings={},environments={})
    def space(title,parent=None,x=0.,size=1.):
        return dict(parent=parent,title=title,kind="建筑",area=None,site=None,
                    placement=dict(origin=[x,0.,0.],size=[size]*3,yaw=0.))
    nodes={"world":space("世界",size=10.),"a":space("一","world"),"b":space("二","a")}
    data=dict(schemaVersion="environment-spaces/v1",drama="demo",units="m",nodes=nodes,passages=[])
    assert SpatialCatalog.model_validate(data).validate_assets(empty)=={}
    nodes["a"]["parent"]="b"
    with pytest.raises(ValueError,match="成环"):
        SpatialCatalog.model_validate(data)
    nodes["a"]["parent"]="world"
    nodes["b"]["placement"]["origin"][0]=2.
    with pytest.raises(ValueError,match="越界"):
        SpatialCatalog.model_validate(data).validate_assets(empty)
    nodes["b"]["placement"]["origin"][0]=0.
    data["passages"]=[dict(start="a",end="outside",kind="门",startPoint=None,endPoint=None,
                            width=None,height=None,evidence=None)]
    with pytest.raises(ValueError,match="端点"):
        SpatialCatalog.model_validate(data).validate_assets(empty)


def test_spatial_missing_state_and_unattached_room():
    from tools.asset_registry import SpatialCatalog
    from types import SimpleNamespace
    reg=SimpleNamespace(assets=[],buildings={"inn":SimpleNamespace(site="inn")},
                        environments={"bed":SimpleNamespace(instance="inn",area="bed",areaTitle="卧房")})
    space=dict(parent=None,title="客栈",kind="建筑",site="inn",area=None,placement=None)
    tree=SpatialCatalog.model_validate(dict(schemaVersion="environment-spaces/v1",drama="demo",
                                           units="m",nodes={"inn":space},passages=[]))
    with pytest.raises(ValueError,match="实例不完整"):
        tree.validate_assets(reg)
''','utf8')

