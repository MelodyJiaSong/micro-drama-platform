"""复用同栋工程的跨门检测，每个房间另起独立实机路线和五向定装。"""
from pathlib import Path

extras={
 'sickbed':{'门外向内看':'threshold','床畔反向':'bedside','门槛等身排演':'blockdoor','绕椅等身排演':'blockturn','床边等身排演':'blockreach'},
 'hall':{'柴房出门':'from_store','梯前两门':'from_stair','账台细节':'counter','东侧茶桌':'east','回看南门':'return'},
 'loft':{'西侧梯口':'landing','东向卧房':'toward_bed','西廊':'west','回廊转角':'cross'},
 'kitchen':{'砖廊入内':'walk'},
 'inn':{'门额与雨檐':'lintel','洗衣处':'wash'},
}
angles=dict(zip(['正向','反向','侧向','广角空间总览','俯视布局'],['front','reverse','side','wide','plan']))
dimensions=['比例与方位','陈设与用途','相邻空间','动作与机位','材质与光色','画面连续性']
observations={
 'sickbed':[
 '大娘的卧房在一楼，略宽于进深。桌、床、盆花都靠东，门内西侧的空场留给多人进出。模型范围约 9.08 × 7 米，尺寸由游戏格数、家具和门宽换算。',
 '一张方桌，一把木椅，桌面留壶与碗。西墙前后两柜。床侧矮柜上是盆花，下方一盏低灯。床幔和枕头参考 EP02，灯罩编法及格窗纹样以近景定装为准。',
 '南面两扇格门打开，门外是灰砖大堂。出门向东是柴房，往西到上楼的木梯。卧房在一楼，没有借用逍遥卧房的楼板和暗口。',
 '等身替身高 1.77 米。检查跨门槛、绕过椅背、靠近床边、前倾探手及三处转身。门口斜向全身机位会被门扇遮挡，拍入室先在门外取正，再向东跟随。',
 '保留灰砖、木梁和暗朱格扇。北边四扇窗透光，瓦面和树影入景。沿用 EP02 的棕红被面、淡米色帷帐和暗木色床框。连续拍摄按定装的窗影与桌边受光。',
 '保留游戏的东北床区，按 EP02 已拍机位把床身沿东墙纵放。门口向东北取景能同时看见床和桌。反打时桌退到画左，门外露出大堂。实景灯笼罩材与模型有细微差别。'
 ]
}
movies={'sickbed':'EP02 李大娘病榻','hall':'余杭客栈大堂 · 已拍片段','inn':'余杭客栈门前 · 已拍片段'}
def assemble(card,meta,R,m,d,read,ref,er,tree):
 home=meta.environments[card]
 assert home.instance=='yuhang'
 key='yuhang.'+card
 root=m/'inspection'
 def still(pose):
  folder='plans_yuhang' if pose=='plan' else 'house_yuhang'
  return ref(root/folder/(card+'_'+pose+'.jpg'))
 comparisons={n:still(shot)for n,shot in angles.items()}
 details={n:still(shot)for n,shot in extras.get(card,{}).items()}
 game=R/'game'/('walkable_'+card+'.json')
 survey=read(game)
 ckpt=ref(d/survey['checkpoint'])
 assert ckpt['sha256']==survey['sha']
 measurements=dict(survey=ref(game),evaluation=ref(m/('yuhang_survey_'+card+'.json')),traversal=ref(m/'yuhang_through.json'))
 if card=='sickbed':measurements['blocking']=ref(m/'yuhang_blocking_sickbed.json')
 footage=[]
 if card in movies:footage.append(dict(**ref(R/'film'/(card+'.jpg')),title=movies[card],alignment=ref(R/'film'/(card+'.json'))))
 return dict(schemaVersion=er.RULE,space=key,instance='yuhang',project=home.blender.sha256,layout=home.layout.sha256,spatial=er.spatial_fingerprint(tree,key),viewFiles={n:v.sha256 for n,v in home.views.items()},comparisons=comparisons,details=details,footage=footage,measurements=measurements,checkpoint=ckpt,observations=dict(zip(dimensions,observations[card],strict=True)),limits='依据实机、写实定装和整楼工程核对静态空间。真实尺寸和道具用法中无法辨明的部分为本片设定。采样不代表动态动作安全。正式取景另按镜头核对。')

