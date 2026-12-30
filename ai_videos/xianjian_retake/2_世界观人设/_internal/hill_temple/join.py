"""把两张地图放到连续地形内，沿可达区中线分配。问路镜头的接景取远侧山脊。"""
from spatial import *
os.environ['HILL_JOINED']='0'
from scipy.ndimage import map_coordinates, distance_transform_edt
from scipy.spatial import cKDTree
def join():
    offset=np.asarray(stage_offset())
    assert abs(offset[2]-13.77469)<.002,offset
    x0,y0=H_GATE
    d=.224
    X,Y=np.meshgrid(np.arange(-290,608)*d+x0,np.arange(-443,176)*d+y0)
    shifts={'hill':np.zeros(3),'temple':offset}
    dist={};maps={};mask={}
    for k in shifts:
        arr=np.load(WORK/f'{k}.npz');u,v,q=arr['meta']
        x,y,h=shifts[k];U=(X-x-u)/q;V=(Y-y-v)/q
        mask[k]=np.minimum.reduce([U,V,arr['elev'].shape[0]-V,arr['elev'].shape[1]-U])*q
        maps[k]=[map_coordinates(arr[p],[V,U],order=1,mode='nearest')for p in ['elev','walk','edge']]
        maps[k][0]+=h
        a=np.array([xy(k,*p) for p in load_grid(k)['seen']])+np.array([x,y])
        dist[k]=cKDTree(a).query(np.stack([X,Y],axis=-1))[0]
    t=dist['hill'];s=dist['temple']
    diff=s-t
    # 同一门线落在同一组边上。路牌后的岔条仍归 S7。
    gate=(np.abs(Y-y0)<1.72)&(np.abs(X-x0)<1.68)
    diff[gate]=(X[gate]-x0)*1.98
    own=(diff[:-1,:-1]+diff[1:,:-1]+diff[1:,1:]+diff[:-1,1:])>=0
    frac=np.clip(.5+diff/(np.minimum(np.minimum(s,t),3)+.12),0,1)
    frac=frac*frac*(3-2*frac)
    top=np.maximum(mask['hill'],mask['temple'])
    elev,track,border=[a*frac+b*(1-frac)for a,b in zip(maps['hill'],maps['temple'])]
    over=np.clip(1-top/5,0,1)
    elev-=7*over
    # 两张图的切口处当前有一侧是崖，一侧为上山路。取真实走线平滑，杜绝假断崖。
    zone=np.clip((4.44-np.abs(Y-y0))/2.1,0,1)*np.clip((5.15-np.abs(X-x0))/3,0,1)
    protected=np.minimum(s,t)<1.4
    zgate=at('hill',x0,y0)
    elev=elev*(1-zone)+(zgate+np.clip(x0-X,-.17,.17)*.022)*zone
    track=track*(1-zone)+(np.clip((1.624-abs(Y-y0))/.715,0,1))*zone
    # 镇西路口向远处拐，镇西组原址接入时按集合关闭。镇区没有在本组建设。
    u=np.maximum(0,X-TOWN[0]);p=np.minimum(1,np.maximum(0,u/5.7));p=p*p*(3-2*p)
    road_y=TOWN[1]+3.4*p
    verge=np.abs(road_y-Y)
    coef=np.clip(u/.55,0,1)*np.clip((7.-verge)/3.8,0,1)
    coef*=np.clip((t-.56)/.62,0,1)
    elev=elev*(1-coef)+coef*(.04-.083*u+np.clip((verge-1.5)/1.54,0,1)*(.69+.18*np.sin(X*1.9+Y)))
    track=track*(1-coef)+coef*np.clip((1.93-verge)/.912,0,1)
    # 编辑时在独立集合中保留重合区域，两套工程合并时关闭。
    valid=np.minimum(s,t)<10.2
    valid|=(top>1.2)&(np.minimum(t,s)<13.3)
    # 露出的等距边界向远谷平滑落下，不能在俯瞰止血草时出现平直断口。
    near=np.minimum(t,s)
    taper=np.clip(1-distance_transform_edt(valid)*d/5.47,0,1)
    taper*=np.clip((near-4.561)/2.74,0,1)
    taper*=1-np.clip((X-58.)/3,0,1)*np.clip((8.25-np.abs(Y-TOWN[1]))/2.4,0,1)
    elev-=19.41*taper*taper*(3-2*taper)
    owned=(valid[:-1,:-1]&valid[1:,:-1]&valid[1:,1:]&valid[:-1,1:])
    masks={}
    for k,(dx,dy,dz) in shifts.items():
        mine=owned&(own if k=='hill'else ~own)
        rest=owned&(~mine)
        sup=np.hypot(X[:-1,:-1]-x0,Y[:-1,:-1]-y0)
        proxy=rest&((distance_transform_edt(~mine)*d<11.45)|((k=='temple')&(sup<38.95)))
        body=np.where(mine,1,np.where(proxy,2,0))
        masks[k]=mine
        a,b=np.where(body)
        i0,j0=a.min()-1,b.min()-1;i1,j1=a.max()+3,b.max()+3
        sl=np.s_[i0:i1,j0:j1]
        name=WORK/f'{k}_joined.npz'
        np.savez_compressed(name,meta=[X[i0,j0]-dx,Y[i0,j0]-dy,d],
            elev=(elev[sl]-dz).astype('f'),walk=track[sl].astype('f'),edge=border[sl].astype('f'),kind=body[i0:i1-1,j0:j1-1].astype('B'))
        print(name.stem,body[sl].shape,'own',np.sum(mine),'border',np.sum(proxy),flush=True)
    assert not (masks['hill']&masks['temple']).any()
    assert np.array_equal(masks['hill']|masks['temple'],owned)
    dump(HERE/'game/maps/suture.json',dict(pitch=d,origin=[x0,y0],temple=offset.tolist(),seam=zgate,triangles=int(2*owned.sum()),duplicates=int((masks['hill']&masks['temple']).sum())))
if __name__=='__main__':join()
