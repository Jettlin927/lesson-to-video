"""Cover art direction: position the title, lesson goals and product screenshot as a spread."""

# Grid areas, columns, rows and alignment of the main title.
# t = title block, g = learning goals, i = image.
SPREADS = {
    "awesome-tech": ('"t t" "g i"', "0.8fr 1.7fr", "0.7fr 1.3fr", "start"),
    "awesome-luxury": ('". t i" ". g i"', "0.14fr 1fr 1.28fr", "1.15fr 1fr", "end"),
    "guizang-magazine": ('"i t" "i g"', "1.4fr 1fr", "1.4fr 1fr", "end"),
    "guizang-swiss": ('"t i" "t g"', "1.15fr 1fr", "1.6fr 0.8fr", "center"),
    "studio-blueprint": ('"i t" "g g"', "1.45fr 1fr", "1.8fr 0.65fr", "start"),
    "studio-pastel": ('"t g" "i i"', "1.25fr 1fr", "0.85fr 1.35fr", "center"),
    "alizarin": ('"t i" "g i"', "1fr 1.15fr", "1.2fr 1fr", "end"),
    "midnight-blue": ('"i i" "t g"', "1.28fr 1fr", "1.3fr 0.85fr", "center"),
    "studio-bauhaus": ('"g t" "i t"', "1.25fr 1fr", "0.82fr 1.3fr", "end"),
    "studio-corporate-clean": ('"t t i" "g g i"', "0.28fr 0.65fr 1.42fr", "1.1fr 0.95fr", "center"),
    "studio-japanese-minimal": ('"i . t" "g . t"', "1.45fr 0.06fr 0.9fr", "1.7fr 0.88fr", "center"),
    "studio-editorial-serif": ('"t t" "i g"', "1.45fr 1fr", "0.83fr 1.4fr", "end"),
    "studio-neo-brutalism": ('"g t" "i i"', "1fr 1.22fr", "0.94fr 1.3fr", "end"),
    "studio-terminal-green": ('"t i" "g g"', "0.9fr 1.52fr", "1.55fr 0.72fr", "start"),
    "studio-academic-paper": ('". t ." "g i i"', "0.95fr 1.35fr 0.32fr", "0.86fr 1.32fr", "center"),
    "studio-magazine-bold": ('"g i" "t t"', "0.8fr 1.54fr", "1.35fr 0.85fr", "end"),
    "studio-midcentury": ('"i g" "i t"', "1.18fr 1fr", "0.95fr 1.15fr", "start"),
    "studio-news-broadcast": ('"i i" "g t"', "1fr 1.22fr", "1.38fr 0.9fr", "start"),
    "studio-nord": ('"t . i" "g . i"', "1fr 0.07fr 1.36fr", "1.3fr 0.95fr", "start"),
    "studio-memphis-pop": ('"t g" "t i"', "0.92fr 1.32fr", "0.87fr 1.45fr", "center"),
    "awesome-paper-notes": ('"g i" "t i"', "0.95fr 1.3fr", "1fr 1.15fr", "end"),
    "awesome-blue-orange": ('"t t ." "i i g"', "0.75fr 0.8fr 0.92fr", "0.77fr 1.45fr", "center"),
    "awesome-soft-relief": ('"i t" "g t"', "1.38fr 0.95fr", "1.48fr 0.8fr", "end"),
    "awesome-vermilion": ('". g t" "i i t"', "0.33fr 0.92fr 0.85fr", "0.9fr 1.48fr", "start"),
}


def cover_css(template):
    areas, cols, rows, align = SPREADS[template]
    return f"""
    .slide.cover .cover-content {{ grid-template-areas:{areas};grid-template-columns:{cols};
      grid-template-rows:{rows};align-items:stretch;gap:20px 30px;min-height:0;padding-top:12px; }}
    .slide.cover .cover-copy {{grid-area:t;align-self:{align};min-width:0;}}
    .slide.cover .cover-content h1 {{margin:0;font-size:46px;line-height:1.22;}}
    .slide.cover .cover-subtitle {{margin:12px 0 0;font-size:24px;line-height:1.35;}}
    .slide.cover .cover-objectives {{grid-area:g;align-self:center;min-width:0;margin:0;gap:9px;
      border-left:2px solid currentColor;padding-left:17px;}}
    .slide.cover .cover-objective {{font-size:22px;line-height:1.42;overflow-wrap:anywhere;}}
    .slide.cover .cover-objectives.compact {{gap:5px;}}
    .slide.cover .cover-objectives.compact .cover-objective {{font-size:19px;line-height:1.32;}}
    .slide.cover .cover-content .cover-evidence {{grid-area:i;height:auto;min-height:0;align-self:stretch;transform:none;}}
    .slide.cover .cover-content .cover-evidence .image-field {{min-height:0;}}
    .slide.cover .cover-content.no-evidence .cover-subtitle {{grid-area:g;align-self:center;}}
    .slide.cover .cover-content.no-evidence .cover-objectives {{grid-area:i;}}
    """ + ({
      "guizang-swiss": ".slide.cover .cover-objectives {color:#16181d;background:#fbfbf9;padding:12px 18px;}",
      "alizarin": ".slide.cover {background:linear-gradient(90deg,#bc3529 0 47%,#fffcf9 47%);}.slide.cover .cover-copy,.slide.cover .cover-objectives {background:#bc3529;}",
    }.get(template, ""))
