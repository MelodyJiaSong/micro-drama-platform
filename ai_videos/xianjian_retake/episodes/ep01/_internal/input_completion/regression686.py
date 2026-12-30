from code import *
edit('tools/tests/test_asset_registry.py',('    data["views"]["侧向"]=link(2)','''    with pytest.raises(ValueError,match="areaTitle"):
        Environment.model_validate({k:v for k,v in data.items() if k!="areaTitle"})
    after = {**data,"instance":"moon_after"}
    for key in ("area","areaTitle"):
        after.pop(key)
    with pytest.raises(ValueError,match="独立 Blender"):
        Environment.model_validate({**data,"variants":{"moon_after":after}})
    after["blender"] = link(8)
    assert Environment.model_validate({**data,"variants":{"moon_after":after}}).select("moon_after").blender.id=="plate8"
    data["views"]["侧向"]=link(2)'''))
from base import *
temp=d/'_internal/environment_preview'
paths=[temp/(k+'.json') for k in [*reg['environments'],'index']]
assert all(read(p).get('snapshot') for p in paths)
assert set(temp.iterdir())==set(paths+[temp/'.gitignore'])
for p in paths+[temp/'.gitignore']:p.unlink()
temp.rmdir()

