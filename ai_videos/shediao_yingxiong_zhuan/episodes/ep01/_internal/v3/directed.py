from track import *
def directed(k,txt):
 folder=L/k;out=folder/'result.json';file=folder/'external.json'
 if file.exists():
  print('existing',k,file);return
 args=['generate','--kind','voice_direction','--model',voice,'--prompt',txt,'--out',rel(out),'--authorization','用户明确要求第一集 SeedAudio 完整角色配音，授权音频积分消耗。即梦配音，不提交视频。','--wait','45']
 dump(file,dict(argv=args))
 try:
  res=log.invoke('media_generation_service','POST /v1/provider/creation/cli',dict(module='creation',argv=args),lambda:client.provider_cli('creation',args))
  dump(folder/'return.json',res);print(str(res)[:730])
 except Exception as ex:write(folder/'issue.txt',str(ex));print(str(ex)[:270])
if __name__=='__main__':
 directed('deal','干声录音，古装广播剧，年轻公子，二十多岁男中音，说话斯文，不紧不慢，私下对军官下令。只有下面引号里的四句普通话，每句之间空一秒，不要任何其他声音。“段天德。牛家村，挨在一起的两家。你都认准了？”“你们临安府，还缺一道捉反贼的公文？”“杨家的娘子，我要她活着。”“过了岔口，我亲自去救。”')
