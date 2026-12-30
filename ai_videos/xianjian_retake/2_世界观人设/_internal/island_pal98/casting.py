from axial import *
def newservice():
 # The preceding three requests returned explicit failure (network lookup), never replace unknown work.
 for k,v,p,im,z in directions():
  if k!='palace'or v=='plan':continue
  last=locate(k,v,z)
  log=last.with_suffix('.log').read_text('utf8')
  if last.exists()or 'failed'not in log or 'No such host'not in log:continue
  yield k,v,p,im,'hd05'
def stonepeople():
 k='guardianward'
 yield k,'front',standard+'背景湖面和小桩阵保留。将错误的武将雕像整尊替换为灰青岩石刻的中国古代守阵力士。传统寺院石刻比例，高约两米，质地斑驳。头顶挽小圆髻，额头光洁，仪态肃穆，身姿健壮。无盔无冠，完全没有盔甲！上身贴身石质薄衣无袖，腰围斜垂披帛，衣摆刚刚盖膝。双脚分开，赤足，双臂和拳头自然垂在身体两侧，手中空无一物。绝对不能有盾、刀枪剑棍、武器、盔甲、大氅。站在直径三点六米的同一八角磐石台中央，这一座是背对镜头的！看见背部和腰后帛结。台左接一道窄而直的灰色石梁，没有护栏。石梁与台顶齐平。石台侧面为三层交错砌筑的暗灰方石，面层铺天然褐色碎砾。',[locate(k)],'hd02'
 k='mazepost'
 yield k,'front',standard+'近处白色睡莲和错落的小型青灰石桩、远山雾色保持。画面中间的低八角台直径3.6米，台边镶石条，铺满细小杂色卵砾。去掉原有台面上的多条砖缝，只有正中央嵌一方踏砖，边长1.24米，四块方砖紧靠成规整二乘二方阵，石缝是一道等长十字，砖凉灰暗色、无光。桩侧有竖向窄浅槽、灰白风化与湿苔，台面和石桩顶大致等高。',[locate(k)],'hd02'
if __name__=='__main__':parallel(list(newservice())+list(stonepeople()))