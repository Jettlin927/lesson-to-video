"""Dependency-free registry for HTML style selection and generation.

2026-12 redesign: every style is an independent local implementation
(assets/compositions/<id>.css). `lineage` names the aesthetic it draws on and
`palette` lists its colour system; brands are cited only as colour/layout
inspiration — no logos, names or other brand assets appear in the slides.
`source` / `author` keep the record of the earlier design reference.
"""

_REWRITE = "2026-12 重新设计：本地独立实现，未包含上游代码或素材"


def _style(title, category, description, lineage, palette, source, author, license_note=_REWRITE):
    return {
        "title": title,
        "category": category,
        "description": description,
        "lineage": lineage,
        "palette": palette,
        "source": source,
        "author": author,
        "license": license_note,
        "tags": [category],
    }


_AWESOME = "https://github.com/software-ai-life/Awesome-PPT-Design-Skills/tree/75273f06172d1b174ee4a19cec6a875377924559/"
_STUDIO = "https://github.com/lewislulu/html-ppt-skill/blob/fd1629067909ff55b36b905476de4e5f26062a1f/assets/themes/"
_GUIZANG = "https://github.com/op7418/guizang-ppt-skill/blob/93d21bf4a73a851907a6eb00acbf30618236667a/assets/"
_LIBRE = "https://github.com/dohliam/libreoffice-impress-templates/tree/7bdfa347c6fbdc784e788f1108f2df848af19d6e/lo51-templates/"

