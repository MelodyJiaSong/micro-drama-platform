from pathlib import Path
import bpy as b,sys,json
from mathutils import Vector as V
F=Path(__file__).parent/'oval6/flow48';sc=b.context.scene;log=json.loads((F/'positions.json').read_text())
b.context.preferences.filepaths.save_version=0
source=(F.parents[1]/'ovalopenfinish.py').read_text('utf8')
source=source[source.index('# Separate stripped'):]
source=source.replace('1009','2017').replace('1007','2015').replace('range(-12,13))/25','range(-28,29))/57').replace('5.46','5.47')
exec(source)
