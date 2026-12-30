// Only translate display text. Paths, route parameters and expansion keys stay intact.
const names = new Map(Object.entries({
  xianjian_retake: "仙剑奇侠传", shediao_yingxiong_zhuan: "射雕英雄传",
  chuanyue_yiri: "穿越一日", dota_yingxiong: "DotA 英雄",
  huangye_shenghuo: "荒野生活", shengji_zhilu: "升级之路",
  weilai_keji: "未来科技", zhenshi_chidu: "真实尺度",
  redian_xiangying: "热点相迎", tansuo: "探索", paihangbang: "排行榜", shike: "食刻",
  xianxia: "仙侠", xihuan: "西幻", xianjian: "仙剑", yuhang: "余杭", xianling: "仙灵岛",
  wu: "吴地", suzhou: "苏州", hangzhou: "杭州", changan: "长安", beijing: "北京",
  baihe: "白河村", shuiyue: "水月宫", yangzhou: "扬州", linbao: "林家堡", wuxia: "武侠",
  suinn: "苏州客栈", sustreet: "苏州街市", sucity: "苏州城",
  shanghai: "上海", tianjin: "天津", shenzhen: "深圳", guangzhou: "广州", wuhan: "武汉",
  guangdong: "广东", guangxi: "广西", ningbo: "宁波", guiyang: "贵阳", changsha: "长沙",
  taipei: "台北", taiwan: "台湾", leshan: "乐山", emei: "峨眉", yushan: "玉山",
  zifeng: "紫峰", minying: "民盈", jin_mao: "金茂", zijin: "紫金", china_zun: "中国尊",
  yuan_hai_si_lu: "远海丝路", hong_kong: "香港", guishan: "沩山", guanyin: "观音",
  jiuhua: "九华", xiqiao: "西樵", guan_yu: "关羽", yuncheng: "运城", ling_shan: "灵山",
  lingshan: "灵山", yan_and_huang: "炎黄", yangwang: "仰望", wuchang: "五常",
  zengcheng: "增城", simiao: "丝苗", jinghu: "京沪", xinhua: "新华", shenzhou: "神舟",
  jimeng: "即梦", zhipu: "智谱", douyin: "抖音", bilibili: "哔哩哔哩", hongguo: "红果",
  huawei: "华为", lixiaoyao: "李逍遥", zhaolinger: "赵灵儿", linyueru: "林月如",
  li_xiaoyao: "李逍遥", zhao_linger: "赵灵儿", lin_yueru: "林月如",
  bengkui_shikong: "崩溃失控", buxie_chaofeng: "不屑嘲讽", henli_yinzhi: "狠戾阴鸷",
  rouqing_shenqing: "柔情深情", shuanggan_fanzhuan: "爽感反转", waifang_fennu: "外放愤怒",
  weiqu_kelian: "委屈可怜", xiuru_nankan: "羞辱难堪", yayi_yinren: "压抑隐忍",
  zhenjing_cuoe: "震惊错愕", jingjie: "境界", xiuxian: "修仙", wudao: "武道",
  zizhi: "资质", linggen: "灵根", danyao: "丹药", fabao: "法宝", gongfa: "功法",
  zongmen: "宗门", shehui: "社会", jingji: "经济", dili: "地理", tianjie: "天劫",
  shijue: "视觉", waifang: "外放", shiwen_bishi: "诗文比试", biwu: "比武",
  jian_jinshu: "贱金属", wushen_juexing: "武神觉醒", xingchi: "星驰", fang_nan: "房楠",
  trump_xi: "特朗普与习近平", shu_motion: "动作测试", xianlingdao: "仙灵岛",
}));

// Prefer complete slugs over individual words. Never match inside an English word.
const slug = new RegExp("(?<![a-z])(?:" +
  [...names.keys()].sort((a, b) => b.length - a.length).join("|").replaceAll("_", "[-_ ]") + ")(?![a-z])", "gi");
const skillPrefixes = new Set("yu wan shen qi long bing binga fu gang ganga ning yuan hu zui zuia feng fenga tian".split(" "));
const places = new Map([["ding", "丁家田宅"], ["han", "韩医仙家"], ["lin", "林家堡"], ["dao", "通道"]]);

export function navigationLabel(text: string, path = ""): string {
  if (text === "dream" && path.endsWith("/background/dream")) return "梦境";
  const skill = path.match(/\/skills\/k\d+_([^/]+)\/ref\//);
  if (skill) {
    text = text.replace(/^[a-z]+(?=_)/, word => skillPrefixes.has(word)
      ? skill[1] + (word.endsWith("a") ? "A" : "") : word);
  }
  if (path.includes("赵灵儿/")) text = text.replace(/^ling-?er(?=[.-])/, "灵儿");
  if (path.includes("/foundation/")) {
    if (text === "mo") return "魔";
    if (text === "xian") return "仙";
    if (text === "yao") return "妖";
  }
  text = text.replace(slug, word => names.get(word.toLowerCase().replace(/[- ]/g, "_")) ?? word);
  if (path.includes("xianjian_retake")) {
    text = text.replace(/(?<![a-z])(?:ding|han|lin|dao)(?![a-z])/g, word => places.get(word) ?? word);
  }
  return text.replace(/([\u4e00-\u9fff]+)(?: · \1)+(?= · |$)/g, "$1");
}