STYLES = {
    "awesome-tech": _style(
        "电蓝技术编辑", "清晰商务",
        "白底、石墨黑大标题和一抹电光蓝，灰色圆角台面托住截图，像产品发布会一样干净。",
        "苹果发布会式产品叙事 · Dieter Rams「少，但更好」",
        [["纯白", "#FFFFFF"], ["浅灰台", "#F5F5F7"], ["石墨黑", "#1D1D1F"], ["次级灰", "#6E6E73"], ["电光蓝", "#0071E3"]],
        _AWESOME + "futuristic-tech-editorial-ppt-skill", "software-ai-life（早期设计参考）"),
    "awesome-luxury": _style(
        "米白极简品牌", "纸感编辑",
        "象牙白底、驼色细线和居中衬线标题，罗马数字编号，留白像精品画册。",
        "安静奢华 · 爱马仕、Loro Piana 式驼色与象牙白，古典中轴对称",
        [["象牙白", "#F6F1E8"], ["羊绒米", "#ECE3D4"], ["浓缩咖啡", "#2B2420"], ["驼色", "#A07A4C"], ["灰褐", "#8A7D70"]],
        _AWESOME + "minimalist-luxury-branding-ppt-skill", "software-ai-life（早期设计参考）"),
    "guizang-magazine": _style(
        "归藏 · 墨色杂志", "纸感编辑",
        "墨黑与新闻纸两色，粗细双线页眉、超大衬线标题，章节页整页反白。",
        "经典黑白杂志 · Brodovitch 时代的高反差衬线大字与牛津双线",
        [["新闻纸", "#F2EFE8"], ["墨黑", "#141412"], ["铅灰", "#3C3A36"], ["纸灰", "#C9C3B7"]],
        _GUIZANG + "template.html", "归藏（op7418），早期版式参考", "AGPL-3.0 上游仅作版式参考；" + _REWRITE),
    "guizang-swiss": _style(
        "归藏 · 瑞士蓝", "清晰商务",
        "克莱因蓝色块、粗黑分隔线和严格网格，超大数字一眼看清层级。",
        "瑞士国际主义 · Müller-Brockmann 网格系统 + 国际克莱因蓝",
        [["克莱因蓝", "#002FA7"], ["纸白", "#F4F4F0"], ["纯黑", "#0D0D0D"], ["中灰", "#6B6B6B"]],
        _GUIZANG + "template-swiss.html", "归藏（op7418），早期版式参考", "AGPL-3.0 上游仅作版式参考；" + _REWRITE),
    "studio-blueprint": _style(
        "深蓝工程图", "深色技术",
        "普鲁士蓝网格、图框标题栏和圆圈零件编号，琥珀色只标重点。",
        "蓝晒工程图 · 机械制图的图框、标题栏与零件气泡编号",
        [["普鲁士蓝", "#0F3D73"], ["晒图白", "#EAF4FF"], ["浅钴", "#8FB3D9"], ["标注琥珀", "#FFC857"]],
        _STUDIO + "blueprint.css", "lewis（HTML PPT Studio，早期设计参考）"),
    "studio-pastel": _style(
        "奶油马卡龙", "温暖叙事",
        "奶油底配玫瑰、开心果、薰衣草三色，居中对称、拱门画框，轻快但不幼稚。",
        "巴黎甜点店马卡龙色 · 韦斯·安德森式对称构图",
        [["奶油", "#FBF3EA"], ["玫瑰", "#F4B6C2"], ["开心果", "#CDE5B8"], ["薰衣草", "#DCD0F2"], ["李子棕", "#3A2E39"]],
        "https://github.com/lewislulu/html-ppt-skill/blob/fd1629067909ff55b36b905476de4e5f26062a1f/templates/full-decks/xhs-pastel-card/index.html",
        "lewis（HTML PPT Studio，早期设计参考）"),
    "alizarin": _style(
        "珊瑚白教学", "清晰商务",
        "白桦木色底、珊瑚红大圆和柔和卡片，明亮投屏、亲和好读。",
        "北欧明亮教室 · 白桦木色与北欧印花式的大块珊瑚红平涂",
        [["白桦", "#FBF8F4"], ["珊瑚红", "#EC5F4A"], ["浅珊瑚", "#FDE8E3"], ["石墨", "#22262E"], ["雾灰", "#7A808A"]],
        _LIBRE + "alizarin", "Jun NOGATA（CC0 原模板，早期参考）"),
    "midnight-blue": _style(
        "深蓝青绿教学", "深色技术",
        "藏青底上的石青、石绿两色，章节页叠出青绿山峦，夜间投屏不刺眼。",
        "《千里江山图》石青石绿 · 藏青夜色版",
        [["藏青", "#0F1B2D"], ["石青", "#2F6FB0"], ["石绿", "#3FB59A"], ["月白", "#EEF3F6"], ["泥金", "#C9A45C"]],
        _LIBRE + "midnight-blue", "Jun NOGATA（CC0 原模板，早期参考）"),
    "studio-bauhaus": _style(
        "包豪斯几何", "鲜明图形",
        "红黄蓝三原色配圆、方、三角，粗黑线分区，概念关系一目了然。",
        "包豪斯 · 康定斯基的色形对应（黄三角、红方、蓝圆）",
        [["米纸", "#F1ECE1"], ["包豪斯红", "#D6322B"], ["铬黄", "#F2C12E"], ["群青", "#1F4E9C"], ["墨黑", "#121212"]],
        _STUDIO + "bauhaus.css", "lewis（HTML PPT Studio，早期设计参考）"),
    "studio-corporate-clean": _style(
        "商务白蓝", "清晰商务",
        "海军蓝侧栏、结论式标题和深青强调，表格和步骤像咨询报告一样利落。",
        "咨询报告的结论式标题 · Paul Rand 式理性企业设计",
        [["白", "#FFFFFF"], ["午夜海军蓝", "#0B1F3A"], ["深青", "#00857C"], ["冷灰", "#F3F5F8"], ["石板灰", "#6B7A90"]],
        _STUDIO + "corporate-clean.css", "lewis（HTML PPT Studio，早期设计参考）"),
    "studio-japanese-minimal": _style(
        "日式静谧", "纸感编辑",
        "生成色纸面、墨色细线和一点藍，竖排小标与大量留白，安静克制。",
        "無印式的「空」与侘寂 · 生成色、墨、藍",
        [["生成色", "#F5F3EE"], ["墨", "#2B2A27"], ["藍", "#2C4F73"], ["利休鼠", "#8F897F"]],
        _STUDIO + "japanese-minimal.css", "lewis（HTML PPT Studio，早期设计参考）"),
    "studio-editorial-serif": _style(
        "暖纸书刊", "纸感编辑",
        "暖纸底、书页式版心和红色题字，首字下沉、目录点线，适合讲方法。",
        "古典书籍排印 · Tschichold 版心比例与中世纪手抄本的红字标题",
        [["暖纸", "#F3ECE0"], ["墨褐", "#2A2019"], ["朱红题字", "#A13A24"], ["旧纸线", "#D5C8B4"]],
        _STUDIO + "editorial-serif.css", "lewis（HTML PPT Studio，早期设计参考）"),
    "studio-neo-brutalism": _style(
        "明黄硬边", "鲜明图形",
        "信号黄、粗黑描边和硬阴影，标题打荧光底，重点像贴纸一样跳出来。",
        "新粗野主义网页 · 工业信号黄与硬阴影",
        [["信号黄", "#FFD400"], ["纯黑", "#000000"], ["纸白", "#FFFEF5"], ["浅黄", "#FFF3B0"]],
        _STUDIO + "neo-brutalism.css", "lewis（HTML PPT Studio，早期设计参考）"),
    "studio-terminal-green": _style(
        "终端绿字", "深色技术",
        "终端黑底、磷光绿提示符和等宽字，窗口式截图，适合技术流程。",
        "VT100 磷光终端 · 命令行提示符与 ASCII 边框",
        [["终端黑", "#0A0F0B"], ["磷光绿", "#39FF88"], ["薄荷白", "#D7F5DF"], ["暗绿线", "#1F4D33"]],
        _STUDIO + "terminal-green.css", "lewis（HTML PPT Studio，早期设计参考）"),
    "studio-academic-paper": _style(
        "学术讲义", "纸感编辑",
        "讲义白底、主栏加边注、三线表和「图 1」式图注，适合严谨解释。",
        "Edward Tufte 讲义 · 主栏 + 边注、三线表、牛津蓝",
        [["讲义白", "#FFFFF8"], ["墨黑", "#111111"], ["牛津蓝", "#1F3B73"], ["铅笔灰", "#6B6B6B"]],
        _STUDIO + "academic-paper.css", "lewis（HTML PPT Studio，早期设计参考）"),
    "studio-magazine-bold": _style(
        "大胆杂志", "鲜明图形",
        "超大黑体、国际橙色块和极端黑白对比，适合短句主张。",
        "当代商业杂志封面 · 超大黑体与国际橙",
        [["纸白", "#F4F1EA"], ["纯黑", "#0B0B0B"], ["国际橙", "#FF4F00"]],
        _STUDIO + "magazine-bold.css", "lewis（HTML PPT Studio，早期设计参考）"),
    "studio-midcentury": _style(
        "复古工作室", "温暖叙事",
        "奶油底、胡桃木画框和芥末黄、水鸭青圆形，适合讲故事与复盘。",
        "丹麦中古现代 · Eames、Jacobsen 时代的柚木、芥末黄与水鸭青",
        [["奶油", "#F2E9D8"], ["胡桃木", "#5A3E2B"], ["芥末黄", "#E0A526"], ["水鸭青", "#2F7C7A"], ["焦橙", "#C8642A"]],
        _STUDIO + "midcentury.css", "lewis（HTML PPT Studio，早期设计参考）"),
    "studio-news-broadcast": _style(
        "新闻演播", "清晰商务",
        "碳黑标题条、赛车红标签和底部信息条，规则与结论像直播字幕一样醒目。",
        "赛事演播包装 · 法拉利式赛车红配碳纤黑，一道摩德纳黄细条",
        [["赛车红", "#D40000"], ["碳纤黑", "#151515"], ["纯白", "#FFFFFF"], ["摩德纳黄", "#FFD000"], ["银灰", "#EDEDED"]],
        _STUDIO + "news-broadcast.css", "lewis（HTML PPT Studio，早期设计参考）"),
    "studio-nord": _style(
        "北境灰蓝", "深色技术",
        "极夜灰底、霜蓝强调和圆角面板，层次安静，适合长课。",
        "北欧极夜 · Nord 色系（极夜灰、霜蓝、极光）",
        [["极夜", "#2E3440"], ["深霜", "#3B4252"], ["雪白", "#ECEFF4"], ["霜蓝", "#88C0D0"], ["极光紫", "#B48EAD"]],
        _STUDIO + "nord.css", "lewis（HTML PPT Studio，早期设计参考）"),
    "studio-memphis-pop": _style(
        "孟菲斯拼贴", "鲜明图形",
        "热粉、湖蓝、柠檬黄撞色和波点、波浪线，正文仍在白卡里清楚可读。",
        "孟菲斯设计 · Sottsass 的波点、波浪线与撞色",
        [["奶白", "#FFF5E6"], ["热粉", "#FF4FA0"], ["湖蓝", "#00B8B0"], ["柠檬黄", "#FFD23F"], ["墨黑", "#1B1B1B"]],
        _STUDIO + "memphis-pop.css", "lewis（HTML PPT Studio，早期设计参考）"),
    "awesome-paper-notes": _style(
        "纸感手记", "纸感编辑",
        "点阵纸、钢笔蓝批注和荧光笔划重点，截图贴着纸胶带，像在讲思路。",
        "日系手帐 · 点阵纸、钢笔蓝与荧光笔",
        [["点阵纸", "#F7F3E8"], ["钢笔蓝", "#2F5AA8"], ["荧光黄", "#FFE066"], ["墨灰", "#2B2B33"]],
        _AWESOME + "japanese-hand-drawn-editorial-ppt-skill", "software-ai-life（早期设计参考）"),
    "awesome-blue-orange": _style(
        "蓝橙编辑", "温暖叙事",
        "粉蓝色块配一道赛车橙条纹，号码圆牌标步骤，适合方法教学。",
        "经典赛车涂装的粉蓝配橙 · 号码圆牌",
        [["粉蓝", "#9DC6E8"], ["赛车橙", "#F06A28"], ["奶白", "#F6F2EA"], ["深蓝灰", "#1C2733"]],
        _AWESOME + "modern-illustration-editorial-ppt-skill", "software-ai-life（早期设计参考）"),
    "awesome-soft-relief": _style(
        "柔和浮雕", "温暖叙事",
        "瓷白底上的浮雕卡片和知更鸟蛋蓝点缀，圆润柔和，适合入门练习。",
        "柔和浮雕界面 · 瓷白与知更鸟蛋蓝（灵感来自 Tiffany 经典蓝）",
        [["瓷白", "#EEF2F1"], ["知更鸟蛋蓝", "#81D8D0"], ["深青", "#127F7A"], ["石墨绿", "#2C3B3A"]],
        _AWESOME + "soft-3d-clay-ppt-skill", "software-ai-life（早期设计参考）"),
    "awesome-vermilion": _style(
        "朱印留白", "纸感编辑",
        "宣纸底、竖排标题和朱砂印章页码，大片留白，适合讲概念和总结。",
        "宋式文人美学 · 宣纸、墨与朱砂印",
        [["宣纸", "#F4EFE4"], ["墨", "#1E1A16"], ["朱砂", "#C23A2B"], ["淡墨", "#8A8174"]],
        _AWESOME + "japanese-style-ppt-skill", "software-ai-life（早期设计参考）"),
    # ---- 2026-12 新增：国际一线品牌美学（只借鉴色彩与版式结构，不使用任何标志、名称或纹样商标）
    "lux-couture-noir": _style(
        "黑白高定", "高定时装",
        "珍珠白与墨黑两色，宽字距几何标题、N° 编号和绗缝菱格章节页，克制到只剩结构。",
        "巴黎高定 · 黑白二色、绗缝菱格与 N° 编号（灵感来自香奈儿的黑白语汇）",
        [["珍珠白", "#FBFAF7"], ["墨黑", "#0A0A0A"], ["炭灰", "#3B3B3B"], ["米灰", "#F0ECE5"], ["淡金", "#D9C08A"]],
        "本地原创", "lesson-to-video", "本地原创实现"),
    "lux-trunk-heritage": _style(
        "硬箱旅行", "高定时装",
        "帆布驼底、马鞍皮包边与黄铜铆钉，标签做成行李吊牌，章节页像打开的硬箱盖。",
        "十九世纪巴黎旅行硬箱 · 皮革包边、黄铜铆钉与行李吊牌（灵感来自老牌箱包工艺）",
        [["帆布驼", "#EFE6D6"], ["马鞍棕", "#5B3A28"], ["黄铜", "#C79A4B"], ["干邑", "#9B6A2F"], ["深褐", "#2B1E15"]],
        "本地原创", "lesson-to-video", "本地原创实现"),
    "lux-oyster-green": _style(
        "腕表绿金", "名品工艺",
        "皇家绿表盘、金色刻度和凹槽表圈，章节页像一枚放大的表盘，编号像金色时标。",
        "瑞士高级制表 · 皇家绿表盘、金色时标与凹槽表圈（灵感来自日内瓦名表的绿金配色）",
        [["象牙白", "#F6F5EF"], ["皇家绿", "#0B5A40"], ["深表盘", "#063A2A"], ["表金", "#A8843A"], ["香槟金", "#D9BD7A"]],
        "本地原创", "lesson-to-video", "本地原创实现"),
    "lux-jewel-box": _style(
        "宝石红盒", "名品工艺",
        "漆红礼盒、金色圆点饰带和双层金线框，内页是象牙缎面，适合讲高价值方法论。",
        "巴黎和平街珠宝礼盒 · 漆红、金色饰带与双金线（灵感来自卡地亚红盒）",
        [["象牙缎", "#F8F3EA"], ["漆红", "#8F1D2C"], ["深红", "#6E1420"], ["饰金", "#C3A061"], ["浅金", "#E3C996"]],
        "本地原创", "lesson-to-video", "本地原创实现"),
    "lux-intrecciato": _style(
        "编织绿", "高定时装",
        "沙色底配一抹鹦鹉绿，章节页铺满斜向编织纹，粗黑无衬线，不靠任何标识也有辨识度。",
        "威尼斯皮革编织 · 无标识的编织纹与鹦鹉绿（灵感来自葆蝶家的「不靠标志」）",
        [["沙色", "#EFE8DC"], ["鹦鹉绿", "#0D7E47"], ["巧克力", "#3A2A1F"], ["奶白", "#F8F4EC"], ["墨棕", "#1F1813"]],
        "本地原创", "lesson-to-video", "本地原创实现"),
    "lux-salmon-press": _style(
        "财经粉报", "名品工艺",
        "三文鱼粉报纸底、粗细双线报头、衬线标题和表格等宽数字，像一份财经日报。",
        "财经大报 · 三文鱼粉新闻纸、酒红报头线与等宽数字（灵感来自《金融时报》）",
        [["粉报纸", "#FFF1E5"], ["墨黑", "#33302E"], ["酒红", "#990F3D"], ["牛津蓝", "#0F5499"], ["青绿", "#0D7680"]],
        "本地原创", "lesson-to-video", "本地原创实现"),
    "lux-rangefinder": _style(
        "旁轴银黑", "名品工艺",
        "黑色皮纹机身、拉丝银顶盖和一颗红点，截图四角加取景框亮线，适合软件实操。",
        "德国旁轴相机 · 黑皮纹、拉丝银与红点（灵感来自徕卡）",
        [["机身黑", "#141414"], ["拉丝银", "#D6D6D2"], ["红点", "#E2001A"], ["银灰", "#C4C4C0"], ["纸白", "#F2F2F0"]],
        "本地原创", "lesson-to-video", "本地原创实现"),
    "lux-pink-pp": _style(
        "高定粉", "高定时装",
        "从头到脚一种热粉，正文用酒红保证可读，Didone 斜体大数字，章节页整页粉色。",
        "罗马高定的单色粉 · 一种热粉贯穿全身（灵感来自 Valentino 的 Pink PP）",
        [["高定粉", "#D8137A"], ["浅粉", "#FDE6EF"], ["酒红", "#46081F"], ["玫瑰", "#6E2443"], ["纯白", "#FFFFFF"]],
        "本地原创", "lesson-to-video", "本地原创实现"),
    "lux-orange-box": _style(
        "礼盒橙", "高定时装",
        "礼盒橙、深棕缎带和奶油色衬纸，粗衬线标题下系一条缎带，章节页就是那只橙盒。",
        "巴黎马具老店的橙色礼盒 · 橙盒、棕色缎带与奶油衬纸（灵感来自爱马仕橙盒）",
        [["礼盒橙", "#EF6B1F"], ["缎带棕", "#4B2A1A"], ["奶油", "#FBF3E8"], ["深棕", "#2A1A12"]],
        "本地原创", "lesson-to-video", "本地原创实现"),
    "lux-apothecary": _style(
        "琥珀药剂", "名品工艺",
        "米色药剂标签、细黑框线和衬线正文，章节页是琥珀玻璃瓶上贴的一张标签。",
        "墨尔本药剂师瓶 · 琥珀玻璃、米色标签与成分表（灵感来自 Aesop）",
        [["标签米", "#F3EFE6"], ["琥珀", "#9A5B1E"], ["深琥珀", "#5A3210"], ["墨", "#1F1D1A"], ["橄榄灰", "#7D786C"]],
        "本地原创", "lesson-to-video", "本地原创实现"),
    "lux-cannage": _style(
        "蒙田灰", "高定时装",
        "特里亚农灰、珍珠白与石墨，章节页铺藤编格纹，椭圆勋章框住编号，中轴对称。",
        "蒙田大道高定 · 灰白黑、藤编格纹与路易十六勋章（灵感来自迪奥的灰）",
        [["珍珠白", "#F4F2EF"], ["蒙田灰", "#CFC9C1"], ["石墨", "#2B2927"], ["灰褐", "#6F655C"]],
        "本地原创", "lesson-to-video", "本地原创实现"),
    "lux-champagne-deco": _style(
        "香槟夜宴", "名品工艺",
        "夜黑底、金箔渐变数字和放射光芒，阶梯形装饰角，像一场 1925 年的香槟晚宴。",
        "装饰艺术香槟晚宴 · 夜黑、金箔、放射纹与阶梯框（灵感来自兰斯酒窖与 1925 巴黎装饰艺术展）",
        [["夜黑", "#0F0E0C"], ["香槟金", "#D6BF86"], ["金箔", "#F1DFAA"], ["奶油", "#F3EAD7"], ["深金", "#8C7340"]],
        "本地原创", "lesson-to-video", "本地原创实现"),
}
