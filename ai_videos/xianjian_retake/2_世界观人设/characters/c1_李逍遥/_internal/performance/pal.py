"""Run a single c1 save copy with the local project recorder. No save edits, no story scripts."""
import sys, shutil, time, subprocess, os,json,re,datetime,shlex
from pathlib import Path
from build_input import home,repo,src,sha
from PIL import Image
from collections import Counter
game=repo/'Pal98'
g=repo/'ai_videos/xianjian_retake/0_research/game_capture/_internal'
def source(s):
    if s=='new':return None
    if Path(s).is_file():return Path(s).resolve()
    if s.startswith('@'):
        return home/'takes'/s[1:]/'2.rpg'
    if s.startswith('G'):return g/s
    tag,file=s.split('/')
    directory=next((p/tag for p in (g/'_internal/field220',g/'_internal/s020_s119',g/'_internal/s120_s219') if (p/tag).is_dir()))
    return directory/(file+'.rpg')
def snap(folder):
    data=(folder/'screen.pal').read_bytes()
    im=Image.frombytes('P',(320,200),data[1024:])
    im.putpalette(bytes(value for i,value in enumerate(data[:1024]) if i%4!=3))
    im.convert('RGB').resize((640,400),0).save(folder/'screen.png')
def prepare(name,save,zone,original=False):
    assert re.fullmatch(r'[a-zA-Z0-9_-]+',name)
    folder=home/zone/name
    folder.mkdir(parents=True,exist_ok=False)
    exe=home/'runtime/meter/c1_meter04.exe' if original=='meter' else src/'pal_rec.exe' if original else home/'runtime/c1_keys03.exe'
    data=home/'runtime/data'; data.mkdir(exist_ok=True)
    hashes={}
    for path in game.iterdir():
        if path.suffix.lower() in ('.mkf','.msg','.dat'):
            private=data/path.name
            if not private.exists():shutil.copyfile(path,private)
            hashes[path.name]=sha(private)
            assert sha(path)==hashes[path.name]
            os.link(private,folder/private.name)
    if save:
        assert save.is_file() and save.suffix.lower()=='.rpg' and (g in save.parents or home in save.parents or game in save.parents)
        shutil.copyfile(save,folder/'1.rpg')
    receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'take':name,'owner':'c1','edition':'98 柔情版','source':save.relative_to(repo).as_posix() if save else 'new','save_sha256':sha(save) if save else None,'exe':exe.relative_to(repo).as_posix(),'exe_sha256':sha(exe),'resources':hashes}
    return folder,exe,receipt
def finish(folder,receipt,rc,raw,verbose=True):
    receipt.update(rc=rc,finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    for key in receipt['resources']:
        p=folder/key
        if p.exists() and p.samefile(home/'runtime/data'/key):p.unlink()
    if (folder/'screen.pal').is_file():snap(folder)
    rows=(folder/'events.tsv').read_text('ascii').splitlines()
    keys=[r.split('\t') for r in rows]
    if not rows:print('no events')
    if verbose:
        print(folder.name,'pid',receipt['pid'],'rc',rc,'ms',keys[-1][0] if rows else '-', 'frames',keys[-1][-1] if rows else '-')
        for line in raw.splitlines():
            if line.startswith(('@','p0','p1','p2','z','>','=')):print(line)
        print(' '.join(f'{r[0]} {r[5]} {r[6]},{r[7]},{r[8]}' for r in keys if r[5] in ['player','foemagic','foe','result','learn','battle','reset','invalid','suspend','stop','key_error','equip','missing','back','cast'])[:2400])
    files={p.name:sha(p) for p in folder.iterdir() if p.name in ('events.tsv','frames.dat','inputs.txt','2.rpg','1.rpg','console.txt','screen.png')}
    receipt['files']=files
    (folder/'capture.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),'utf8')
    if receipt['source']!='new':assert sha(repo/receipt['source'])==receipt['save_sha256']
def inputs(s):
    lines=['V1','R','?']
    for token in shlex.split(s):
        if token.startswith(':'):lines.extend(':'+ch for ch in token[1:])
        elif token.startswith(('A','B','U','E','H')):lines.append(token.replace(',',' '))
        elif token=='done':lines.extend(['S2','P','?'])
        else:lines.append(token)
    return '\n'.join(lines+['Q',''])
def run(name,savename,keys,zone='takes',original=False,verbose=True):
    save=source(savename)
    folder,exe,receipt=prepare(name,save,zone,original)
    text=inputs(keys)
    (folder/'inputs.txt').write_text(text,'ascii')
    with (folder/'stderr.log').open('wb') as err:
        proc=subprocess.Popen([str(exe),str(1 if save else 0),'0'],cwd=folder,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,creationflags=subprocess.CREATE_NO_WINDOW)
        receipt['pid']=proc.pid
        try:raw=proc.communicate(text.encode('ascii'),timeout=110)[0].decode('utf8','replace')
        except subprocess.TimeoutExpired:
            proc.kill();raw=proc.communicate()[0].decode('utf8','replace');print('TIMEOUT')
    (folder/'console.txt').write_text(raw,encoding='utf8')
    finish(folder,receipt,proc.returncode,raw,verbose)
    if proc.returncode:
        print((folder/'stderr.log').read_text('utf8',errors='replace')[-380:])
    return folder
if __name__=="__main__":
    name,save,*args=sys.argv[1:]
    run(name,save,' '.join(s for s in args if not s.startswith('--')),'trials' if '--test' in args else 'takes',('meter' if '--meter' in args else '--base' in args), '--brief' not in args)
