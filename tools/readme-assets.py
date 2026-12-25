#!/usr/bin/env python3
"""Draw the README artwork (docs/assets/*.svg) from the shell's own palettes.

    tools/readme-assets.py [output-dir]      (default: docs/assets)

Everything is plain SVG so GitHub renders it inline; colors come from
shell/Commons/Palettes.qml, so the art follows palette changes. Re-run it
after editing the palettes.
"""
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs/assets"
FONT = "'Google Sans Flex', Inter, Roboto, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"


def load_palettes():
    src = (ROOT / "shell/Commons/Palettes.qml").read_text()
    names = re.findall(r'"([a-z0-9]+)"', re.search(r"builtin:\s*\[(.*?)\]", src).group(1))
    labels = dict(re.findall(r'(\w+):\s*"([^"]+)"', re.search(r"builtinLabels:\s*\(\{(.*?)\}\)", src, re.S).group(1)))
    schemes = {}
    for name in names:
        block = src[src.index(f"{name}: {{", src.index("schemes:")):]
        variants = {}
        for mode in ("dark", "light"):
            body = re.search(mode + r":\s*\{(.*?)\}", block, re.S).group(1)
            variants[mode] = dict(re.findall(r'(\w+):\s*"(#[0-9a-fA-F]{6})"', body))
        schemes[name] = variants
    return names, labels, schemes


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(title)}">\n<title>{escape(title)}</title>\n{body}\n</svg>\n')


def banner(p, mode):
    """Illustrate the attached bar and two-column quick settings grid."""
    parts = ['''<defs>
<clipPath id="frame"><rect width="1200" height="400" rx="28"/></clipPath>
<linearGradient id="silk" x2="100%" y2="40%">
  <stop stop-color="{bg}"/><stop offset=".56" stop-color="{surfaceHighest}"/>
  <stop offset="1" stop-color="{accent}"/>
</linearGradient>
</defs>
<g clip-path="url(#frame)" font-family="''' + FONT + '''" fill="{text}">
<rect width="1200" height="400" fill="{bg}"/>
<path fill="url(#silk)" d="M230 400C780 385 610 30 1200 0V400Z"/>
<path fill="{accent3}" opacity=".55" d="M380 400C890 360 603 76 1200 100V400Z"/>
<path fill="url(#silk)" d="M390 400C950 350 590 100 1200 124V400Z"/>
<path fill="{accent2}" d="M540 400C872 375 798 155 1200 227V400Z"/>
<path fill="url(#silk)" d="M535 400C930 378 803 170 1200 244V400Z"/>
<rect width="1200" height="54" fill="{surface}"/>
<path transform="translate(14 5) scale(.34)" fill="{accent}" d="M64 20c6 18 26 30 26 56 0 19-12 32-26 32S38 95 38 77c0-13 7-22 13-28 0 11 4 18 11 20-5-15-3-33 2-49z"/>
<rect x="72" y="20" width="38" height="14" rx="7" fill="{accent}"/>
<g fill="{textDim}"><circle cx="127" cy="27" r="6"/><circle cx="149" cy="27" r="6"/><circle cx="171" cy="27" r="6"/></g>
<g fill="none" stroke="{accent}" stroke-width="5" stroke-linecap="round">
<path d="M564 25v4m10-10v16m10-22v28m10-20v12m10-16v20m10-24v28m10-20v12m10-9v6"/></g>
<rect x="1002" y="12" width="76" height="30" rx="15" fill="{surfaceHighest}"/>
<rect x="1014" y="21" width="18" height="12" rx="3" fill="{accent}"/>
<text x="1039" y="33" font-size="16">86%</text>
<text x="1100" y="34" font-size="20" font-weight="600">10:24</text>
<text x="63" y="224" font-size="100" letter-spacing="-5" font-weight="700">Flamenco<tspan fill="{accent}">.</tspan></text>
<text x="70" y="278" font-size="28" fill="{textDim}">Desktop shell for Umbriel, niri and Hyprland</text>
<rect x="762" y="78" width="404" height="292" rx="32" fill="{surface}" stroke="{border}"/>
<text x="790" y="124" font-size="23" font-weight="600">Control Center</text>
<g fill="none" stroke="{text}" stroke-width="2.5" stroke-linecap="round">
<path d="M1126 101v10m-6-6a10 10 0 1 0 12 0"/></g>''']
    tiles = [
        ("Wi-Fi", "M0 8Q12 -2 24 8M5 13Q12 7 19 13M10 18Q12 16 14 18"),
        ("Bluetooth", "M5 5L18 17 11 23V1L18 7 5 19"),
        ("Night light", "M20 16A10 10 0 0 1 8 3 10 10 0 1 0 20 16Z"),
        ("Dark mode", "M12 2a10 10 0 1 0 0 20a10 10 0 1 0 0-20M12 2V22"),
    ]
    for i, (label, icon) in enumerate(tiles):
        active = i < 2 or (i == 3 and mode == "dark")
        bg, fg = ("accent", "onAccent") if active else ("surfaceHighest", "text")
        parts.append(f'''<g transform="translate({782 + 188*(i%2)} {146 + 72*(i//2)})" fill="{p[fg]}">
<rect width="176" height="62" rx="20" fill="{p[bg]}"/>
<path transform="translate(17 19)" d="{icon}" fill="none" stroke="{p[fg]}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
<text x="51" y="37" font-size="18" font-weight="600">{label}</text></g>''')
    parts.append('''<rect x="782" y="302" width="364" height="46" rx="23" fill="{surfaceHighest}"/>
<rect x="782" y="302" width="236" height="46" rx="23" fill="{accent}"/>
<path fill="{onAccent}" d="M802 320h6l8-6v22l-8-6h-6Z"/>
<path stroke="{onAccent}" stroke-width="2.5" fill="none" d="M820 320q5 5 0 10m4-14q9 9 0 18"/>
</g>''')
    return svg(1200, 400, "\n".join(parts).format(**p), "Flamenco Shell for Umbriel, niri and Hyprland")


