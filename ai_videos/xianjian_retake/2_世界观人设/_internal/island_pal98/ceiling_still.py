"""按原丹房正面定装，单独补拍天顶。画幅与房间长宽无关。"""
from dispensary import medicine,group,file
if __name__=='__main__':
    import sys
    version=int(sys.argv[1])
    assert version>=25
    field=medicine['plan'].replace('宽深比约1.7比1，是个横长方形。','房间横向较长，天花板与家具布局按参考照片。')
    brief='最终画面严格横幅 16:9（例如 1792×1008），横向比纵向宽约 78%。在左右墙外自然多留一线阴影。不要相框和四边黑边。'+field+'三块独立木板中间各有明确空隙，正上方白釉小肩各一个褐色木塞。要求整间房四墙完整，最下边石墙入画，中央偏右只一道门槛。'
    group([('pill','plan',version,brief,[file('pill','front',20)])],1)
