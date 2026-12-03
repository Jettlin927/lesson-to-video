"""Studio-grade typography, surface tokens, and atmospheric craft for all 24 styles.

Loaded after theme & composition CSS so every style gains cohesive design tokens,
clean non-SimSun typography, atmospheric backgrounds, full-bleed section dividers,
and safe grid rules for structured teaching layouts (section/table/formula/metrics/quote).
"""

SERIF_STACK = "'Source Han Serif SC','Noto Serif SC','Songti SC','STZhongsong','STSong',Georgia,serif"
SANS_STACK = "'HarmonyOS Sans SC','MiSans','PingFang SC','Microsoft YaHei UI','Segoe UI',sans-serif"
MONO_STACK = "'JetBrains Mono','Cascadia Mono',Consolas,ui-monospace,monospace"

# Per-style tokens:
# family: editorial | swiss | tech-light | dark-tech | warm-soft | brutal | graphic
# accent, accent_soft, surface, line, radius, section_bg, section_ink, section_accent,
# chrome_bg, display_font, body_font, atmosphere (CSS background on non-cover/non-section slides)
STYLE_TOKENS = {
    # === 8 Flagship Aesthetics ===
    "guizang-magazine": {
        "family": "editorial",
        "accent": "#9e3b24",
        "accent_soft": "rgba(158,59,36,.08)",
        "surface": "#fbf9f4",
        "line": "rgba(25,25,22,.16)",
        "radius": "2px",
        "shadow": "0 10px 28px rgba(25,25,22,.06)",
        "window_shadow": "0 20px 44px rgba(25,25,22,.14)",
        "section_bg": "radial-gradient(circle at 82% 24%, rgba(158,59,36,.32), transparent 52%), #171714",
        "section_ink": "#f4f1ea",
        "section_accent": "#e87858",
        "chrome_bg": "#eee9de",
        "display_font": SERIF_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "radial-gradient(ellipse at 92% 8%, rgba(186,152,110,.16), transparent 46%), radial-gradient(ellipse at 8% 92%, rgba(158,59,36,.06), transparent 42%), #f4f1ea",
    },
    "guizang-swiss": {
        "family": "swiss",
        "accent": "#0f47c8",
        "accent_soft": "rgba(15,71,200,.08)",
        "surface": "#ffffff",
        "line": "rgba(22,24,29,.18)",
        "radius": "0px",
        "shadow": "none",
        "window_shadow": "10px 10px 0 rgba(15,71,200,.14)",
        "section_bg": "radial-gradient(rgba(255,255,255,.16) 1px, transparent 1px) 0 0/22px 22px, #0f47c8",
        "section_ink": "#ffffff",
        "section_accent": "#ffd43b",
        "chrome_bg": "#eef2fb",
        "display_font": SANS_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "radial-gradient(rgba(15,71,200,.14) 1px, transparent 1px) 0 0/24px 24px, #fbfbf9",
    },
    "awesome-tech": {
        "family": "tech-light",
        "accent": "#2563eb",
        "accent_soft": "rgba(37,99,235,.08)",
        "surface": "#ffffff",
        "line": "#dbe5f5",
        "radius": "8px",
        "shadow": "0 10px 26px rgba(37,99,235,.07)",
        "window_shadow": "0 18px 40px rgba(15,23,42,.12), 6px 6px 0 rgba(37,99,235,.15)",
        "section_bg": "linear-gradient(rgba(255,255,255,.06) 1px, transparent 1px) 0 0/44px 44px, linear-gradient(90deg, rgba(255,255,255,.06) 1px, transparent 1px) 0 0/44px 44px, radial-gradient(circle at 80% 25%, rgba(56,189,248,.28), transparent 48%), #0b1224",
        "section_ink": "#f8fafc",
        "section_accent": "#38bdf8",
        "chrome_bg": "#f1f5fd",
        "display_font": SANS_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "linear-gradient(rgba(37,99,235,.045) 1px, transparent 1px) 0 0/48px 48px, linear-gradient(90deg, rgba(37,99,235,.045) 1px, transparent 1px) 0 0/48px 48px, radial-gradient(circle at 95% 5%, rgba(37,99,235,.09), transparent 36%), #ffffff",
    },
    "awesome-luxury": {
        "family": "editorial",
        "accent": "#94744c",
        "accent_soft": "rgba(148,116,76,.1)",
        "surface": "#fcf9f3",
        "line": "rgba(148,116,76,.28)",
        "radius": "4px",
        "shadow": "0 10px 28px rgba(74,57,36,.06)",
        "window_shadow": "0 20px 44px rgba(74,57,36,.12)",
        "section_bg": "radial-gradient(circle at 80% 20%, rgba(196,162,114,.22), transparent 50%), #1f1b16",
        "section_ink": "#f7f1e6",
        "section_accent": "#d4b383",
        "chrome_bg": "#f2eadf",
        "display_font": SERIF_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "radial-gradient(ellipse at 90% 10%, rgba(196,162,114,.16), transparent 45%), #f6f0e6",
    },
    "studio-pastel": {
        "family": "warm-soft",
        "accent": "#6c4ed9",
        "accent_soft": "rgba(108,78,217,.1)",
        "surface": "rgba(255,255,255,.88)",
        "line": "rgba(42,35,64,.1)",
        "radius": "18px",
        "shadow": "0 12px 30px rgba(42,35,64,.07)",
        "window_shadow": "0 20px 46px rgba(42,35,64,.12)",
        "section_bg": "radial-gradient(circle at 18% 82%, rgba(255,196,178,.36), transparent 48%), radial-gradient(circle at 84% 20%, rgba(167,139,250,.38), transparent 46%), #241e38",
        "section_ink": "#fbf8ff",
        "section_accent": "#f8b496",
        "chrome_bg": "#f5effb",
        "display_font": SANS_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "radial-gradient(ellipse at 95% 0%, rgba(255,209,184,.58), transparent 44%), radial-gradient(ellipse at 0% 95%, rgba(216,200,247,.52), transparent 44%), radial-gradient(ellipse at 50% 50%, rgba(200,236,216,.28), transparent 55%), #fef9f3",
    },
    "studio-blueprint": {
        "family": "dark-tech",
        "accent": "#38bdf8",
        "accent_soft": "rgba(56,189,248,.14)",
        "surface": "rgba(10,44,86,.78)",
        "line": "rgba(147,197,253,.28)",
        "radius": "4px",
        "shadow": "0 12px 30px rgba(2,14,32,.35)",
        "window_shadow": "0 20px 46px rgba(2,14,32,.5)",
        "section_bg": "linear-gradient(rgba(147,197,253,.1) 1px, transparent 1px) 0 0/32px 32px, linear-gradient(90deg, rgba(147,197,253,.1) 1px, transparent 1px) 0 0/32px 32px, #072852",
        "section_ink": "#eaf4ff",
        "section_accent": "#fbbf24",
        "chrome_bg": "#09305e",
        "display_font": SANS_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "linear-gradient(rgba(255,255,255,.06) 1px, transparent 1px) 0 0/32px 32px, linear-gradient(90deg, rgba(255,255,255,.06) 1px, transparent 1px) 0 0/32px 32px, radial-gradient(circle at 85% 15%, rgba(56,189,248,.18), transparent 45%), #0a3668",
    },
    "studio-neo-brutalism": {
        "family": "brutal",
        "accent": "#e11d48",
        "accent_soft": "#fff0f3",
        "surface": "#ffffff",
        "line": "#111111",
        "radius": "4px",
        "shadow": "6px 6px 0 #111111",
        "window_shadow": "8px 8px 0 #111111",
        "section_bg": "repeating-linear-gradient(45deg, rgba(255,221,51,.08) 0 12px, transparent 12px 24px), #111111",
        "section_ink": "#ffdd33",
        "section_accent": "#ffdd33",
        "chrome_bg": "#ffdd33",
        "display_font": SANS_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "radial-gradient(rgba(17,17,17,.14) 1.2px, transparent 1.2px) 0 0/22px 22px, #ffea5a",
    },
    "studio-terminal-green": {
        "family": "dark-tech",
        "accent": "#22c55e",
        "accent_soft": "rgba(34,197,94,.14)",
        "surface": "rgba(13,24,18,.9)",
        "line": "rgba(34,197,94,.32)",
        "radius": "6px",
        "shadow": "0 12px 30px rgba(0,0,0,.45)",
        "window_shadow": "0 20px 44px rgba(0,0,0,.6), 0 0 0 1px rgba(34,197,94,.35)",
        "section_bg": "radial-gradient(circle at 80% 25%, rgba(34,197,94,.24), transparent 50%), #070d0a",
        "section_ink": "#dcfce7",
        "section_accent": "#4ade80",
        "chrome_bg": "#0f1e16",
        "display_font": MONO_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "linear-gradient(rgba(34,197,94,.05) 1px, transparent 1px) 0 0/28px 28px, radial-gradient(circle at 88% 12%, rgba(34,197,94,.14), transparent 42%), #09110d",
    },

    # === 16 Derived & Elevated Sibling Styles ===
    "alizarin": {
        "family": "swiss",
        "accent": "#d93b2b",
        "accent_soft": "rgba(217,59,43,.09)",
        "surface": "#ffffff",
        "line": "rgba(217,59,43,.2)",
        "radius": "6px",
        "shadow": "0 10px 24px rgba(35,40,47,.06)",
        "window_shadow": "0 18px 40px rgba(35,40,47,.12)",
        "section_bg": "radial-gradient(circle at 85% 20%, rgba(255,255,255,.16), transparent 46%), #c83324",
        "section_ink": "#ffffff",
        "section_accent": "#ffe0d6",
        "chrome_bg": "#fff1ed",
        "display_font": SANS_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "linear-gradient(#d93b2b 0 168px, #fffcfa 168px)",
    },
    "midnight-blue": {
        "family": "dark-tech",
        "accent": "#2dd4bf",
        "accent_soft": "rgba(45,212,191,.13)",
        "surface": "rgba(24,38,53,.88)",
        "line": "rgba(45,212,191,.28)",
        "radius": "8px",
        "shadow": "0 12px 30px rgba(8,16,24,.35)",
        "window_shadow": "0 20px 44px rgba(8,16,24,.52)",
        "section_bg": "radial-gradient(circle at 82% 24%, rgba(45,212,191,.26), transparent 48%), #13202e",
        "section_ink": "#f0f9ff",
        "section_accent": "#2dd4bf",
        "chrome_bg": "#1a2b3c",
        "display_font": SANS_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "radial-gradient(circle at 90% 10%, rgba(45,212,191,.14), transparent 44%), #1d2d3e",
    },
    "studio-bauhaus": {
        "family": "graphic",
        "accent": "#d62828",
        "accent_soft": "rgba(247,184,1,.16)",
        "surface": "#fffdf7",
        "line": "#1c1c1c",
        "radius": "0px",
        "shadow": "6px 6px 0 #1d4ed8",
        "window_shadow": "8px 8px 0 #1c1c1c",
        "section_bg": "linear-gradient(135deg, #1d4ed8 0 16%, #161616 16% 86%, #d62828 86%)",
        "section_ink": "#faf7ef",
        "section_accent": "#f7b801",
        "chrome_bg": "#f3eedf",
        "display_font": SANS_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "linear-gradient(90deg, #1d4ed8 0 10px, transparent 10px), radial-gradient(circle at 92% 8%, rgba(247,184,1,.22), transparent 32%), #f8f5ec",
    },
    "studio-corporate-clean": {
        "family": "tech-light",
        "accent": "#1d4ed8",
        "accent_soft": "rgba(29,78,216,.08)",
        "surface": "#ffffff",
        "line": "#d7e0ec",
        "radius": "8px",
        "shadow": "0 8px 24px rgba(15,23,42,.06)",
        "window_shadow": "0 18px 40px rgba(15,23,42,.12)",
        "section_bg": "radial-gradient(circle at 85% 20%, rgba(96,165,250,.28), transparent 48%), #0f2752",
        "section_ink": "#f8fafc",
        "section_accent": "#93c5fd",
        "chrome_bg": "#eef3fa",
        "display_font": SANS_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "linear-gradient(90deg, #1d4ed8 0 8px, transparent 8px), radial-gradient(circle at 96% 4%, rgba(29,78,216,.08), transparent 36%), #f8fafd",
    },
    "studio-japanese-minimal": {
        "family": "editorial",
        "accent": "#b83b2a",
        "accent_soft": "rgba(184,59,42,.08)",
        "surface": "#fcfbf7",
        "line": "rgba(38,35,31,.15)",
        "radius": "2px",
        "shadow": "0 8px 24px rgba(38,35,31,.04)",
        "window_shadow": "0 18px 40px rgba(38,35,31,.1)",
        "section_bg": "radial-gradient(circle at 82% 24%, rgba(184,59,42,.26), transparent 46%), #1c1a17",
        "section_ink": "#f7f4ec",
        "section_accent": "#e06d58",
        "chrome_bg": "#f1eee6",
        "display_font": SERIF_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "radial-gradient(ellipse at 88% 12%, rgba(184,59,42,.06), transparent 44%), #f9f7f2",
    },
    "studio-editorial-serif": {
        "family": "editorial",
        "accent": "#2d5a47",
        "accent_soft": "rgba(45,90,71,.09)",
        "surface": "#fffdf8",
        "line": "rgba(36,42,38,.16)",
        "radius": "4px",
        "shadow": "0 10px 26px rgba(30,36,32,.05)",
        "window_shadow": "0 18px 42px rgba(30,36,32,.11)",
        "section_bg": "radial-gradient(circle at 80% 22%, rgba(92,168,136,.24), transparent 48%), #182721",
        "section_ink": "#f5f3ec",
        "section_accent": "#8bd4b5",
        "chrome_bg": "#eeeae0",
        "display_font": SERIF_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "radial-gradient(ellipse at 92% 8%, rgba(45,90,71,.08), transparent 44%), #f5f2e9",
    },
    "studio-academic-paper": {
        "family": "editorial",
        "accent": "#1e3a5f",
        "accent_soft": "rgba(30,58,95,.08)",
        "surface": "#ffffff",
        "line": "rgba(30,58,95,.18)",
        "radius": "3px",
        "shadow": "0 6px 20px rgba(15,23,42,.05)",
        "window_shadow": "0 16px 36px rgba(15,23,42,.1)",
        "section_bg": "radial-gradient(circle at 84% 20%, rgba(147,197,253,.2), transparent 46%), #13253d",
        "section_ink": "#f8fafc",
        "section_accent": "#93c5fd",
        "chrome_bg": "#eef2f7",
        "display_font": SERIF_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "radial-gradient(circle at 95% 5%, rgba(30,58,95,.07), transparent 40%), #fcfbf8",
    },
    "studio-magazine-bold": {
        "family": "graphic",
        "accent": "#e11d48",
        "accent_soft": "rgba(225,29,72,.09)",
        "surface": "#ffffff",
        "line": "#18181b",
        "radius": "0px",
        "shadow": "6px 6px 0 #18181b",
        "window_shadow": "8px 8px 0 rgba(225,29,72,.28)",
        "section_bg": "radial-gradient(circle at 82% 24%, rgba(225,29,72,.35), transparent 46%), #111113",
        "section_ink": "#ffffff",
        "section_accent": "#fb7185",
        "chrome_bg": "#f4f4f5",
        "display_font": SANS_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "linear-gradient(rgba(24,24,27,.04) 1px, transparent 1px) 0 0/36px 36px, #fafafa",
    },
    "studio-midcentury": {
        "family": "warm-soft",
        "accent": "#c85a2b",
        "accent_soft": "rgba(200,90,43,.1)",
        "surface": "#fffaf1",
        "line": "rgba(92,72,48,.22)",
        "radius": "10px",
        "shadow": "0 10px 26px rgba(72,52,30,.07)",
        "window_shadow": "0 18px 40px rgba(72,52,30,.14)",
        "section_bg": "radial-gradient(circle at 82% 22%, rgba(200,90,43,.32), transparent 48%), #263125",
        "section_ink": "#faf3e6",
        "section_accent": "#f2a65a",
        "chrome_bg": "#f2e7d5",
        "display_font": SERIF_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "radial-gradient(ellipse at 92% 8%, rgba(242,166,90,.22), transparent 42%), radial-gradient(ellipse at 6% 94%, rgba(77,107,74,.14), transparent 40%), #f6efe2",
    },
    "studio-news-broadcast": {
        "family": "swiss",
        "accent": "#dc2626",
        "accent_soft": "rgba(220,38,38,.09)",
        "surface": "#ffffff",
        "line": "#cbd5e1",
        "radius": "4px",
        "shadow": "0 10px 24px rgba(15,23,42,.07)",
        "window_shadow": "0 18px 40px rgba(15,23,42,.15)",
        "section_bg": "linear-gradient(90deg, #dc2626 0 14px, transparent 14px), radial-gradient(circle at 85% 22%, rgba(220,38,38,.28), transparent 46%), #0f172a",
        "section_ink": "#f8fafc",
        "section_accent": "#f87171",
        "chrome_bg": "#e2e8f0",
        "display_font": SANS_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "linear-gradient(180deg, #0f172a 0 6px, transparent 6px), #f8fafc",
    },
    "studio-nord": {
        "family": "dark-tech",
        "accent": "#88c0d0",
        "accent_soft": "rgba(136,192,208,.14)",
        "surface": "rgba(59,66,82,.82)",
        "line": "rgba(136,192,208,.26)",
        "radius": "10px",
        "shadow": "0 12px 30px rgba(18,22,30,.32)",
        "window_shadow": "0 20px 44px rgba(18,22,30,.48)",
        "section_bg": "radial-gradient(circle at 82% 24%, rgba(136,192,208,.26), transparent 48%), #242933",
        "section_ink": "#eceff4",
        "section_accent": "#88c0d0",
        "chrome_bg": "#3b4252",
        "display_font": SANS_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "radial-gradient(circle at 90% 10%, rgba(136,192,208,.14), transparent 44%), #2e3440",
    },
    "studio-memphis-pop": {
        "family": "graphic",
        "accent": "#ff4d6d",
        "accent_soft": "rgba(255,77,109,.1)",
        "surface": "#ffffff",
        "line": "#1f2937",
        "radius": "12px",
        "shadow": "6px 6px 0 #38bdf8",
        "window_shadow": "8px 8px 0 #1f2937",
        "section_bg": "radial-gradient(circle at 18% 82%, rgba(255,77,109,.35), transparent 44%), radial-gradient(circle at 84% 20%, rgba(56,189,248,.34), transparent 44%), #1e1b4b",
        "section_ink": "#fffbeb",
        "section_accent": "#fde047",
        "chrome_bg": "#fef3c7",
        "display_font": SANS_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "radial-gradient(rgba(31,41,55,.12) 1.2px, transparent 1.2px) 0 0/24px 24px, radial-gradient(circle at 92% 8%, rgba(253,224,71,.32), transparent 34%), #fffdf5",
    },
    "awesome-paper-notes": {
        "family": "editorial",
        "accent": "#2f6f5e",
        "accent_soft": "rgba(47,111,94,.09)",
        "surface": "#fffef9",
        "line": "rgba(56,64,58,.18)",
        "radius": "4px",
        "shadow": "0 8px 24px rgba(40,46,42,.05)",
        "window_shadow": "0 18px 40px rgba(40,46,42,.11)",
        "section_bg": "radial-gradient(circle at 82% 24%, rgba(74,163,138,.26), transparent 48%), #1a2622",
        "section_ink": "#f5f4ee",
        "section_accent": "#7dd3b8",
        "chrome_bg": "#efede4",
        "display_font": SERIF_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "linear-gradient(rgba(47,111,94,.055) 1px, transparent 1px) 0 0/100% 34px, #f7f5ed",
    },
    "awesome-blue-orange": {
        "family": "warm-soft",
        "accent": "#ea580c",
        "accent_soft": "rgba(234,88,12,.1)",
        "surface": "#ffffff",
        "line": "rgba(30,58,138,.18)",
        "radius": "10px",
        "shadow": "0 10px 26px rgba(30,58,138,.07)",
        "window_shadow": "0 18px 42px rgba(30,58,138,.13)",
        "section_bg": "radial-gradient(circle at 82% 24%, rgba(234,88,12,.36), transparent 46%), #172554",
        "section_ink": "#fff7ed",
        "section_accent": "#fb923c",
        "chrome_bg": "#eff4ff",
        "display_font": SANS_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "radial-gradient(ellipse at 92% 8%, rgba(251,146,60,.18), transparent 42%), radial-gradient(ellipse at 6% 94%, rgba(59,130,246,.12), transparent 42%), #f8fafc",
    },
    "awesome-soft-relief": {
        "family": "warm-soft",
        "accent": "#4f46e5",
        "accent_soft": "rgba(79,70,229,.09)",
        "surface": "#f4f6fb",
        "line": "rgba(255,255,255,.85)",
        "radius": "20px",
        "shadow": "8px 8px 20px rgba(163,177,198,.38), -6px -6px 16px rgba(255,255,255,.85)",
        "window_shadow": "12px 12px 28px rgba(163,177,198,.44), -8px -8px 20px rgba(255,255,255,.9)",
        "section_bg": "radial-gradient(circle at 80% 24%, rgba(129,140,248,.34), transparent 48%), #1e1b4b",
        "section_ink": "#eef2ff",
        "section_accent": "#a5b4fc",
        "chrome_bg": "#e9edf6",
        "display_font": SANS_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "radial-gradient(circle at 90% 10%, rgba(129,140,248,.14), transparent 42%), #edf0f7",
    },
    "awesome-vermilion": {
        "family": "editorial",
        "accent": "#c23a2b",
        "accent_soft": "rgba(194,58,43,.09)",
        "surface": "#fdfbf7",
        "line": "rgba(44,38,34,.15)",
        "radius": "3px",
        "shadow": "0 8px 24px rgba(44,38,34,.05)",
        "window_shadow": "0 18px 40px rgba(44,38,34,.11)",
        "section_bg": "radial-gradient(circle at 82% 24%, rgba(194,58,43,.32), transparent 48%), #1c1716",
        "section_ink": "#faf6f0",
        "section_accent": "#ef6c57",
        "chrome_bg": "#f3ece4",
        "display_font": SERIF_STACK,
        "body_font": SANS_STACK,
        "atmosphere": "linear-gradient(90deg, #c23a2b 0 6px, transparent 6px), radial-gradient(ellipse at 92% 8%, rgba(194,58,43,.08), transparent 40%), #f8f5ef",
    },
}


