import {cleanup,fireEvent,render} from "@testing-library/react";
import {MemoryRouter} from "react-router-dom";
import {afterEach,expect,it} from "vitest";
import {spaceTree,spaceHref,type SpatialTree,type Instance} from "../src/lib/continuity";
import {EnvironmentLibrary} from "../src/components/EnvironmentLibrary";

afterEach(cleanup);
const file={ready:true,path:"inn.blend",version:"1",sha256:"abcd"};
const card={id:"door",deck:"inn",title:"正门",cover:file,count:0,accepted:false,invalid:false};
const areas=[{id:"hall",title:"大堂",cards:[card]}];
const sites=[{id:"inn",title:"客栈",instances:["inn","after"].map(id=>({
  id,title:id,areas,project:{...file,path:id+".blend"},layout:{...file,path:id+".json"}
}))}];

const node={kind:"建筑",placement:null,collections:{},states:{},site:"inn"};
const tree:SpatialTree={passages:[],nodes:{
  world:{...node,title:"世界",parent:null,site:null,area:null},
  inn:{...node,title:"客栈",parent:"world",area:null},
  floor:{...node,title:"楼层",parent:"inn",area:null},
  hall:{...node,title:"大堂",parent:"floor",area:"hall"}
}};
it.each(["","?space=inn","?space=hall&instance=after","?space=floor&instance=after","?site=inn","?site=inn&instance=after&area=hall","?site=inn&instance=after&area=unknown","?site=inn&instance=unknown"])
("环境非实例页不提供工程下载 %s",search=>{
  const {container}=render(<MemoryRouter initialEntries={["/drama"+search]}><EnvironmentLibrary drama="ai_videos/demo" sites={sites} tree={tree}/></MemoryRouter>);
  expect(container.querySelectorAll("[download], details")).toHaveLength(0);
});
it.each(["inn","after"])("实例页仅下载自身工程 %s",id=>{
  const {container}=render(<MemoryRouter initialEntries={["/drama?space=inn&instance="+id]}><EnvironmentLibrary drama="ai_videos/demo" sites={sites} tree={tree}/></MemoryRouter>);
  const links=container.querySelectorAll('a[download$=".blend"]');
  expect(links).toHaveLength(1);
  expect(links[0].getAttribute("href")).toContain("path="+id+".blend");
  expect(links[0].getAttribute("href")).toContain("/api/environment-file?drama=demo&instance="+id);
  expect(container.querySelector('a[download$=".json"]')?.getAttribute("href")).toContain(
    "/api/environment-file?drama=demo&instance="+id+"&path="+id+".json&v=abcd");
  expect(container.querySelectorAll("details")).toHaveLength(1);
});

it("空间树保留选中的状态和机位，未变化的房间回到基准来源",()=>{
  const treeFor=(data:typeof sites)=>JSON.stringify(spaceTree("ai_videos/demo","space",tree,data));
  const location = spaceTree("ai_videos/demo","space",tree,sites).children![0].children![0];
  const instances = location.children!;
  expect(location.navigation_href).toContain("space=inn");
  expect(instances.map(n=>n.name)).toEqual(["inn · 实例","after · 实例"]);
  expect(instances[1].navigation_href).toContain("space=inn&instance=after");
  const room = instances[1].children![0].children![0];
  expect(room.navigation_href).toContain("space=hall&instance=after");
  expect(room.children![0].navigation_href).toContain("id=door&instance=after");
  expect(room.path).not.toBe(instances[0].children![0].children![0].path);
  const changed=structuredClone(sites);
  changed[0].instances[1].areas=[];
  expect(treeFor(changed)).toContain("id=door&instance=inn");
  expect(treeFor(changed)).toContain("space=hall&instance=after");
});

it("余杭客栈在地点下只列一份常驻交接页，两个实例仍分别进入各自的机位",()=>{
  const drama="ai_videos/xianjian_retake";
  const inn={...sites[0],id:"yuhang"};
  const places:SpatialTree={passages:[],nodes:{
    world:tree.nodes.world,yuhang:{...tree.nodes.inn,site:"yuhang"},
    hall:{...tree.nodes.hall,parent:"yuhang",site:"yuhang"}
  }};
  const rooms=(project:string)=>spaceTree(project,"space",places,[inn]).children![0].children![0].children!;
  const children=rooms(drama);
  expect(children.map(n=>n.name)).toEqual(["inn · 实例","after · 实例","分项验收与交接"]);
  expect(children[2]).toMatchObject({type:"file",lifetime:"persistent",path:drama+"/2_世界观人设/余杭客栈_分项验收.md"});
  for (const [index,state] of ["inn","after"].entries()) {
    expect(children[index].children).toHaveLength(1);
    expect(children[index].children![0].children![0].navigation_href).toContain("id=door&instance="+state);
  }
  expect(rooms("ai_videos/demo")).toHaveLength(2);
  expect(JSON.stringify(spaceTree(drama,"space",tree,sites))).not.toContain("余杭客栈_分项验收");
});

