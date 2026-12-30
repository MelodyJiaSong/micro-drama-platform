from frames import *
def filmStrip(f,cells,name='study',width=202):
 cards(f,[(str(j+1),frame,frame+1)for j,frame in enumerate(cells)],1,len(cells),[0],width,name+'_')
 im=cv.imread(str(u/(name+'_01.jpg')))
 im=im.reshape((len(cells)//5,5,im.shape[0]//len(cells),width,3)).transpose(0,2,1,3,4).copy().reshape((-1,width*5,3))
 cv.imwrite(str(u/(name+'.jpg')),im,[1,94])
if __name__=='__main__':
 filmStrip(film,[369,387,399,400,423,431,445,459,477,488,1380,1400,1418,1420,1478,1500,1522,1543,1569,1570,1571,1573,1575,1578,1581,2270,2290,2318,2319,2329,2335,2343,2354,2355,2377,3072,3115,3136,3151,3152,3164,3562,3581,3598,3616])
 filmStrip(i/'lotus_take115/S34-G04-1/original.mp4',[1,9,16,21,26,30,35,39,47,85,90,92,108,137,149],'first')
