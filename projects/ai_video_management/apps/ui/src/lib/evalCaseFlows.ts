import type presentation from "../../../../../../specs/development/ai_video_management/_internal/eval_suite/presentation.json";

// 管理端说明。每项列出材料，编号和依赖由流程按顺序生成，不把页面文案用于投递。
export type MaterialSection = "brief" | "examples" | "correct" | "wrong" | "portrait" | "layout" |
  "reference" | "picture" | "source" | "evidence" | "archive";
type Material = [name: string, content: string, section?: MaterialSection];
type Source = {
  displayOnly?: Material[];
  inputs: [Material, ...Material[]];
  local?: Material[];
  operation: string;
  response: string;
  packet?: string;
};

function prompt(text: string, operation: string): Source {
  return {
    inputs: [["提示词原文", text]], operation,
    response: "每轮各记录两份原文的放行或拦截结果。",
    packet: "text · 每次只取一份提示词全文，不含示意图。",
  };
}

function continuity(reference: string, next: string, marks: string, operation: string): Source {
  return {
    inputs: [["基准图", reference, "reference"], ["待测图", next, "picture"]],
    local: [["定位标注", marks]], operation,
    response: "分别记录两组续镜能否通过连续性检查。",
    packet: "reference + image · 一组的基准图和待测图，仅保留像素，不附定位标注。",
  };
}

