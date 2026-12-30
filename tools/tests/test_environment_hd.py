from copy import deepcopy
import pytest
from tools import asset_registry as ar


def link(name, i):
    return dict(id=name, version="1", sha256=f"{i:064x}")


@pytest.fixture
def catalog():
    assets=[]
    def add(key,subject,kind="image",parents=(),**extra):
        x=link(key,len(assets)+1)
        ext=dict(image="png",plan="json",geometry="blend")[kind]
        assets.append(dict(**x,category="背景",kind=kind,subject=subject,slot="alternate",
            title=key,status="candidate",sources=list(parents),path=f"ai_videos/test/{key}.{ext}",**extra))
        return x
    master=add("original","hall")
    blend=add("geometry","inn","geometry",[master])
    layout=add("plan","inn","plan",[blend])
    photos={}
    for i,name in enumerate(ar.VIEWS):
        proof=dict(provider="codex_imagegen",operation="image_gen",instance="inn",view=name,
                   width=1672,height=941,requestId=f"{i:032x}")
        photos[name]=add("photo"+str(i),"hall",parents=[photos["正向"]] if i else [],photo=proof)
    env=dict(instance="inn",layout=layout,deck="homes",card="hall",title="客栈大堂",
             area="hall",areaTitle="大堂",master=master,
             views=photos,materials=["木"],anchors=["长柜台"],blender=blend,simulation="粗模",
             limitations="待核对",status="pending")
    level=dict(site="inn",title="客栈",state="基准",layout=layout,blender=blend,scene="inn",cameras={"hall":"a"})
    return dict(schemaVersion="drama-assets/v2",drama="test",assets=assets,packages=[],
                buildings={"inn":level},environments={"hall":env})


def test_pending_hd_requires_a_slot_even_for_missing_image(catalog):
    ar.Registry.model_validate(catalog)
    home=catalog["environments"]["hall"]
    home["views"]["广角空间总览"]=None
    assert "待补 Codex 高清图 · 广角空间总览" in ar.Registry.model_validate(catalog).environments["hall"].gaps()
    home["status"]="current"
    with pytest.raises(ValueError): ar.Registry.model_validate(catalog)
    home["status"]="pending"
    del home["views"]["广角空间总览"]
    with pytest.raises(ValueError): ar.Registry.model_validate(catalog)


@pytest.mark.parametrize("field,value",[("provider","blender"),("width",1024),("height",640),
                                        ("view","正向"),("instance","room")])
def test_invalid_photo(catalog,field,value):
    catalog["assets"][-1]["photo"][field]=value
    with pytest.raises(ValueError): ar.Registry.model_validate(catalog)


def test_disallow_direct_and_indirect_blender_reference(catalog):
    for n in [3,4]:
        invalid=deepcopy(catalog)
        invalid["assets"][n]["sources"]=[catalog["buildings"]["inn"]["blender"]]
        with pytest.raises(ValueError): ar.Registry.model_validate(invalid)


def test_states_share_one_site_but_have_distinct_projects(catalog):
    h=catalog["environments"]["hall"]
    v={k:deepcopy(x) for k,x in h.items() if k not in ("area","areaTitle")}
    v.update(instance="after",views=dict.fromkeys(ar.VIEWS))
    h["variants"]={"after":v}
    project=link("afterproject",19)
    catalog["assets"].append(dict(catalog["assets"][1],**project,subject="after",
                                  path="ai_videos/test/after.blend"))
    v["blender"]=project
    layout=link("afterplan",20)
    catalog["assets"].append(dict(catalog["assets"][2],**layout,subject="after",sources=[project],
                                  path="ai_videos/test/after.json"))
    v["layout"]=layout
    after=dict(catalog["buildings"]["inn"],scene="after",blender=project,layout=layout,state="打斗后")
    catalog["buildings"]["after"]=after
    ar.Registry.model_validate(catalog)
    after["blender"]=catalog["buildings"]["inn"]["blender"]
    with pytest.raises(ValueError): ar.Registry.model_validate(catalog)
    after["blender"]=link("another",21)
    with pytest.raises(ValueError): ar.Registry.model_validate(catalog)
    after["blender"]=project
    catalog["assets"][-2]["path"]=catalog["assets"][1]["path"]
    with pytest.raises(ValueError,match="独立"): ar.Registry.model_validate(catalog)


def test_home_requires_area_and_title(catalog):
    del catalog["environments"]["hall"]["area"]
    with pytest.raises(ValueError,match="area"): ar.Registry.model_validate(catalog)


def test_fake_codex_record_is_not_a_receipt(tmp_path,catalog):
    item=ar.Registry.model_validate(catalog).assets[-1]
    log=tmp_path/"ai_videos/test/_internal/request_log.md"
    log.parent.mkdir(parents=True)
    log.write_text("",encoding="utf8")
    with pytest.raises(ValueError,match="回执"):
        ar.check_photo(tmp_path,item)