it("只统计选定实例的复核，允许直接回到对应机位",()=>{
  const reviewed={...card,count:5,fieldReviewed:true};
  const current={...sites[0].instances[0],areas:[{...areas[0],cards:[reviewed]}]};
  const records=[{...sites[0],instances:[current,{...sites[0].instances[1],areas:[]}]}];
  const display=(instance:string)=>render(<MemoryRouter initialEntries={[spaceHref("ai_videos/demo","inn",instance)]}>
    <EnvironmentLibrary drama="ai_videos/demo" sites={records} tree={tree}/>
  </MemoryRouter>);
  const baseline=display("inn");
  const link=baseline.getByRole("navigation",{name:"已复核机位"}).querySelector("a");
  expect(link?.getAttribute("href")).toContain("id=door&instance=inn");
  expect(baseline.container.querySelector(".place-progress")?.textContent).toContain("实机复核 1/1");
  expect(baseline.container.querySelector(".place-progress")?.textContent).toContain("正式验收 0/1");
  baseline.unmount();
  const changed=display("after");
  expect(changed.container.querySelector(".place-progress")?.textContent).toBe("尚无机位");
  expect(changed.queryByRole("navigation",{name:"已复核机位"})).toBeNull();
});

it.each([["bed","","bed front"],["bed","&pose=open","bed hinge open"],["absent","",""],["hall","&pose=open",""]])
("实例页按机位和动作选择命令 %s %s",(camera,pose,expected)=>{
  const commands: Instance["commands"]=[
    {card:"hall",pose:"closed",label:"大堂",command:"hall front"},
    {card:"bed",pose:"closed",label:"卧房",command:"bed front"},
    {card:"bed",pose:"open",label:"卧房 · 暗板开启",command:"bed hinge open"},
  ];
  const withCommands=[{...sites[0],instances:[{...sites[0].instances[0],commands}]}];
  const href=spaceHref("ai_videos/demo","inn","inn",camera)+pose;
  const {container,queryByRole}=render(<MemoryRouter initialEntries={[href]}>
    <EnvironmentLibrary drama="ai_videos/demo" sites={withCommands} tree={tree}/>
  </MemoryRouter>);
  expect(container.querySelector(".place-command code")?.textContent??"").toBe(expected);
  expect(!!queryByRole("button",{name:"复制 PowerShell 命令"})).toBe(!!expected);
  expect(!!queryByRole("alert")).toBe(!expected);
  expect(container.querySelectorAll('a[download$=".blend"]')).toHaveLength(1);
});


it("按签核实例切换楼层。未单独登记的补景只标位置，不跳转另一套工程",()=>{
  const main={...card,id:"hall",deck:"sets",title:"大堂",fieldReviewed:true};
  const loft={...main,id:"loft",title:"二楼回廊"};
  const state:Instance={...sites[0].instances[0],id:"yuhang_after",areas:[{...areas[0],cards:[main,loft]}],
    commands:[
      {card:"hall",pose:"closed",label:"大堂",command:"hall front"},
      {card:"hall",pose:"view-floor",label:"大堂 · 一楼整层剖面",command:"hall floor"},
      {card:"loft",pose:"closed",label:"二楼回廊",command:"loft front"},
      {card:"loft",pose:"view-floor",label:"回廊 · 二楼整层剖面",command:"loft floor"}
    ],
    floorMaps:[
      {level:1,path:"hall_floor.jpg",sha256:"f",camera:"hall",pins:[
        {card:"hall",title:"大堂",extension:false,x:.49,y:.6},
        {card:"lower",title:"楼下客房",extension:true,x:.21,y:.2}
      ]},
      {level:2,path:"loft_floor.jpg",sha256:"g",camera:"loft",pins:[
        {card:"loft",title:"二楼回廊",extension:false,x:.36,y:.55}
      ]},
    ]};
  const ui=render(<MemoryRouter initialEntries={["/drama?space=inn&instance=yuhang_after&camera=loft&pose=view-floor"]}>
    <EnvironmentLibrary drama="ai_videos/demo" sites={[{...sites[0],instances:[state]}]} tree={tree}/>
  </MemoryRouter>);
  expect(ui.container.querySelector(".place-command code")?.textContent).toBe("loft floor");
  expect(ui.container.querySelectorAll(".place-command optgroup")).toHaveLength(2);
  expect(ui.getByRole("link",{name:"查看二楼回廊"}).getAttribute("href")).toContain("id=loft&instance=yuhang_after");
  fireEvent.click(ui.getByRole("button",{name:"一楼"}));
  const map=ui.container.querySelector(".inn-views > .inn-map")!;
  expect(map.querySelectorAll("a.inn-pin")).toHaveLength(1);
  expect(map.querySelector("a.inn-pin")?.getAttribute("href")).toContain("id=hall&instance=yuhang_after");
  expect(map.querySelector(".inn-inherited")?.textContent).toContain("楼下客房");
  fireEvent.click(ui.getByRole("button",{name:"隐藏标记"}));
  expect(map.querySelectorAll(".inn-pin")).toHaveLength(0);
  expect(ui.container.querySelectorAll("main a[href*='seedance-inputs']")).toHaveLength(0);
});
