hatch=C.total
ha=offset_after(1.17)
shot('g8',1.17,9.58,'床边掀开暗门，隔着门板听见楼下喊他，只好合上。',grade=bed)
sound('g8',ha+1.15,1.15,8.50,-20.6,(.135,.085),why='门轴和喊声，他赶紧应答。')
m(19,hatch,ha+5.18)
m(20,ha+6.37,ha+7.71)
caption('g8',ha)
fix=C.total
shot(lastroom,9.792,14.88,'同一位演员和同款手腕护具的上轮近景，木楔真的推回床脚，脚步从床前走向门。',grade=bed+push(122,.087,.49,.65))
shot(lastroom,14.88,17,'保留搭白巾动作与清晨的余光。',grade=bed+',fade=t=out:st=1.63:d=0.45')
sound(lastroom,fix-.052,9.74,7.26,-22.8,(.11,.29),why='床脚轻响，脚步和白巾。')
m(21,fix,fix+1.67)
m(22,fix+5.1,fix+5.59)

