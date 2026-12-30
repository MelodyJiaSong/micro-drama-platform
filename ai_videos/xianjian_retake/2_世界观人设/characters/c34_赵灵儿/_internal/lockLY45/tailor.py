from specialfilm import *
sets=[[440,461,504,513],[659,684,690,611],[-36,-41,-42,609],[-46,-47,-48,720]]
sets.append([441,466,-32,-51])
sets.extend([[540,607,608,-59],[636,663,672,703],[631,632,717,718]])
def orig(k):return get(k)if k>0 else pic(-k)
def build(j):
 code='dress'+str(j)
 g=w/'layout'/(code+'.png')
 grid([orig(k)for k in sets[j]],g)
 msg='''第二张是要修正服装的四个横幅剧照。第一张为服装标准图。仅编辑第二张里蓝白衣女子的腰部及以下服装。把深蓝长马甲全部剪短到腰线，浅蓝腰带系蝴蝶结，腰部以下是一整条素白垂顺的及踝百褶长裙，没有任何深蓝布片，也不露出裤子。背影也一样。严格保持图二四幅图中人的脸、发型、视线、表情、动作、道具、位置大小、构图、背景、摄影光照和色彩不变。绝不改动男性和其他人的服饰。请原样输出与第二张相同的16:9横幅2行2列四幅分镜，等分，无缝，无框无字，不要出现第一张灰色背景。'''
 make(code,msg,[sheet,g])
def use(j):
 code='dress'+str(j);f=w/(code+'.png')
 xs,ys=cut(f)
 for i,k in enumerate(sets[j]):
  x=i%2;y=i//2
  u=min((xs[x+1]-xs[x]-10)//16,(ys[y+1]-ys[y]-10)//9)
  g=w/'tailored'/orig(k).name
  crop(f,[16*u,9*u,(xs[x]+xs[x+1]-16*u)//2,(ys[y]+ys[y+1]-9*u)//2],g)
  promote(g,orig(k))
 ff('-i',f,'-vf','scale=706:-2',w/(code+'.jpg'))
if __name__=='__main__':
 if sys.argv[1]=='gen':
  with cf.ThreadPoolExecutor(2)as pool:list(pool.map(build,map(int,sys.argv[2:])))
 else:
  for j in sys.argv[2:]:use(int(j))