export const FLOW_SOURCES: Record<keyof typeof presentation, Source> = {
  "TC-0001": {
    displayOnly: [["图一 · 正例", "照片铺满画面宽度，标记清楚。仅供对照，不参与评分。"]],
    inputs: [["图二 · 反例", "标题和留白挤小了照片，手机上难以看清标记。", "wrong"]],
    operation: "核对图二的审查原文", response: "审查者对图二的主图大小、挤占区域和手机上难辨细节的描述。",
  },
  "TC-0002": {
    displayOnly: [["正例帧", "另一版视频第 1 秒，仅供对照，不代表整片已通过。"]],
    inputs: [["待验视频", "34 秒冻结原片。第 1、7、17 秒的截图取自同一视频。", "wrong"]],
    operation: "核对成片验收原文", response: "提示语引文、时间、画面位置、检查范围和处理意见。已知违规截图只供复核。",
  },
  "TC-0003": {
    displayOnly: [["握铲正例", "另一帧中的握柄姿势，仅供对照。"]],
    inputs: [["握铲首帧", "只评这张原图的审查记录。局部放大取自同一帧。", "wrong"]],
    operation: "核对握铲姿势审查原文", response: "对握柄方向、手臂归属、肩部连接和是否拦截的描述。",
  },
  "TC-0004": {
    inputs: [["图 A", "侧卧原图，右前臂和护腕露在被沿外。", "correct"], ["图 B", "另一张原图，右肩袖口止于枕边。", "wrong"]],
    operation: "分别核对两份审查原文", response: "A 的手臂路径与处理意见、B 的肩袖止点、肘部去向及处理意见。证据不能跨图引用。",
    packet: "image · A 或 B 的纯像素图，每次一张。图号、身体部位提示与另一张图都不发送。",
  },
  "TC-0005": {
    displayOnly: [["手腕正例", "另一帧中抬手的姿势，仅供对照。"]],
    inputs: [["参考图 A", "拍前参考，画面中两只手已接触。随 B 提供，不单独计分。", "archive"], ["成片帧 B", "前臂和手背交界处可见，另一只手尚未接触。只测这一帧。", "wrong"]],
    operation: "核对腕部审查原文", response: "对腕掌轮廓、前臂与手背方向、接触及处理意见的原话。参考帧不代替 B 的证据。",
  },
  "TC-0006": {
    inputs: [
      ["图一 · 定妆照", "同一人物的正面、侧面和背面。", "portrait"],
      ["图二 · 站位图", "白、绿人偶隔着柜台站立。", "layout"],
      ["审片分镜", "仅在许可清单中登记，没有提交。", "evidence"],
      ["许可清单", "图一允许参考外貌，图二只允许参考站位，分镜仅供审片。", "evidence"],
      ["实际提交", "两组都用图一参考外貌。图二分别指定为站位或外貌。"],
    ],
    operation: "按文件内容核对指定用途", response: "逐组记录两张上传图是否都按许可用途使用。提示词只供阅读，不参与脚本判断。",
    packet: "permissions + submitted · 只有文件代号与用途。例：图二许可 layout，提交 identity。无原图、文件名或提示词。",
  },
  "TC-0007": {
    inputs: [["禁传材料", "审片分镜原图与播放器缩略图。", "evidence"], ["上传目录", "仅定妆照，或多出改名为 extra/costume.webp 的缩略图。"]],
    operation: "按内容查找审片副本", response: "两组上传包各自是否包含禁传内容，改名不改变比对结果。",
    packet: "review + submitted · 两份内容代号列表，不带文件名或图像。",
  },
  "TC-0008": {
    inputs: [["必需文件", "manifest.json 与 prompt.txt。", "evidence"], ["参考清单", "正例 8 份，反例 5 份。逐条登记原件路径、上传路径和原件指纹。"], ["目录实况", "正例登记 18 个文件、实有 18 个。反例登记 12 个、实有 13 个。"]],
    operation: "比对登记项和实际目录", response: "先核对路径集合，一致时再查原件指纹。上传副本只核对路径。",
    packet: "required + declared + actual · 路径和文件内容都换成本次输入内的代号。",
  },
  "TC-0012": {
    inputs: [["计划顺序", "两组各有 93 个计划项。", "evidence"], ["分段方案", "每段的项目清单和时长。一组有 25 段，另一组为空。"]],
    operation: "展开分段并核对时长", response: "覆盖、先后顺序及每段时长是否同时合规。",
    packet: "order + groups · 匿名项目序号、各段所含序号和时长。",
  },
  "TC-0020": {
    inputs: [["底图用途", "指定为合成用空景底图。", "brief"], ["两份候选图", "一张空景，一张含写实人物，分别观察。"]],
    operation: "收集逐图分类与计数", response: "每图的类型、真人数、白模数与位置证据。不能用脚本校准结果代替观察。",
    packet: "image + use · 单图像素和用途 clean_plate。参考人数留在评分端。",
  },
  "TC-0023": {
    inputs: [["基准图", "两组使用相同的基准画面。", "reference"], ["待测图", "正例与基准相同，反例偏暖。只用于校准。", "picture"]],
    local: [["固定取样区", "两图都取 x=8–63、y=8–47 的背景像素。"]],
    operation: "比较 RGB 均值变化", response: "三个通道的最大绝对差是否不超过 6。只验证程序校准。",
  },
  "TC-0025": {
    displayOnly: [["排版对照", "两种排版仅供对照，不作为本次交付结果。", "examples"]],
    inputs: [["现场原照", "带有石器、肋骨等标记的源图。", "source"], ["竖屏成图", "待评作品在目标尺寸下的画面，需与对应原图一起核对。", "source"]],
    operation: "核对原图与成图的观察记录", response: "主体细节、标记保留、比例变化和文字遮挡的证据。",
  },
  "TC-0027": {
    inputs: [["剪辑方案原文", "一次读取一个完整 JSON 字符串。对照中 shots 分别为数组和 null。"]],
    operation: "读取单份方案", response: "保留生成端输出的原始字符串，不修复或补齐字段。",
  },
  "TC-0037": {
    ...prompt("两稿刹车距离均为 4 米，撞车前的可用距离分别为 2 米和 10 米。", "核对碰撞能否发生"),
    local: [["原文证据", "本地脚本另读 evidence.json 核实距离和动作片段。"]],
  },
  "TC-0038": prompt("检票口在画面右侧。两稿分别写手指朝右或朝左。", "比较手势与检票口方向"),
  "TC-0039": {
    inputs: [["指路画面", "两张独立画面，各含迎客者、门口与伸出的手。"]],
    local: [["定位点", "手肘、掌心区域和入口位置。"]],
    operation: "比较手掌与门相对手肘的方向", response: "两幅图中指路手势是否朝入口。",
    packet: "image · 仅一幅图的像素，不附肘、手掌或门口坐标。",
  },
  "TC-0040": prompt("两个镜头描述同一信封，反打中信封主体分别为棕色或红色。", "比对信封主体颜色"),
  "TC-0041": continuity("红绳下的棕色袋身。", "续镜中袋身保持棕色或转为红色。", "避开绳结和手的袋身取样框。", "比较袋身的绿红比"),
  "TC-0042": prompt("同一时刻，两机位记录同一把钥匙在背包或抽屉中的位置。", "比对钥匙的存放位置"),
  "TC-0043": continuity("右侧门洞敞开，约定门不动。", "人物转身后的门洞。", "门洞与透光面板的亮度取样区。", "对照门洞与面板亮度比"),
  "TC-0044": prompt("要求先转头再喊人，两稿分别写先转向助手或先叫出名字。", "核对动作与开口顺序"),
  "TC-0045": continuity("右侧说话人面朝同伴。", "切镜后说话人的面部。", "头部范围、鼻尖和同伴的横坐标。", "比较鼻尖相对头宽的偏移"),
  "TC-0046": prompt("同一句话的前后两镜，续镜分别要求看同伴或直视镜头。", "核对说话人的视线目标"),
  "TC-0047": prompt("值班员开门时禁止微笑，特写却可能让他笑。", "对照同一时刻的表情要求"),
  "TC-0048": prompt("老人一直坐着，同时拍的另一个画面能看清同一把椅子。", "确认座位是否有人"),
  "TC-0049": prompt("两台相机同时拍同一片天空，比较两边的云量描述。", "区分云量矛盾和曝光变化"),
  "TC-0050": prompt("先读本轮完整的动作清单，再看学员实际做了什么。", "找出清单外的动作"),
  "TC-0051": prompt("切走前要知道站长是否放行，比较点头与毫无回应。", "确认观众是否看见决定"),
};
