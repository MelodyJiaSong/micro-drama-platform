# Keep the knee below the lower crop as he is rising. A close insert motivates the cut.
lastroom=read(orig/'ledger/ep1_s1_g8.json')['path']
insert=shot(lastroom,9.835,10.167,'床脚木楔滑出，回应他的手指，略去重复坐上床的几帧。',length=.50,zoom=1.61,grade=bed,pan=.41,tilt=.90)
stand=offset_after(1.04)
shot('g5',1.04,4.625,'接他已经撑膝往上站的半身。保留锅铲在她右手，起身后她才低头数落。',grade=bed,zoom=1.18,pan=.47,tilt=.02)
m(7,insert+.5,stand+2.95)
shot('g5',4.625,6.75,'切矮柜边木剑和木屑。避开右下角多出的铲头。',zoom=1.6,pan=.035,tilt=.68,grade=bed+push(51,.083,.65,.90))
mark(41,stand+4.625,'木剑','木剑还在矮柜边，剑下落着几卷木屑。',stand+5.48)
shot('g5',6.75,12.167,'从木剑切到理衣领的左手，他偏过脸逗她。',grade=bed,zoom=1.125,pan=.61,tilt=.21)
m(8,stand+6.75,stand+9.56)
m(9,stand+10.61,stand+11.62)
mama=offset_after(13.375)
shot('g5',13.375,18.92,'他问完她才笑起来。给回忆留时间，收短空等。',grade=bed)
m(10,mama+13.375,mama+16.95)
sound('g5',stand+.76,.76,11.50,-20.25,(.16,.138),why='卧房里从训人到反问，保留停顿。')
sound('g5',mama+13.25,13.25,5.738,-20.7,(.175,.175),why='轻笑起弦，停在她说到他爹。')
caption('g5',stand,range(6))
caption('g5',mama,[6,7])