def craft_css(template):
    t = STYLE_TOKENS[template]
    is_brutal = t["family"] in {"brutal", "graphic"}
    border_width = "2px" if is_brutal else "1px"
    dark_cover = template in {"guizang-magazine", "guizang-swiss", "alizarin", "studio-blueprint", "midnight-blue", "studio-terminal-green", "studio-nord"}
    prefix_bg = "rgba(255,255,255,.16)" if dark_cover else "var(--accent-soft)"
    prefix_ink = "#ffffff" if dark_cover else "var(--accent)"
    h1_extra = (
        "width: fit-content !important; padding: 6px 16px !important; border: 2px solid #111 !important; box-shadow: 4px 4px 0 #111 !important;"
        if template == "studio-neo-brutalism"
        else "width: auto !important; padding: 0 !important; border: 0 !important;"
    )
    return f"""
/* === Studio Craft Layer ({template}) === */
body {{
  --accent: {t['accent']};
  --accent-soft: {t['accent_soft']};
  --surface: {t['surface']};
  --line: {t['line']};
  --radius: {t['radius']};
  --card-shadow: {t['shadow']};
  --window-shadow: {t['window_shadow']};
  --section-bg: {t['section_bg']};
  --section-ink: {t['section_ink']};
  --section-accent: {t['section_accent']};
  --chrome-bg: {t['chrome_bg']};
  --font-display: {t['display_font']};
  --font-body: {t['body_font']};
  --font-mono: {MONO_STACK};
  font-family: var(--font-body);
  -webkit-font-smoothing: antialiased;
}}
.slide {{
  font-family: var(--font-body) !important;
}}
.slide:not(.cover):not(.layout-section) {{
  background: {t['atmosphere']} !important;
}}
.slide .topline {{
  font: 700 13px/1 var(--font-mono) !important;
  letter-spacing: .06em;
  text-transform: uppercase;
  position: relative;
  z-index: 1;
}}
.slide h1, .slide.cover .cover-content h1, .slide.layout-section .section-lead {{
  font-family: var(--font-display) !important;
  letter-spacing: -.025em;
}}
.slide .point, .slide p, .slide li, .slide td, .slide th, .slide figcaption {{
  font-family: var(--font-body) !important;
}}
.slide.cover .course-prefix {{
  display: inline-block;
  font: 700 13px/1 var(--font-mono) !important;
  letter-spacing: .08em;
  text-transform: uppercase;
  padding: 6px 12px;
  border-radius: 999px;
  background: {prefix_bg};
  color: {prefix_ink};
  margin-bottom: 16px;
}}
.slide.cover .cover-evidence .window-frame {{
  height: 100%;
}}
.slide .window-frame {{
  border-width: {border_width};
}}

/* Protect structured & showstopper layouts from narrow-rail or vertical-rail composition overrides */
.slide.active:is(.layout-section,.layout-table,.layout-formula,.layout-metrics,.layout-quote) {{
  display: flex !important;
  flex-direction: column !important;
  padding: 38px 60px 50px !important;
  gap: 0 !important;
}}
.slide.active:is(.layout-section,.layout-table,.layout-formula,.layout-metrics,.layout-quote) .topline {{
  writing-mode: horizontal-tb !important;
  transform: none !important;
  width: 100% !important;
  height: 28px !important;
  display: flex !important;
  flex-direction: row !important;
  align-items: center !important;
  justify-content: space-between !important;
  grid-column: auto !important;
  grid-row: auto !important;
  align-self: stretch !important;
}}
.slide.active:is(.layout-table,.layout-formula,.layout-metrics,.layout-quote) > h1 {{
  grid-column: auto !important;
  grid-row: auto !important;
  max-width: 1080px !important;
  margin: 14px 0 18px !important;
  font-size: 40px !important;
  line-height: 1.22 !important;
  text-align: left !important;
  align-self: flex-start !important;
  {h1_extra}
}}
.slide.active:is(.layout-section,.layout-table,.layout-formula,.layout-metrics,.layout-quote) > .content-layout {{
  grid-column: auto !important;
  grid-row: auto !important;
  flex: 1 !important;
  min-height: 0 !important;
}}
.slide.active:is(.layout-section,.layout-table,.layout-formula,.layout-metrics,.layout-quote) > .reference {{
  grid-column: auto !important;
  grid-row: auto !important;
  margin-top: 12px !important;
}}
.slide.active.layout-section .content-layout {{
  display: flex !important;
  flex-direction: column !important;
  justify-content: center !important;
}}
"""
