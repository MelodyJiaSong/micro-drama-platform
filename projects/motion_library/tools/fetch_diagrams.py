import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import time
import urllib.error
import urllib.parse

from libs.common.constants import DATA_ROOT
from libs.infrastructure.clients.commons__client import CommonsClient


SOURCES = [
    ("中国武术", "咏春", "Classic-wing-chun-kick.jpg", "咏春踢法", "经典踢法的支撑腿、抬腿与出腿方向。"),
    ("中国武术", "咏春", "Wing Chun tan sao fist.jpg", "摊手与拳", "摊手防守和拳法的手型关系。"),
    ("中国武术", "咏春", "Wing Chun Single Chi Gerk.jpg", "单黐脚", "单腿支撑与黐脚训练。"),
    ("中国武术", "咏春", "Wing-chun-bong-wu-outline.jpg", "膀手护手", "膀手与护手的上身结构。"),
    ("中国武术", "咏春", "Wing chun knee ellbow defence.svg", "膝肘防御", "膝与肘协同的近身防御示意。"),
    ("中国武术", "咏春", "Wing-chun-jut-sao-outline.jpg", "窒手", "窒手线路与身体朝向。"),
    ("中国武术", "咏春", "Wing chun chi gerk kick outline.svg", "黐脚踢法", "黐脚状态下的踢击路线。"),
    ("中国武术", "咏春", "Wing-chun-chi-gerk-low-kick.jpg", "黐脚低踢", "低踢与重心控制。"),
    ("中国武术", "咏春", "Wing Chun Kick Stickfigure Style.svg", "踢击分解", "火柴人踢击动作序列。"),
    ("中国武术", "咏春", "Wing Chun High Kick Stickfigure Style.svg", "高踢分解", "火柴人高踢动作序列。"),
    ("中国武术", "咏春", "Wing Chun Chi Gerk Stickfigure Style.svg", "黐脚分解", "黐脚连续动作示意。"),
    ("中国武术", "咏春", "Wing Chun Gam Knee Stickfigure Style.svg", "膝法分解", "近身膝击动作序列。"),
    ("中国武术", "咏春", "Wing Chun Bong Wu Stickfigure Style.svg", "膀手分解", "膀手转化动作序列。"),
    ("中国武术", "咏春", "Wing Chun Pak Fist Stickfigure Style.svg", "拍挡冲拳", "拍挡与冲拳衔接。"),
    ("中国武术", "咏春", "Wing Chun Gan Fist Stickfigure Style.svg", "耕手拳法", "耕手与拳法衔接。"),
    ("中国武术", "易筋经", "DichCanKinh-Yi Jin Jing.jpg", "易筋经架势总图", "多势合集，可逐势拆成姿态关键帧。"),
    ("中国武术", "易筋经", "Illustrations of Yi Jin Jing - 2.jpg", "易筋经古插图", "传统易筋经身体架势。"),
    ("中国武术", "易筋经", "少林真传熊氏易筋经1.jpg", "熊氏易筋经 · 一", "易筋经示范图第一页。"),
    ("中国武术", "易筋经", "少林真传熊氏易筋经2.jpg", "熊氏易筋经 · 二", "易筋经示范图第二页。"),
    ("中国武术", "太极拳", "Yang Chengfu Form.jpg", "杨澄甫太极拳架", "杨式太极拳连续架势照片图。"),
    ("中国武术", "太极拳", "Donald Single Whip Silloutte.jpg", "单鞭轮廓", "单鞭的重心与四肢轮廓。"),
    ("中国武术", "太极拳", "Yang-single (restoration).jpg", "杨式单鞭", "杨式太极拳单鞭架势。"),
    ("中国武术", "少林拳谱", "SSID-13159783 少林拳法圖說.pdf", "少林拳法图说 · 全册", "完整扫描册；动作页另行抽取。"),
    ("中国武术", "通背拳", "SSID-13270240 通背拳法.pdf", "通背拳法 · 全册", "完整扫描册；动作页另行抽取。"),
    ("中国武术", "易筋经", "SSID-13711499 易筋經24式圖說.pdf", "易筋经二十四式图说 · 全册", "完整二十四式扫描册。"),
    ("中国武术", "中国剑术", "SSID-12226052 昆吾劍譜.pdf", "昆吾剑谱 · 全册", "完整剑谱；剑术动作页另行抽取。"),
    ("中国武术", "武当", "NLC416-14jh002906-58213 武當拳術秘訣.pdf", "武当拳术秘诀 · 全册", "武当拳术完整扫描册；动作页另行抽取。"),
    ("中国武术", "八卦掌", "NLC416-09jh003409-42265 龍形八卦掌.pdf", "龙形八卦掌 · 全册", "龙形八卦掌完整扫描册。"),
    ("中国武术", "八卦掌", "NLC416-09jh003587-41280 八卦掌簡編.pdf", "八卦掌简编 · 全册", "八卦掌完整教学扫描册。"),
    ("中国武术", "形意拳", "NLC416-09jh003646-40886 形意五行拳圖說.pdf", "形意五行拳图说 · 全册", "形意五行拳完整图说扫描册。"),
    ("中国武术", "形意拳", "NLC416-16jh001632-80718 寫真形意母拳.pdf", "写真形意母拳 · 全册", "形意母拳完整示范扫描册。"),
    ("中国武术", "八极拳", "SSID-11338910 八極拳 國術秘本.pdf", "八极拳（国术秘本） · 全册", "八极拳完整扫描册；全身动作页另行抽取。"),
    ("中国武术", "八极拳", "WLZ-liang-yi-ding2.jpg", "两仪顶", "八极拳两仪顶完整马步、躯干与手型。"),
    ("日本武技", "空手道", "Karate Kata Heian Shodan Pattern.jpg", "平安初段路线", "平安初段步法与演武线。"),
    ("日本武技", "空手道", "Karate Kata Heian Nidan Pattern.jpg", "平安二段路线", "平安二段步法与演武线。"),
    ("日本武技", "空手道", "Karate Kata Heian Sandan Pattern.jpg", "平安三段路线", "平安三段步法与演武线。"),
    ("日本武技", "空手道", "Karate Kata Heian Yondan Pattern.jpg", "平安四段路线", "平安四段步法与演武线。"),
    ("日本武技", "空手道", "Karate Kata Heian-Pinan Shodan Pattern.jpg", "平安初段双名版", "Heian / Pinan 初段路线对照。"),
    ("日本武技", "空手道", "Karate Kata Heian-Pinan Nidan Pattern.jpg", "平安二段双名版", "Heian / Pinan 二段路线对照。"),
    ("日本武技", "空手道", "Embusen de Heian Yondan.png", "平安四段演武线", "从俯视路线理解转向和步法。"),
    ("日本武技", "空手道", "Urakenuchi.jpg", "里拳打击", "里拳手型和出击位置。"),
    ("日本武技", "空手道", "Sidekick form - black and white vector.svg", "侧踢结构", "侧踢支撑、收膝与伸展线条图。"),
    ("日本武技", "空手道", "MaeWashiGeri.jpg", "前回踢", "前回踢腿部轨迹。"),
    ("日本武技", "柔道", "Gokyo-no-waza.jpg", "五教技总表", "柔道投技分类与动作总览。"),
    ("日本武技", "柔道", "Uchimata-illustration.jpg", "内股", "内股进入、背负与投出分解。"),
    ("日本武技", "柔道", "Ura-nage.jpg", "里投", "里投近身与后投分解。"),
    ("日本武技", "柔道", "Okuri-ashi-barai.jpg", "送足払", "送足扫的时机与步法。"),
    ("日本武技", "柔道", "Ushiro-goshi.jpg", "后腰", "后腰转胯和重心关系。"),
    ("日本武技", "柔道", "Sumi-otoshi.jpg", "隅落", "隅落重心引导与投出。"),
    ("日本武技", "柔道", "Ashi-Garami.svg", "足缄", "腿部缠绊的双方位置。"),
    ("日本武技", "柔道", "Ashi-Guruma.svg", "足车", "足车的腿部支点。"),
    ("日本武技", "柔道", "Daki-Age.svg", "抱举", "抱举的躯干与重心。"),
    ("日本武技", "柔道", "Kibisu-gaeshi.svg", "踵返", "踵返的手部抓握与步位。"),
    ("日本武技", "柔道", "Morote-gari.svg", "双手刈", "双手刈进入路线。"),
    ("日本武技", "柔道", "Obi-otoshi.svg", "带落", "带落的腰带控制。"),
    ("日本武技", "柔道", "Sukui-nage.svg", "掬投", "掬投抱腿与投出方向。"),
    ("日本武技", "柔道", "Sumi-gaeshi.svg", "隅返", "隅返的仰卧翻转结构。"),
    ("日本武技", "柔道", "Tomoe-nage.svg", "巴投", "巴投的足腹支点与后倒。"),
    ("日本武技", "合气道", "Aikido ikkyo.svg", "一教", "一教控制路线。"),
    ("日本武技", "合气道", "Aikido ikkyo omote ura.svg", "一教 · 表与里", "一教表技、里技对照。"),
    ("日本武技", "合气道", "Aikido stages2.png", "技法阶段 · 二", "合气道攻防阶段分解。"),
    ("日本武技", "合气道", "Hidari hanmi.svg", "左半身", "左半身站姿与双方距离。"),
    ("日本武技", "剑道", "大日本帝国剣道形.jpg", "剑道形古图", "历史剑道形架势与说明。"),
    ("日本武技", "剑道", "Kendokata Yohonme.jpg", "剑道形四本目", "四本目攻防姿态。"),
    ("日本武技", "剑道", "Kendokata kote uchi.jpg", "小手击", "剑道小手击动作。"),
    ("日本武技", "剑道", "JodanChudanGedan.svg", "上段中段下段", "三段架势对照。"),
    ("日本武技", "居合", "Sensei iaido-rework.jpg", "居合示范图", "居合拔刀与身体姿态参考。"),
    ("日本武技", "拳法图解", "NDL859946 拳法図解.pdf", "日本拳法图解 · 全册", "日本古拳法图解完整扫描册。"),
    ("韩国与东亚武技", "跆拳道", "Taekwondo 540 Hook.gif", "540 回旋钩踢", "动态图展示腾空转体和落腿顺序。"),
    ("韩国与东亚武技", "武艺图谱通志", "Muye Tobo Tong Ji; Book 4; Chapter 1 pg 6.jpg", "武艺图谱通志 · 卷四第6页", "古代东亚武谱架势。"),
    ("韩国与东亚武技", "武艺图谱通志", "Muye Tobo Tong Ji; Book 4; Chapter 1 pg 10.jpg", "武艺图谱通志 · 卷四第10页", "古代东亚武谱架势。"),
    ("韩国与东亚武技", "武艺图谱通志", "Muye Tobo Tong Ji; Book 4; Chapter 1 pg 13.jpg", "武艺图谱通志 · 卷四第13页", "古代东亚武谱架势。"),
    ("韩国与东亚武技", "武艺图谱通志", "Muye Tobo Tong Ji; Book 4; Chapter 1 pg 19.jpg", "武艺图谱通志 · 卷四第19页", "古代东亚武谱架势。"),
    ("韩国与东亚武技", "武艺图谱通志", "Muye Tobo Tong Ji; Book 4; Chapter 1 pg 25.jpg", "武艺图谱通志 · 卷四第25页", "古代东亚武谱架势。"),
    ("欧洲与西方武技", "欧洲历史剑术", "Meyer 1570 155.jpg", "梅耶剑术 · 1570", "梅耶剑术手稿中的攻防架势。"),
    ("欧洲与西方武技", "欧洲历史剑术", "Augsburg Cod.I.6.4º.2 (Codex Wallerstein) 107v.jpg", "瓦勒斯坦剑谱", "中世纪剑术与擒拿手稿。"),
    ("欧洲与西方武技", "欧洲历史剑术", "Cod Winob 10825.jpg", "中世纪战斗手稿", "历史欧洲武术攻防图。"),
    ("欧洲与西方武技", "欧洲历史剑术", "Cgm3711 Jorg Wilhalm 57r.jpg", "维尔哈姆剑谱", "长剑与近身技术手稿。"),
    ("欧洲与西方武技", "欧洲历史剑术", "De Fechtbuch Talhoffer 005.jpg", "塔尔霍夫战斗书 · 005", "中世纪战斗架势与攻防。"),
    ("欧洲与西方武技", "欧洲历史剑术", "De Fechtbuch Talhoffer 015.jpg", "塔尔霍夫战斗书 · 015", "中世纪战斗架势与攻防。"),
    ("欧洲与西方武技", "欧洲历史剑术", "De Fechtbuch Talhoffer 025.jpg", "塔尔霍夫战斗书 · 025", "中世纪战斗架势与攻防。"),
    ("欧洲与西方武技", "欧洲历史剑术", "De Fechtbuch Talhoffer 035.jpg", "塔尔霍夫战斗书 · 035", "中世纪战斗架势与攻防。"),
    ("欧洲与西方武技", "欧洲历史剑术", "De Fechtbuch Talhoffer 045.jpg", "塔尔霍夫战斗书 · 045", "中世纪战斗架势与攻防。"),
    ("欧洲与西方武技", "欧洲历史剑术", "De Fechtbuch Talhoffer 055.jpg", "塔尔霍夫战斗书 · 055", "中世纪战斗架势与攻防。"),
    ("欧洲与西方武技", "击剑", "Canne-escrime - Cane and stick fencing etc - Public domain book illustration from French encyclopedia Larousse du XXème siècle 1932.jpg", "手杖击剑", "法国手杖击剑架势与技术。"),
    ("欧洲与西方武技", "击剑", "Fencing (PSF).png", "击剑姿态 · 一", "击剑握剑、距离与身体线条。"),
    ("欧洲与西方武技", "击剑", "Fencing 2 (PSF).png", "击剑姿态 · 二", "击剑攻防姿态。"),
    ("欧洲与西方武技", "击剑", "Angelo Domenico Malevolti Fencing Print, 1763.JPG", "安吉洛击剑图谱", "1763 年击剑教学版画。"),
    ("欧洲与西方武技", "击剑", "Gerard Thibault Mysterious Circle.jpg", "蒂博神秘圆", "西班牙击剑的步法和几何关系。"),
    ("欧洲与西方武技", "法国踢腿术", "Methode Leboucher 2.jpg", "勒布歇技法 · 二", "法国踢腿术历史教学图。"),
    ("欧洲与西方武技", "法国踢腿术", "Methode Leboucher 3.jpg", "勒布歇技法 · 三", "法国踢腿术历史教学图。"),
    ("欧洲与西方武技", "法国踢腿术", "Garde mixte1.jpg", "混合警戒式", "拳击与踢腿术混合警戒姿态。"),
    ("通用格斗与训练", "通用攻防", "Generic fighting style GrabTechnique 1.svg", "抓握技术 · 一", "通用抓握与防守位置。"),
    ("通用格斗与训练", "通用攻防", "Generic fighting style GrabTechnique 2.svg", "抓握技术 · 二", "通用抓握与控制位置。"),
    ("通用格斗与训练", "通用攻防", "Generic fighting style GrabTechnique 3.svg", "抓握技术 · 三", "通用抓握与解脱位置。"),
    ("通用格斗与训练", "通用攻防", "Kick checking diagram.svg", "提膝挡踢", "低踢防守的提膝与支撑。"),
    ("通用格斗与训练", "通用攻防", "Punch counter mid kick.svg", "踢击中拳法反击", "对方踢击时的拳法反击。"),
    ("通用格斗与训练", "受身", "Mae ukemi.svg", "前受身", "向前倒地的安全受身。"),
    ("通用格斗与训练", "受身", "Yoko ukemi.svg", "侧受身", "侧向倒地的安全受身。"),
    ("通用格斗与训练", "受身", "Ushiro ukemi.svg", "后受身", "向后倒地的安全受身。"),
    ("通用格斗与训练", "近身格斗", "MCRP3-02Bfig8-6twohwristlock.png", "双手腕锁", "海军陆战队近身格斗腕锁。"),
    ("通用格斗与训练", "近身格斗", "MCRP3-02Bfig7-1guard.png", "地面防守", "地面防守姿势。"),
    ("通用格斗与训练", "近身格斗", "Side choke.svg", "侧面绞技", "侧面控制与绞技示意。"),
    ("通用格斗与训练", "越武道", "Vovinam vophuc 1.png", "越武道架势", "越武道基本架势。"),
]


