"""Resume only missing photographed beats. An issued prompt, even without a receipt, prevents a second call."""
import sys
import care_cinema as care
from progress import present

def run(ids):
    for n in ids:
        main=care.peaks[n]
        anchor=care.card(n)/f'cinema/g01/Wide_{main:04}.png'
        if not anchor.is_file() or anchor not in list(present(n)):
            print(n,'缺已取回的主视觉，暂缓衍生图',flush=True)
            continue
        for tag in [b for b in care.keys(n) if b!=main]+list(care.angles):
            label=f'Wide_{tag:04}' if type(tag)==int else f'{tag}_{main:04}'
            if (anchor.parent/(label+'.png')).exists() or (care.home/f'stills/k{n}/g01/{label}.txt').exists():
                print(n,'保留',label,flush=True)
                continue
            try:
                care.capture(n,tag)
            except Exception as exc:
                print(n,label,'核实本次回执后再接续',repr(exc),flush=True)
                break

if __name__=='__main__':
    run([int(z) for z in sys.argv[1:]])
