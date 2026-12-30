from vortexvoice import *
defs=invoke('GET /openapi.json',dict(purpose='定位白模配音原单可恢复的回执接口'),lambda:mc.request('GET','/openapi.json',timeout=30))
save(d/'public.json',defs)
print([key for key in defs.get('paths',{}) if any(k in key for k in ['history','jimeng','job','recover','query','artifact'])])
