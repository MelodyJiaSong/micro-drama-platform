"""Use the accepted performer and prop as the only photographic source for the entrance."""
from practical128 import stage,pose,home,make_image,explain
def one(ver='g03'):
    c=stage(1014)/'cinema'
    label='Wide_0076'
    target=c/ver/(label+'.png')
    if target.exists() or (home/'stills/k1014'/ver/(label+'.txt')).exists():
        return
    only=c/'g01/Wide_0117.png'
    note='以同机位 U117 为原始底图，只把巨人和酒瓮整体调成半透明。两人和环境保持实景。'
    explain(1014,target,pose(1014,76,'Wide','Composite','jug06'),note,only)
    base='对所附这张定帧只做局部透明度合成，满幅输出同样的 16:9 摄影静帧。严守原有构图、视角和场景，画面最左和中央的两名男子、红枫、檐角、台阶、云、石坪、远山完全保持原样。'
    detail='选中画面偏右持壶的光头大汉和他手中上仰的大圆酒壶，让这一整体像玻璃反射一样半透明，保留四成不透明度，身体和酒壶均能清楚透出背后的山脊、雾、院墙和石坪。只改这一层的透明度。保持原图的无长须下巴、光头、双肩与两只强壮手臂全部裸露、米白色无袖布坎肩、深色布裤、白绑腿。酒壶如原图保持窄颈、球形带小凸点的深棕色圆肚、壶底高扬，掌心托住原部位、壶口就贴嘴。包括巨人双脚到头顶和整个壶都半透，仍能认出同一人的轮廓。巨人脚下影子和倒影也一起减淡。两位其余人物仍然实心。清晰写实。'
    make_image(1014,ver,label,only,base,detail,[],False)
if __name__=='__main__': one()
