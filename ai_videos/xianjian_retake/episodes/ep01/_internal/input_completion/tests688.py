from code import *
p=ui.parent/'test/environment-library.test.tsx'
edit(p,('import {EnvironmentLibrary}', 'import type {SpatialTree} from "../src/lib/continuity";\nimport {EnvironmentLibrary}'),('it.each(["","?site=inn"', '''const node={kind:"建筑",placement:null,collections:{},states:{},site:"inn"};
const tree:SpatialTree={passages:[],nodes:{
  world:{...node,title:"世界",parent:null,site:null,area:null},
  inn:{...node,title:"客栈",parent:"world",area:null},
  floor:{...node,title:"楼层",parent:"inn",area:null},
  hall:{...node,title:"大堂",parent:"floor",area:"hall"}
}};
it.each(["","?space=inn","?space=hall&instance=after","?space=floor&instance=after","?site=inn"'''),('sites={sites}/>','sites={sites} tree={tree}/>'),('sites={sites}/>','sites={sites} tree={tree}/>'))

