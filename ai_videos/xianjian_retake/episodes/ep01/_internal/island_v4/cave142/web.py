from pathlib import Path
w=Path(__file__).resolve().parent
s=(w.parent/'cave141/checksign.py').read_text('utf-8-sig').replace('ep03_sign141','ep03_peach142').replace('for j in [1,2,0]:','for j in [*range(1,16),0]:').replace('timeout(9000)','timeout(42000)').replace("v.evaluate('v=>v.play()');","page.get_by_role('button',name='Seedance 镜头与参考',exact=True).click();v.evaluate('v=>v.play()');")
exec(s)
