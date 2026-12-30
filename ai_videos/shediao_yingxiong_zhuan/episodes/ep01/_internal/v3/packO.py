"""本集试映 · 复用已验过的处理步骤，把输出与上次的表演分开保存。"""
from pathlib import Path
import hashlib
_parent=Path(__file__).with_name('packM.py')
assert hashlib.sha256(_parent.read_bytes()).hexdigest()=='714866b5edc42ab8e8b8574f9a4fda16f7c196cfdfff1c2525908e6669c01d7e'
_stage=_parent.read_text("utf8")
_stage=_stage.replace('from reelsM import','from reelsN import')
_stage=_stage.replace("V/'sets'/pl/'cinema","alternate(pl)/'cinema")
_stage=_stage.replace("verify=V/('matchX.py'","verify=V/('matchDeal.py'if pl=='deal' and pl in nuit else 'matchNuit.py'if pl in nuit else'matchX.py'")
_stage=_stage.replace(" if sid=='d18'and k=='6':return"," if pl in nuit and sid in ('e23','e24')and k=='6':return '病榻枕上仰卧'\n if pl in nuit and sid=='f05'and k=='8':return '门边稻草上屈膝'\n if sid=='d18'and k=='6':return")
_stage=_stage.replace('from reelsN import','from reelsO import')
_stage=_stage.replace("verify=V/('matchDeal.py'","verify=V/('matchO.py' if pl in atelier else 'matchDeal.py'")
_stage=_stage.replace('铜钱从两指间滑进敞开的袋口，袋子由另一只手托住。','铜钱从郭啸天指间滑到木盘，张十五托盘，铜钱跳一下再停。')
exec(compile(_stage,str(_parent),"exec"))
