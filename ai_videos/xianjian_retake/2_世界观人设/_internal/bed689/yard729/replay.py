from pathlib import Path
import sys,json,hashlib
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
import walk, scout690
walk.w=scout690.w=root
save=root.parents[2]/'..'/'0_research/game_capture/_internal/_internal/s020_s119/ch23/before370.rpg'
def run(tag,seq,maps=(5,4)):
    walk.run(tag,seq,checkpoint=save,maps=maps)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if __name__=='__main__':
    before=sha(save)
    run('entry95',['2','2','0','0','0','2','2','0','0','0'])
    run('entry94',['1','2','2','0','0','0'])
    run('cross',['000','000','000','000','333','222','111','111','000','111','000'])
    run('wing',['11','11','11','11','11','11','11','00','00','00','00','33','33','33'])
    (root/'source.json').write_text(json.dumps({str(p.resolve()):sha(p)for p in [save,Path(walk.__file__),Path(scout690.__file__),walk.p/'pal_rec.exe']},indent=2,ensure_ascii=False),'utf8')
    scout690.sweep('yard729',save,[],5,(95,17),lambda xy: 81<=xy[0]<=108 and 14<=xy[1]<=34)
    assert before==sha(save)
