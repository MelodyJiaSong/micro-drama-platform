import requests,hashlib,zipfile,io
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
def fetch(k):
    if k=='gm':
        x=next(x for x in requests.get('https://api.github.com/repos/mrbumpy409/GeneralUser-GS/contents',timeout=40).json() if x['name'].endswith('.sf2'))
        d=requests.get(x['download_url'],timeout=180).content
        assert len(d)==x['size'] and hashlib.sha1(b'blob '+str(len(d)).encode()+b'\0'+d).hexdigest()==x['sha']
        Path(x['name']).write_bytes(d)
        Path('GS-LICENSE.txt').write_bytes(requests.get(x['download_url'].replace(x['name'],'LICENSE.txt')).content)
    else:
        x=next(x for x in requests.get('https://api.github.com/repos/FluidSynth/fluidsynth/releases/tags/v2.6.4',timeout=40).json()['assets'] if 'x64' in x['name'])
        d=requests.get(x['browser_download_url'],timeout=180).content
        assert len(d)==x['size'] and 'sha256:'+hashlib.sha256(d).hexdigest()==x['digest']
        zipfile.ZipFile(io.BytesIO(d)).extractall('fluid')
    print(k,len(d),flush=True)
with ThreadPoolExecutor(2)as ex:list(ex.map(fetch,['gm','fl']))