def palettes(names, labels, schemes, mode):
    cols = 4
    rows = (len(names) + cols - 1) // cols
    parts = []
    for i, name in enumerate(names):
        p = schemes[name][mode]
        # Center a partial final row.
        count = min(cols, len(names) - i // cols * cols)
        x = 300 * (i % cols) + 150 * (cols - count)
        parts.append(f'''<g transform="translate({x} {124*(i//cols)})">
<rect x="1" y="1" width="286" height="110" rx="24" fill="{p['bg']}" stroke="{p['border']}" stroke-width="2"/>
<text x="22" y="42" font-family="{FONT}" font-size="22" font-weight="600" fill="{p['text']}">{escape(labels[name])}</text>
<rect x="20" y="60" width="248" height="32" rx="16" fill="{p['surfaceHighest']}"/>
<rect x="20" y="60" width="116" height="32" rx="16" fill="{p['accent']}"/>
<circle cx="119" cy="76" r="7" fill="{p['onAccent']}"/>
<circle cx="203" cy="76" r="12" fill="{p['accent2']}"/>
<circle cx="249" cy="76" r="12" fill="{p['accent3']}"/>
</g>''')
    return svg(1188, rows*124 - 12, "\n".join(parts), f"Flamenco palettes ({mode})")


def main():
    names, labels, schemes = load_palettes()
    OUT.mkdir(parents=True, exist_ok=True)
    files = {}
    for mode in ("dark", "light"):
        p = schemes["noir"][mode]
        files[f"banner-{mode}.svg"] = banner(p, mode)
        files[f"palettes-{mode}.svg"] = palettes(names, labels, schemes, mode)
    for name, text in files.items():
        (OUT / name).write_text(text)
    print(f"wrote {len(files)} files to {OUT}")


if __name__ == "__main__":
    main()
