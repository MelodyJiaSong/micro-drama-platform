from maps import *
reg=json.loads((e/'_internal/reference_use.json').read_text('utf8'))
sheet=Image.new('RGB',(900,1000))
for k,p in enumerate([p for ver in ['palace_v3','palace_v2'] for name in ['palace','palaceincense','palacereverse','vow','hallway','morning','path','forest','landing','stonegate','courtyard'] for p in (art/'background/xianling'/ver/name).glob('*.png')]):
 print(k,p.stem,'blocked' if sha(p) in reg['review'] else 'ok')
 im=Image.open(p);im.thumbnail((225,125));sheet.paste(im,(225*(k%4),125*(k//4)))
sheet.crop((0,0,900,625)).save(w/'options.jpg')
