from practical128 import stage,pose,home,make_image,explain
def work(version='g03'):
    key='Wide_0094'
    unit=stage(1009);c=unit/'cinema';out=c/version/(key+'.png')
    if out.exists() or (home/'stills/k1009'/version/(key+'.txt')).exists():return
    prior=c/'g02/Wide_0094.png'
    old=c/'g01/Wide_0094.png'
    cal=pose(1009,94,'Wide','Composite','life03')
    txt='只调整图一的光点，去掉所有原先的亮弧和光轨。图一的山石、松枝、天空、地面、人物、发型、左右衣袖、腰带、动作、身体在画面内的比例与曝光保持不变。第二张专看临近本人轮廓的一圈疏星的位置与大小。'
    brief='现在加一层像第二图一样清楚的淡暖金色小星点，在伸出手臂的青年四周疏疏地环绕全身。星点组成的圆形轮廓上缘在他眉毛和额头之间，下缘在小腿中段，外径约他站立高度的四分之三。左边缘靠近向前的腕，右边缘在他的腰背后约一个半头。大约一百粒米色亮点，大小不等，光斑边缘自然柔和，互相分开有明显间隔。能看见人前和背后都有点点微光。不要连线，不要任何亮弧、光带或发光圆圈。两只手本身不发光，没有小环绕着拳头。'
    explain(1009,out,cal,brief,prior)
    make_image(1009,version,key,None,txt,brief,[old,cal],False)
if __name__=='__main__':work()
