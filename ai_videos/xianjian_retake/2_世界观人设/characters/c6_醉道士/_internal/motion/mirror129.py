"""同版应用的只读排查入口。测试回执单独保留，不能替代正式站核验。"""
import sys
from urllib.error import URLError
import nav129 as n
import nav_live129 as live
import formal129 as f

def inspect_mirror(which='first',shard='0/1'):
    mirror=n.NAV/'mirror'
    config=mirror/'server.json'
    if not config.is_file():raise SystemExit('未启动本轮仅供排查的只读实例。正式站检查用 formal129.py。')
    server=f.load(config)
    port=server['port']
    static=f.ROOT/'projects/ai_video_management/apps/api/static/index.html'
    assert 15000<port<55000 and server.get('readOnly') and server['index']==f.digest(static)
    site='http://127.0.0.1:'+str(port)
    try:
        with n.urllib.request.urlopen(site+'/',timeout=60) as r:
            assert r.geturl()==site+'/' and r.read()==static.read_bytes()
    except (URLError,TimeoutError) as exc:
        raise SystemExit('未启动或无法连接本轮只读实例。正式站检查用 formal129.py。') from exc
    # 只在本进程改目标。沿用正式登记，另存辅助检查，不复制临时栏。
    f.local=live.local=site
    f.lib=site+f.lib.removeprefix(n.HOST)
    f.store=mirror/'visits-panel'
    f.store.mkdir(parents=True,exist_ok=True)
    f.run(which,shard)

if __name__=='__main__':
    if len(sys.argv)<2 or sys.argv[1]!='formal':
        raise SystemExit('仅支持 formal 只读核验。所有资料已在醉道士正式目录。')
    inspect_mirror(*sys.argv[2:])
