import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { SceneStoryboard, validBoard } from "../src/components/SceneStoryboard";

const episode="ai_videos/demo/episodes/ep01", root=episode+"/previews/short", sha256="a".repeat(64);
const props={episode,scene:"s8",part:"ep03",version:sha256,shots:[{id:"st2",title:"读碑"}],
  binding:{folder:"short",sha256,inputVersion:sha256,links:{st1:[{shot:"st2",note:"读碑对白"}]}},locate:vi.fn()};
const doc={part:"ep03",video:root+"/short.mp4",sha256,duration:3,items:["入口","林间"].map((title,i)=>({
  chapter:"s8",shot:"st"+(i+1),title,detail:title,image:episode+"/board.jpg",t:i*1.5,end:(i+1)*1.5,
}))};
vi.mock("../src/api",()=>({mediaUrl:(s:string)=>s,fetchFile:async()=>({content:JSON.stringify(doc)})}));
afterEach(cleanup);
it("keeps consecutive actions in their single generation group",()=>{
  const frames=[0,1].map(i=>({title:"动作",image:episode+"/frame.jpg",startFrame:i*36,endFrame:(i+1)*36,referenceUse:"preview-only"}));
  const group={id:"ep03_s8_st1",seconds:3,shots:[{item:1}]};
  const cut={...doc,storyboardSchema:"seedance-storyboard/v1",fps:24,
    items:[{...doc.items[0],frames,end:3}],seedance:{cutSha256:sha256,groups:[group]}};
  expect(validBoard(cut,root,props)).toBe(true);
  group.seconds=4;
  expect(validBoard(cut,root,props)).toBe(false);
  group.seconds=3;
  frames[1].startFrame++;
  expect(validBoard(cut,root,props)).toBe(false);
});
it("rejects unrelated scenes, invalid media paths and stale cuts",()=>{
  expect(validBoard(doc,root,props)).toBe(true);
  expect(validBoard({...doc,part:"ep02"},root,props)).toBe(false);
  expect(validBoard({...doc,video:root+"/../secret.mp4"},root,props)).toBe(false);
  expect(validBoard({...doc,sha256:"b".repeat(64)},root,props)).toBe(false);
  expect(validBoard({...doc,duration:20},root,props)).toBe(false);
});
it("uses explicit content links and never assigns an input by matching shot number",async()=>{
  render(<SceneStoryboard {...props}/>);
  const dest=await screen.findByText(/原输入 ST2/);
  const video=screen.getByLabelText("故事板连续播放") as HTMLVideoElement;
  vi.spyOn(video,"pause").mockImplementation(()=>{});
  fireEvent.click(dest);
  expect(props.locate).toHaveBeenCalledWith("st2");
  video.currentTime=1.4999999;
  fireEvent.timeUpdate(video);
  expect(screen.getByText("暂无对应输入")).toBeVisible();
});
it("hides links after inputs change",async()=>{
  render(<SceneStoryboard {...props} version="other"/>);
  expect(await screen.findByText(/输入版本已变更/)).toBeVisible();
  expect(screen.queryByText(/原输入 ST2/)).toBeNull();
});
