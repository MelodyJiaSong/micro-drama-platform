"""按空镜实拍方位重选夜景。全程通过项目图片请求日志。"""
from backlot import film,VIEWS,load,HERE,at
from picture import shoot,look,write
def fresh(n,version,description):
    data=film()[n];c=data['camera'];k=data['instance']
    path='plates/'+data['shot']+version
    basis=k+'/'+VIEWS[k][data['source']]
    dest=HERE/'photo'/path/'camera.json'
    if dest.exists():assert load(dest)==c
    else:write(dest,c)
    x,y,z=c['eye']
    detail=f"同一座山、相同树种、湿度和时辰，换到指定拍摄点，必须是与参考图有明显区别的新构图。全幅36毫米传感器，焦距{c['lensMm']:g}毫米，镜头离地{z-at(k,x,y):.2f}米，焦点距离{data['focusMetres']:.2f}米。"
    shoot((path,look+detail+description,[basis]))
NIGHT='近海江南山林的三更，青灰低云蒙着夜空。远处和近处都没有可见的月亮、太阳、圆盘、发光点或镜头光斑。冷色的夜间散射天光，呈现阔叶青冈绿叶、潮湿页岩、潮湿灰褐色土粒的细节。'
JOBS={
'4c':(4,'c',NIGHT+'相机位于老树下向北仰拍，深褐粗枝和深绿色青冈叶片从上缘与左上角探入，中央及中上部留出大面积云层暗纹丰富的灰蓝夜空，右侧从右下角大约35度角斜入覆盖着蕨类、青苔与老树根的片岩山壁，山壁顶部是几棵疏密变化的林木。画幅中绝对看不到路面、水平地面、建筑、动物。天空只有薄薄乱云，不可有任何圆形天体。'),
'5b':(5,'b',NIGHT+'从岔路北侧垂直横拍向南。底部一成半是近处碎石湿土，露根老青冈的基部在画宽百分之七十二处，深褐色的粗树干垂直向右上长出画幅，脚下断续低草。左端一小片常绿阔叶灌木。画面中央正对深蓝绿色的隔谷群山，远处山脊比镜头高，山腰横过一层薄暗雾，山坡林冠起伏，画幅上缘只能见一窄条云下夜色。不要让一条路从中间伸向远方，全图没有太阳、月亮、星光、亮点、文字或动物。'),
'3d':(3,'d',NIGHT+'夜间长焦，近景对焦在两米以外的空气中，背景柔和虚化。画面远处占四分之三是一整面隔谷的青黛色林山，朦胧地分出远、中、近三层。底部四分之一为草木短小枝叶的坡沿，右下近处几簇阔叶模糊，右上角小面积树枝侧入，其余画框留空。不拍路面、树干、天空和地平线。云雾之中没有任何发光点。')}
if __name__=='__main__':
    import sys
    for name in sys.argv[1:]:fresh(*JOBS[name])
