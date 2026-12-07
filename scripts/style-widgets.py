"""Restyle generated widget art to Obsidian Neural palette without altering data."""
from __future__ import annotations
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
WIDGETS = ROOT / 'assets/widgets'
REDUCED = '<style>@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>'
LANGS = ['#a78bfa', '#38bdf8', '#818cf8', '#34d399', '#c4b5fd', '#e879f9']


def galaga(svg: str) -> str:
    palette = {
        # Default GitHub dark / light greens
        '#0d1117': '#0e1017',
        '#161b22': '#151824',
        '#010409': '#09090b',
        '#0e4429': '#2c2357',
        '#006d32': '#513da8',
        '#26a641': '#8b6cf6',
        '#39d353': '#38bdf8',
        '#9be9a8': '#2c2357',
        '#40c463': '#513da8',
        '#30a14e': '#8b6cf6',
        '#216e39': '#38bdf8',
        # Legacy lavender tokens (for idempotent local restyling)
        '#171122': '#0e1017',
        '#110e1b': '#09090b',
        '#271d39': '#151824',
        '#513a75': '#2c2357',
        '#815bb3': '#513da8',
        '#ac87df': '#8b6cf6',
        '#d8b4fe': '#38bdf8',
    }
    svg = re.sub(r'#[0-9a-fA-F]{6}', lambda m: palette.get(m[0].lower(), m[0]), svg)
    return svg if REDUCED in svg else svg.replace('</svg>', REDUCED + '</svg>')


def city(svg: str) -> str:
    # Normalize background, text, strong/weak, radar & isometric cube ramps
    replacements = {
        '#171122': '#0e1017',
        '#f5f0ff': '#f4f4f6',
        '#c4b5fd': '#a78bfa',
        '#a99bbf': '#727992',
        '#f0abfc': '#38bdf8',
        '#89ddff': '#34d399',
        # Legacy lavender isometric cube shades -> Obsidian Violet/Cyan ramp
        'rgb(39, 29, 57)': 'rgb(21, 24, 36)',
        'rgb(33, 24, 48)': 'rgb(17, 20, 30)',
        'rgb(27, 20, 40)': 'rgb(14, 16, 25)',
        'rgb(81, 58, 117)': 'rgb(44, 35, 87)',
        'rgb(68, 49, 98)': 'rgb(37, 29, 73)',
        'rgb(57, 41, 82)': 'rgb(30, 24, 61)',
        'rgb(129, 91, 179)': 'rgb(81, 61, 168)',
        'rgb(108, 76, 150)': 'rgb(68, 51, 141)',
        'rgb(90, 64, 125)': 'rgb(56, 42, 118)',
        'rgb(172, 135, 223)': 'rgb(139, 108, 246)',
        'rgb(144, 113, 187)': 'rgb(116, 90, 206)',
        'rgb(120, 95, 156)': 'rgb(96, 75, 172)',
        'rgb(216, 180, 254)': 'rgb(56, 189, 248)',
        'rgb(181, 151, 213)': 'rgb(45, 158, 210)',
        'rgb(151, 126, 178)': 'rgb(35, 130, 174)',
    }
    for old, new in replacements.items():
        svg = svg.replace(old, new)

    legend = re.findall(r'<rect [^>]*fill="(#[0-9a-fA-F]{6})" class="stroke-bg"', svg)
    palette = {}
    for color in legend:
        palette.setdefault(color.lower(), LANGS[len(palette) % len(LANGS)])

    def recolor(m: re.Match[str]) -> str:
        return m[1] + palette.get(m[2].lower(), m[2])

    svg = re.sub(r'(fill="|fill: )(#[0-9a-fA-F]{6})', recolor, svg)

    # Hide zero stars and forks
    empty = r'<g transform="translate\(\d+, 802\), scale\(2\)"><path [^>]*></path></g><text [^>]*>0<title>0</title></text>'
    if len(re.findall(empty, svg)) == 2:
        svg = re.sub(empty, '', svg)
        svg = svg.replace('x="384" y="830" text-anchor="end"', 'x="630" y="830" text-anchor="end"')
        svg = svg.replace('x="394" y="830" text-anchor="start"', 'x="640" y="830" text-anchor="start"')

    # Add subtle rounded hairline border frame once
    border_tag = '<rect x="1" y="1" width="1278" height="848" rx="18" fill="none" stroke="#232736" stroke-width="2"/>'
    if 'stroke="#232736"' not in svg:
        svg = svg.replace(
            '<rect x="0" y="0" width="1280" height="850" class="fill-bg"></rect>',
            '<rect x="0" y="0" width="1280" height="850" rx="18" class="fill-bg"></rect>',
            1,
        )
        svg = svg.replace('</svg>', border_tag + '</svg>')
    return svg


def snake(path: Path) -> None:
    if not path.is_file():
        return
    s = path.read_text()
    old_new = {
        '--cs:#f0abfc': '--cs:#38bdf8',
        '--ce:#271d39': '--ce:#151824',
        '--c0:#271d39': '--c0:#151824',
        '--c1:#513a75': '--c1:#2c2357',
        '--c2:#815bb3': '--c2:#513da8',
        '--c3:#ac87df': '--c3:#8b6cf6',
        '--c4:#d8b4fe': '--c4:#c4b5fd',
    }
    for old, new in old_new.items():
        s = s.replace(old, new)
    ET.fromstring(s)
    path.write_text(s)


if __name__ == '__main__':
    for name, restyle in [
        ('galaga.svg', galaga),
        ('lavender-city.svg', city),
        ('lavender-city-static.svg', city),
    ]:
        p = WIDGETS / name
        if p.exists():
            svg = restyle(p.read_text())
            ET.fromstring(svg)
            p.write_text(svg)
    snake(ROOT / 'assets/github/snake.svg')
    print('Restyled widgets & snake to Obsidian Neural palette.')
