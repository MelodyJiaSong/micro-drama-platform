from photography import V,R,Image,json,sp,sys,cf
def change(n,reason,extra=[],version=2):
 root=V/f'{n:03}';src=root/'still.png';out=root/f'still_{version}.png'
 if not src.exists():return
 prompt=root/f'direction_{version}.txt'
 if prompt.exists():return
 a='专业电影后期连续性返修。图1为需修正的当前镜头。维持图1的同一原创演员面孔、动作瞬间、摄影机位和人物数量。'+reason+'。输出单张16:9高清无字剧照，至少全高清，边到边的35毫米实景电影质感，无拼版、无边框，真实发肤经纬、自然遮挡和光影。'
 prompt.write_text(a,'utf8')
 argv=[sys.executable,'tools/codex_image.py','--out',out.relative_to(R).as_posix(),'--prompt-file',prompt.relative_to(R).as_posix()]
 for q in [src]+[V/f'{i:03}'/'still.png' for i in extra]:argv+=['--ref',q.relative_to(R).as_posix()]
 (root/f'fix_{version}.json').write_text(json.dumps(dict(reason=reason,argv=argv[1:]),ensure_ascii=False),'utf8')
 print('revise',n,flush=True)
 with (root/f'result_{version}.log').open('wb')as log:p=sp.run(argv,cwd=R,stdout=log,stderr=log)
 if out.is_file():
  with Image.open(out)as im:sz=im.size;im.verify()
  print('image',n,sz,flush=True)
 else:print('failed',n,p.returncode,flush=True)
if __name__=='__main__':
 inn='图2为同一时刻店外的江岸，图3为其中两人衣着。纠正季节和光线，还是江南八月将暮，所有窗外和门外白雪换为图2的流金江水和初秋芦苇，室内桌面映着暖色晚照，空气中没有雪、没有雪景或冬衣。右侧年轻杨铁心若在场保留深蓝衣但去掉毛皮大领，普通葛布短袍。'
 forest='图2是同一片荒野的秋夜密林。把整个环境换成这片无人的荒林野草空地，深蓝夜色，树干间不见人家，删掉房子、石桥、江水和所有灯笼、建筑。保留月光，铁拐和粗布衣。'
 with cf.ThreadPoolExecutor(2)as pool:list(pool.map(lambda n:change(n,inn if n<10 else forest,[1,4] if n<10 else [10]),[5,6,7,9,11,12]))