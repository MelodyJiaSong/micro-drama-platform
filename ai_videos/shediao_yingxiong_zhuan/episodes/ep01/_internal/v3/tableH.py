from redoVoice import *
line(87,'h087','独立首看认为武官与公子在桌边的第一轮问答容易串人。另录一版，保留原音色，选择与带兵时更接近的声位、年纪。','四十多岁的络腮胡军官，低沉浑厚，声音粗砺，是平日军前喊话那个人。私下凑近，嗓门压低却不虚，不用气声，不笑。头两个姓名相连着说，拿他们容易是拍胸脯，问罪名呢时在等上司开价。第二句恍然大悟，语速快，讨好但不轻佻。')
time.sleep(6.)
t=roles(23);dest=rec/'seatH';orig=rec/'banquet'
assert get(orig/'actual.json')[0]['sha256']
words='你说韩宰相，先看礼单，再看公文？'
prompt='[干声，单一普通话人声录音，录音棚，无音效，无混响，绝无音乐] [青年猎户刚听大哥讲了个新鲜笑话，一面斟酒，一面略带笑意地追问确认。说得很随意，口齿清楚，三秒说完，末尾上扬。]\n'+words
report=dict(slate='席间接话',role=t['role'],voice=t['voice'],cues=['b06_1'],text=words,changed_lines={'b06_1':words},decision='独立首看觉得突然议论朝政。用反问承接哥哥在画外先讲的事，点明是在席间接话。',origin=get(orig/'request.json')['request_id'],model=voice,request_id=audio_request_id(voice,prompt,1,t['options']))
if not (dest/'slate.json').is_file():dump(dest/'slate.json',report)
else:assert get(dest/'slate.json')==report
send('record/seatH',prompt,opt=t['options'])
