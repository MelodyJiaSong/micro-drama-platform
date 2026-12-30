"""One finite pass over unissued stills. All failures and pending work are held for inspection."""
import sys,traceback,re
import effect_stills as fx, care_cinema as care, exchange_stills as du
from cinema import home
from release import stage

def frames(n):
    if n in fx.poses:
        main=fx.peaks[n]
        for t in fx.poses[n]:
            if t!=main:yield (t,'Wide')
        if n in (1007,1011,1014):yield main,'Wide_Body'
        for label in fx.angles:yield main,label
    elif n in du.peaks:
        for t in du.beats[n]:
            if t!=du.peaks[n]:yield t,'Wide'
        for label in du.angle:yield du.peaks[n],label
    else:
        for b in care.keys(n):
            if b!=care.peaks[n]:yield b,'Wide'
        yield care.peaks[n],'Wide_Body'
        for label in care.angles:yield care.peaks[n],label

def draw(n,b,label,ver):
    if n in fx.poses:fx.make(n,b,'Wide' if label=='Wide_Body' else label,ver,label=='Wide_Body')
    elif n in du.peaks:du.make(n,b,label,ver)
    else:care.capture(n,b if label=='Wide'else label,ver)
def fresh(n,b,label):
    name=f'{label}_{b:04}'
    return not any((home/f'stills/k{n}').glob('g*/'+name+'.txt')) and not any((stage(n)/'cinema').glob('g*/'+name+'.png'))
def run(ids):
    failures=0
    for n in ids:
        for b,label in frames(n):
            if not fresh(n,b,label):continue
            try:draw(n,b,label,'g01')
            except Exception as exc:
                print('核对回执后才可接续',n,b,label,repr(exc),flush=True)
                if isinstance(exc,RuntimeError):
                    failures+=1
                    if failures>=2:return
                if isinstance(exc,FileNotFoundError) and n==1012:break
            else:failures=0
if __name__=='__main__':run(list(map(int,sys.argv[1:])))