def diagram_id(title: str) -> str:
    return "diagram_" + hashlib.sha256(title.encode("utf-8")).hexdigest()[:10]


def fetch_with_retry(client: CommonsClient, title: str, attempts: int = 4):
    page_url = "https://commons.wikimedia.org/wiki/" + urllib.parse.quote("File:" + title.replace(" ", "_"))
    for attempt in range(attempts):
        try:
            image_width = 1800 if Path(title).suffix.lower() in {".jpg", ".jpeg", ".png", ".svg"} else None
            return client.fetch(page_url, image_width=image_width)
        except urllib.error.HTTPError as error:
            if error.code != 429 or attempt + 1 == attempts:
                raise
            time.sleep(15 * (attempt + 1))
    raise RuntimeError("unreachable")


def download_with_retry(client: CommonsClient, url: str, destination: Path, attempts: int = 4) -> dict:
    for attempt in range(attempts):
        try:
            return client.download(url, destination)
        except urllib.error.HTTPError as error:
            if error.code != 429 or attempt + 1 == attempts:
                raise
            time.sleep(15 * (attempt + 1))
    raise RuntimeError("unreachable")


def main() -> int:
    parser = argparse.ArgumentParser(description="下载中外武术动作图谱并保留来源")
    parser.add_argument("--data-root", type=Path, default=DATA_ROOT)
    parser.add_argument("--delay", type=float, default=2.0)
    args = parser.parse_args()
    root = args.data_root.resolve()
    client = CommonsClient()
    catalog_path = root / "catalog" / "diagram_catalog.json"
    previous = json.loads(catalog_path.read_text(encoding="utf-8")) if catalog_path.is_file() else {}
    previous_entries = {entry["diagram_id"]: entry for entry in previous.get("entries", [])}
    derived = [entry for entry in previous.get("entries", []) if entry.get("derived_from")]
    entries = []
    errors = []
    source_ids = {diagram_id(source[2]) for source in SOURCES}
    source_titles = {source[2] for source in SOURCES}
    unavailable = previous.get("unavailable", []) + [error for error in previous.get("errors", []) if error["title"] not in source_titles]

    def save_catalog() -> None:
        catalog_path.parent.mkdir(parents=True, exist_ok=True)
        processed = {entry["diagram_id"] for entry in entries}
        pending = [entry for entry in previous.get("entries", []) if entry["diagram_id"] in source_ids and entry["diagram_id"] not in processed and not entry.get("derived_from")]
        catalog = {
            "schema_version": 1,
            "provider": "Wikimedia Commons",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "entries": entries + pending + derived,
            "errors": errors,
            "unavailable": unavailable,
        }
        catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")

    for index, (family, style, title, name, note) in enumerate(SOURCES):
        item_id = diagram_id(title)
        suffix = Path(urllib.parse.urlsplit("https://commons.wikimedia.org/" + title).path).suffix.lower()
        destination = root / "diagrams" / family / style / f"{item_id}{suffix}"
        try:
            if item_id in previous_entries and destination.is_file():
                entry = previous_entries[item_id]
            else:
                info, raw, request_url = fetch_with_retry(client, title)
                destination.parent.mkdir(parents=True, exist_ok=True)
                download_url = info.get("download_url", info["original_url"])
                download_suffix = Path(urllib.parse.urlsplit(download_url).path).suffix.lower()
                if download_suffix in {".jpg", ".jpeg", ".png", ".gif", ".svg"}:
                    destination = destination.with_suffix(download_suffix)
                if destination.is_file():
                    receipt = {"url": download_url, "skipped": "existing file"}
                else:
                    receipt = download_with_retry(client, download_url, destination)
                metadata_path = root / "diagrams" / "_internal" / "sources" / f"{item_id}.json"
                metadata_path.parent.mkdir(parents=True, exist_ok=True)
                metadata_path.write_bytes(raw)
                entry = {
                    "diagram_id": item_id,
                    "family": family,
                    "style": style,
                    "name": name,
                    "note": note,
                    "kind": "manual" if suffix == ".pdf" else "image",
                    "path": destination.relative_to(root).as_posix(),
                    "page_url": info["page_url"],
                    "original_url": info["original_url"],
                    "download_url": download_url,
                    "creator": info["creator"],
                    "license": info["license"],
                    "license_url": info["license_url"],
                    "technical": info["technical"],
                    "retrieved_at": datetime.now(timezone.utc).isoformat(),
                    "sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
                    "bytes": destination.stat().st_size,
                    "download": receipt,
                    "api_request_url": request_url,
                    "metadata_path": metadata_path.relative_to(root).as_posix(),
                }
                time.sleep(args.delay)
            entries.append(entry)
            save_catalog()
            print(f"[{index + 1}/{len(SOURCES)}] {item_id} {name}", flush=True)
        except Exception as error:
            errors.append({"title": title, "error": str(error)})
            save_catalog()
            print(f"[{index + 1}/{len(SOURCES)}] ERROR {title}: {error}", flush=True)
    print(json.dumps({"ok": not errors, "downloaded": len(entries), "derived": len(derived), "errors": errors, "catalog": str(catalog_path)}, ensure_ascii=False))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
