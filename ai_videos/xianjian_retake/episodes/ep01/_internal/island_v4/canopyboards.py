from canopyreview import *
embark()
print([(r['id'],round(r['t'],2)) for r in scene()[16:]])
