#!/usr/bin/env python3
"""Render Selected work & featured AI cards (desktop, mobile, and static variants)."""
from __future__ import annotations
import base64
import json
import random
import textwrap
from html import escape
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
THEME = json.loads((ROOT / 'assets/theme.json').read_text())

CANVAS = THEME['canvas']
BG = THEME['background']
SURFACE = THEME['surface']
BORDER = THEME['border']
BORDER_HI = THEME['borderHighlight']
GRID = THEME['grid']
VIOLET = THEME['violet']
VIOLET_SOFT = THEME['violetSoft']
INDIGO = THEME['indigo']
CYAN = THEME['cyan']
CYAN_SOFT = THEME['cyanSoft']
EMERALD = THEME['emerald']
ROSE = THEME['rose']
TEXT = THEME['text']
SECONDARY = THEME['secondary']
MUTED = THEME['muted']

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"

PROJECTS = [
    dict(
        slug='hd-invest',
        title='HD Invest',
        accent=CYAN,
        visual='chart',
        kicker='FINTECH · HD SECURITIES',
        badge='NOW BUILDING',
        text='Trading workflows connecting identity, market data, and execution — from NFC-based eKYC onboarding to orders, portfolio NAV, and investment research.',
        chips=['NFC eKYC', 'Live markets', 'Orders', 'Portfolio NAV', 'Research'],
        stack='Flutter · Dart',
        platforms='iOS · Android',
    ),
    dict(
        slug='private-nest',
        title='Private Nest',
        accent=VIOLET,
        visual='orbit',
        kicker='INDIE PRODUCT · CREATOR & OWNER',
        badge='INDIE · LIVE',
        text='Private couple & home space for shared memories, funds, mood, and trips — with Live Activity, a web companion, and opt-in Gemini AI.',
        chips=['Shared memories', 'Live Activity', 'Couple & home', 'Gemini AI'],
        stack='Expo 58 · RN 0.88 · Next.js 16 · Supabase · Gemini',
        platforms='iOS · Android · Web',
    ),
    dict(
        slug='sanxinha',
        title='SanXinHa',
        accent=INDIGO,
        visual='ticker',
        kicker='FINTECH · SHINHAN SECURITIES VIETNAM',
        badge='SHIPPED · AI',
        text='Securities app featuring realtime KRX market feeds, OCR, NFC, and FaceID identity verification, an in-app AI chatbot, and FireAnt news.',
        chips=['Realtime KRX', 'OCR · NFC · FaceID', 'AI chatbot', 'FireAnt news'],
        stack='React Native · Zustand · TanStack Query · Socket.io',
        platforms='iOS · Android',
    ),
    dict(
        slug='vinmec',
        title='Vinmec EMR',
        accent=EMERALD,
        visual='pulse',
        kicker='HEALTHCARE · VINSMART FUTURE / VINGROUP',
        badge='CLINICAL',
        text='Electronic medical records for doctors and clinical staff: detailed interfaces keeping every step of a patient visit connected, from exam to treatment.',
        chips=['Examination', 'Diagnosis', 'Prescriptions', 'Lab & imaging'],
        stack='Connected clinical workflows',
        platforms='Doctors · Clinical staff',
    ),
    dict(
        slug='biedu',
        icon2='bikids',
        title='BiEdu & Bikids',
        accent=CYAN_SOFT,
        visual='rings',
        kicker='EDTECH · BITECH',
        badge='WEB + MOBILE',
        text='Learning products for students and kids across web and mobile, kept fast and maintainable with lazy loading, code splitting, caching, and reusable UI.',
        chips=['Lazy loading', 'Code splitting', 'Caching', 'Reusable UI'],
        stack='Education platforms · web & mobile',
        platforms='iOS · Web',
    ),
    dict(
        slug='nami',
        title='Nami Exchange',
        accent=VIOLET_SOFT,
        visual='depth',
        kicker='CRYPTO · NAMI EXCHANGE',
        badge='SHIPPED',
        text='Crypto trading interfaces for a multiplatform exchange: rebuilding UI, tuning performance, and fixing defects across active trading screens.',
        chips=['UI rebuild', 'Performance', 'Defect fixes', 'Multiplatform'],
        stack='Multiplatform crypto trading UI',
        platforms='iOS · Android',
    ),
]

AI_BUILDS = [
    dict(
        slug='nodebase',
        title='nodebase',
        vector_icon='nodebase',
        accent=CYAN,
        visual='dag',
        kicker='OPEN SOURCE · AI WORKFLOW ENGINE',
        badge='AI SDK v5',
        index='AI',
        total='LAB',
        text='Visual node-based AI workflow builder connecting Anthropic, OpenAI, and Google Gemini pipelines with durable background jobs and typed APIs.',
        chips=['React Flow', 'Multi-model AI', 'Inngest jobs', 'tRPC · Prisma'],
        stack='Next.js 16 · Vercel AI SDK v5 · Better Auth · Tailwind v4',
        platforms='Open Source · Web',
    ),
]

CSS = (
    f'text{{font-family:{SANS}}}.mono{{font-family:{MONO}}}'
    '.trace{stroke-dasharray:900;stroke-dashoffset:900;animation:draw 6s ease-in-out infinite}'
    '.bar{transform-box:fill-box;transform-origin:50% 100%;animation:bar 1.8s ease-in-out infinite alternate}'
    '.blink{animation:blink 1.6s ease-in-out infinite}'
    '.beat{stroke-dasharray:120 640;animation:beat 3.2s linear infinite}'
    '.spin{transform-box:view-box;animation:spin 16s linear infinite}'
    '.core{transform-box:fill-box;transform-origin:center;animation:core 2.2s ease-in-out infinite}'
    '.twinkle{animation:blink 3.2s ease-in-out infinite}'
    '.halo{animation:halo 4.4s ease-in-out infinite}'
    '.sway{transform-box:fill-box;transform-origin:50% 100%;animation:sway 2.8s ease-in-out infinite alternate}'
    '.fill{animation:fill 5s ease-in-out infinite}'
    '.packet{stroke-dasharray:18 140;stroke-dashoffset:158;animation:packet 3.2s linear infinite}'
    '@keyframes sway{from{transform:scaleY(.84)}to{transform:scaleY(1)}}'
    '@keyframes fill{0%{stroke-dashoffset:var(--circ,400)}45%,100%{stroke-dashoffset:var(--done)}}'
    '@keyframes draw{0%{stroke-dashoffset:900}55%,100%{stroke-dashoffset:0}}'
    '@keyframes bar{from{transform:scaleY(.35)}to{transform:scaleY(1)}}'
    '@keyframes blink{50%{opacity:.22}}'
    '@keyframes beat{from{stroke-dashoffset:760}to{stroke-dashoffset:0}}'
    '@keyframes spin{to{transform:rotate(360deg)}}'
    '@keyframes core{50%{transform:scale(1.12)}}'
    '@keyframes halo{50%{opacity:.32}}'
    '@keyframes packet{to{stroke-dashoffset:0}}'
    '@media(prefers-reduced-motion:reduce){*{animation:none!important}.trace,.beat{stroke-dasharray:none;stroke-dashoffset:0}}'
)
STATIC_CSS = (
    f'text{{font-family:{SANS}}}.mono{{font-family:{MONO}}}'
    '.packet{stroke-dasharray:12 140;stroke-opacity:.45}'
)


def width(text: str, size: float, bold: bool = False, mono: bool = False, spacing: float = 0.0) -> float:
    factor = 0.60 if mono else (0.58 if bold else 0.52)
    return len(text) * size * factor + max(0, len(text) - 1) * spacing


def wrap(text: str, chars: int, limit: int) -> list[str]:
    lines = textwrap.wrap(text, chars)
    if len(lines) > limit:
        raise ValueError(f'Shorten copy to {limit} lines ({len(lines)} got): {text}')
    return lines


for number, project in enumerate(PROJECTS, 1):
    project['index'] = f'{number:02d}'
    project['total'] = f'{len(PROJECTS):02d}'


def icon_data(slug: str) -> str:
    data = base64.b64encode((ROOT / 'assets/work/icons' / f'{slug}.jpg').read_bytes()).decode()
    return f'data:image/jpeg;base64,{data}'


def chips(items: list[str], x: float, y: float, maxw: float, accent: str, size: float = 11.0) -> tuple[str, float]:
    out = []
    cx, cy = x, y
    for item in items:
        w = len(item) * size * 0.625 + 29
        if cx + w > x + maxw and cx > x:
            cx = x
            cy += 34
        out.append(
            f'<rect x="{cx:.0f}" y="{cy}" width="{w:.0f}" height="26" rx="8" fill="{SURFACE}" stroke="{BORDER_HI}"/>'
            f'<circle cx="{cx+10.5:.1f}" cy="{cy+13}" r="2.2" fill="{accent}"/>'
            f'<text x="{cx+18.5:.1f}" y="{cy+16.8}" class="mono" font-size="{size}" fill="#dce0ee">{escape(item)}</text>'
        )
        cx += w + 7
    return ''.join(out), cy + 26


def panel_box(x: float, y: float, w: float, h: float, tag: str, accent: str) -> str:
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{CANVAS}" stroke="{BORDER}"/>'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="url(#pdots)"/>'
        f'<circle class="blink" cx="{x+14}" cy="{y+16}" r="2.8" fill="{accent}"/>'
        f'<text class="mono" x="{x+w-12}" y="{y+19.5}" font-size="9.5" fill="{MUTED}" text-anchor="end" letter-spacing="0.8">{escape(tag)}</text>'
        f'<line x1="{x+10}" y1="{y+28}" x2="{x+w-10}" y2="{y+28}" stroke="{GRID}"/>'
    )


def chart(x: float, y: float, w: float, h: float, accent: str) -> str:
    box = panel_box(x, y, w, h, 'NAV ▲ LIVE', accent)
    ix, iy, iw, ih = x + 14, y + 38, w - 28, h - 50
    rnd = random.Random(7)
    price = 0.0
    pts, candles, raw = [], [], []
    for _ in range(14):
        o = price
        price += rnd.uniform(-0.8, 1.15)
        c = price
        raw.append((o, c, max(o, c) + rnd.uniform(0.15, 0.45), min(o, c) - rnd.uniform(0.15, 0.45)))
    low = min(r[3] for r in raw)
    high = max(r[2] for r in raw)
    Y = lambda v: iy + ih - (v - low) / (high - low) * ih
    for i, (o, c, hi, lo) in enumerate(raw):
        cx = ix + 8 + i * (iw - 16) / 13
        color = accent if c >= o else VIOLET
        candles.append(
            f'<line x1="{cx:.1f}" y1="{Y(hi):.1f}" x2="{cx:.1f}" y2="{Y(lo):.1f}" stroke="{color}" stroke-opacity=".55"/>'
            f'<rect x="{cx-3.5:.1f}" y="{Y(max(o,c)):.1f}" width="7" height="{max(2,abs(Y(o)-Y(c))):.1f}" rx="1.5" fill="{color}" fill-opacity=".8"/>'
        )
        pts.append((cx, Y(c)))
    grid = ''.join(f'<line x1="{ix}" y1="{iy+i*ih/3:.0f}" x2="{ix+iw}" y2="{iy+i*ih/3:.0f}" stroke="{GRID}" stroke-dasharray="2 5"/>' for i in range(4))
    line = ' '.join(f'{a:.1f},{b:.1f}' for a, b in pts)
    ex, ey = pts[-1]
    return (
        box + grid + ''.join(candles)
        + f'<polyline class="trace" points="{line}" fill="none" stroke="url(#sweep)" stroke-width="2.2" stroke-linejoin="round"/>'
        + f'<circle class="blink" cx="{ex:.1f}" cy="{ey:.1f}" r="4" fill="{accent}"/>'
    )


def ticker(x: float, y: float, w: float, h: float, accent: str) -> str:
    box = panel_box(x, y, w, h, 'KRX · LIVE FEED', accent)
    ix, iy, iw, ih = x + 14, y + 40, w - 28, h - 52
    rnd = random.Random(3)
    n = 18
    bw = (iw - (n - 1) * 4.5) / n
    out = []
    for i in range(n):
        bh = ih * rnd.uniform(0.32, 1.0)
        color = CYAN if i % 4 == 0 else (VIOLET if i % 3 == 0 else accent)
        out.append(
            f'<rect class="bar" style="animation-delay:-{rnd.uniform(0,1.8):.2f}s" x="{ix+i*(bw+4.5):.1f}" y="{iy+ih-bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="2.5" fill="{color}" fill-opacity=".82"/>'
        )
    return box + ''.join(out) + f'<line x1="{ix}" y1="{iy+ih+1}" x2="{ix+iw}" y2="{iy+ih+1}" stroke="{BORDER}"/>'


def pulse(x: float, y: float, w: float, h: float, accent: str) -> str:
    box = panel_box(x, y, w, h, 'EMR · 72 BPM', accent)
    ix, iy, iw, ih = x + 12, y + 38, w - 24, h - 48
    mid = iy + ih * 0.58
    seg = iw / 3
    d = f'M{ix},{mid}'
    for k in range(3):
        b = ix + k * seg
        d += (
            f' L{b+seg*.34:.1f},{mid} L{b+seg*.41:.1f},{mid-ih*.18:.1f} L{b+seg*.48:.1f},{mid+ih*.12:.1f}'
            f' L{b+seg*.55:.1f},{iy+ih*.06:.1f} L{b+seg*.62:.1f},{iy+ih*.94:.1f} L{b+seg*.69:.1f},{mid} L{b+seg:.1f},{mid}'
        )
    return (
        box
        + f'<line x1="{ix}" y1="{mid:.1f}" x2="{ix+iw}" y2="{mid:.1f}" stroke="{GRID}" stroke-dasharray="2 5"/>'
        + f'<path d="{d}" fill="none" stroke="{accent}" stroke-opacity=".22" stroke-width="1.8"/>'
        + f'<path class="beat" d="{d}" fill="none" stroke="url(#sweep)" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/>'
    )


def orbit(x: float, y: float, w: float, h: float, accent: str) -> str:
    box = panel_box(x, y, w, h, 'SYNC · GEMINI AI', accent)
    cx, cy = x + w / 2, y + 28 + (h - 28) / 2
    r = min(w * 0.34, (h - 36) / 2)
    rnd = random.Random(11)
    stars = ''.join(
        f'<circle class="twinkle" style="animation-delay:-{rnd.uniform(0,3):.1f}s" cx="{x+16+rnd.uniform(0,w-32):.0f}" cy="{y+34+rnd.uniform(0,h-44):.0f}" r="{rnd.choice([1,1.3,1.6])}" fill="{TEXT}" fill-opacity=".45"/>'
        for _ in range(10)
    )
    diamond = f'M{cx},{cy-11} L{cx+11},{cy} L{cx},{cy+11} L{cx-11},{cy} Z'
    return (
        box + stars
        + f'<ellipse cx="{cx}" cy="{cy}" rx="{r*1.85:.0f}" ry="{r*.58:.0f}" fill="none" stroke="{BORDER_HI}"/>'
        + f'<ellipse cx="{cx}" cy="{cy}" rx="{r*1.15:.0f}" ry="{r*.92:.0f}" fill="none" stroke="{BORDER}" stroke-dasharray="2 5"/>'
        + f'<g class="spin" style="transform-origin:{cx}px {cy}px">'
        + f'<circle cx="{cx+r*1.15:.0f}" cy="{cy}" r="5" fill="{CYAN}"/>'
        + f'<circle cx="{cx-r*1.15:.0f}" cy="{cy}" r="4.5" fill="{ROSE}"/>'
        + '</g>'
        + f'<circle cx="{cx}" cy="{cy}" r="18" fill="{accent}" fill-opacity=".14" stroke="{accent}" stroke-opacity=".45"/>'
        + f'<path class="core" d="{diamond}" fill="url(#sweep)"/>'
    )


def depth(x: float, y: float, w: float, h: float, accent: str) -> str:
    box = panel_box(x, y, w, h, 'BTC/USDT · DEPTH', accent)
    ix, iy, iw, ih = x + 12, y + 42, w - 24, h - 54
    rnd = random.Random(5)
    mid = ix + iw / 2
    steps = 10
    sw = (iw / 2 - 6) / steps
    bid = [f'M{mid-5:.1f},{iy+ih}']
    ask = [f'M{mid+5:.1f},{iy+ih}']
    level = 0.0
    for i in range(steps):
        level += rnd.uniform(0.06, 0.11)
        top = iy + ih - min(level, 1) * ih
        bid.append(f'V{top:.1f} H{mid-5-(i+1)*sw:.1f}')
    bid.append(f'V{iy+ih} Z')
    level = 0.0
    for i in range(steps):
        level += rnd.uniform(0.06, 0.11)
        top = iy + ih - min(level, 1) * ih
        ask.append(f'V{top:.1f} H{mid+5+(i+1)*sw:.1f}')
    ask.append(f'V{iy+ih} Z')
    return (
        box
        + f'<g class="sway"><path d="{" ".join(bid)}" fill="{CYAN}" fill-opacity=".16" stroke="{CYAN}" stroke-width="1.8"/></g>'
        + f'<g class="sway" style="animation-delay:-1.2s"><path d="{" ".join(ask)}" fill="{VIOLET}" fill-opacity=".16" stroke="{VIOLET}" stroke-width="1.8"/></g>'
        + f'<line class="blink" x1="{mid}" y1="{iy-4}" x2="{mid}" y2="{iy+ih}" stroke="{BORDER_HI}" stroke-dasharray="3 4"/>'
        + f'<line x1="{ix}" y1="{iy+ih+1}" x2="{ix+iw}" y2="{iy+ih+1}" stroke="{BORDER}"/>'
        + f'<text class="mono" x="{ix+2}" y="{iy+8}" font-size="8.5" fill="{CYAN}">BID</text>'
        + f'<text class="mono" x="{ix+iw-2}" y="{iy+8}" font-size="8.5" fill="{VIOLET_SOFT}" text-anchor="end">ASK</text>'
    )


def rings(x: float, y: float, w: float, h: float, accent: str) -> str:
    box = panel_box(x, y, w, h, 'MODULES · PERF', accent)
    iy, ih = y + 32, h - 38
    out = [box]
    r = min(ih / 2 - 8, w / 9.2)
    circ = 2 * 3.14159 * r
    for i, (label, done, color) in enumerate([('LEARN', 0.84, accent), ('QUIZ', 0.68, VIOLET), ('CACHE', 0.92, EMERALD)]):
        cx = x + w * (i * 2 + 1) / 6
        cy = iy + ih / 2
        out.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="{BORDER}" stroke-width="5.5"/>'
            f'<circle class="fill" style="--circ:{circ:.1f};--done:{circ*(1-done):.1f};animation-delay:-{i*.6:.1f}s" cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="{color}" stroke-width="5.5" stroke-linecap="round"'
            f' stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ*(1-done):.1f}" transform="rotate(-90 {cx:.1f} {cy:.1f})"/>'
            f'<text class="mono" x="{cx:.1f}" y="{cy+3.5:.1f}" font-size="8.5" font-weight="bold" fill="{TEXT}" text-anchor="middle">{label}</text>'
        )
    return ''.join(out)


def dag(x: float, y: float, w: float, h: float, accent: str) -> str:
    """Multi-model AI workflow DAG visual for nodebase."""
    box = panel_box(x, y, w, h, 'WORKFLOW · 3 MODELS', accent)
    cy = y + 28 + (h - 28) / 2
    x1 = x + 36
    x2 = x + w * 0.42
    x3 = x + w - 42
    y_top, y_mid, y_bot = cy - 26, cy, cy + 26
    paths = [
        (f'M{x1+20},{cy} C{x1+44},{cy} {x2-38},{y_top} {x2-18},{y_top}', VIOLET, '0s'),
        (f'M{x1+20},{cy} L{x2-18},{y_mid}', CYAN, '-0.6s'),
        (f'M{x1+20},{cy} C{x1+44},{cy} {x2-38},{y_bot} {x2-18},{y_bot}', EMERALD, '-1.2s'),
        (f'M{x2+28},{y_top} C{x2+52},{y_top} {x3-44},{cy} {x3-24},{cy}', VIOLET, '-1.5s'),
        (f'M{x2+28},{y_mid} L{x3-24},{cy}', CYAN, '-2.1s'),
        (f'M{x2+28},{y_bot} C{x2+52},{y_bot} {x3-44},{cy} {x3-24},{cy}', EMERALD, '-2.7s'),
    ]
    wires = []
    for d, col, delay in paths:
        wires.append(f'<path d="{d}" fill="none" stroke="{BORDER_HI}" stroke-width="1.25"/>')
        wires.append(f'<path class="packet" style="animation-delay:{delay}" d="{d}" fill="none" stroke="{col}" stroke-width="2" stroke-linecap="round"/>')

    def node(nx: float, ny: float, nw: float, nh: float, label: str, col: str) -> str:
        return (
            f'<rect x="{nx-nw/2:.1f}" y="{ny-nh/2:.1f}" width="{nw}" height="{nh}" rx="6" fill="{SURFACE}" stroke="{col}" stroke-opacity=".65"/>'
            f'<text class="mono" x="{nx:.1f}" y="{ny+3:.1f}" font-size="7.5" font-weight="bold" fill="{TEXT}" text-anchor="middle">{label}</text>'
        )

    nodes = (
        node(x1, cy, 42, 24, 'TRIG', TEXT)
        + node(x2 + 5, y_top, 48, 19, 'CLAUDE', VIOLET)
        + node(x2 + 5, y_mid, 48, 19, 'GEMINI', CYAN)
        + node(x2 + 5, y_bot, 48, 19, 'OPENAI', EMERALD)
        + node(x3, cy, 48, 24, 'RUN', accent)
    )
    return box + ''.join(wires) + nodes


VISUALS = dict(chart=chart, ticker=ticker, pulse=pulse, orbit=orbit, depth=depth, rings=rings, dag=dag)


def frame(w: int, h: int, p: dict, animated: bool, body: str) -> str:
    a = p['accent']
    defs = (
        '<defs>'
        f'<linearGradient id="sweep" x1="0" x2="1"><stop stop-color="{VIOLET}"/><stop offset=".55" stop-color="{a}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>'
        f'<radialGradient id="glow"><stop stop-color="{a}" stop-opacity=".16"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>'
        '<pattern id="pdots" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="8" cy="8" r=".8" fill="#4e5676" fill-opacity=".3"/></pattern>'
        f'<clipPath id="card"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18"/></clipPath>'
        '</defs>'
    )
    title = f'{p["title"]}: {p["kicker"].title()}. {p["text"]}'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title">'
        f'<title id="title">{escape(title)}</title><style>{CSS if animated else STATIC_CSS}</style>{defs}'
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="{BG}" stroke="{BORDER}"/>'
        f'<g clip-path="url(#card)">{body}</g>'
        f'<line x1="60" y1="1.5" x2="{w-60}" y2="1.5" stroke="{a}" stroke-opacity=".42"/>'
        '</svg>\n'
    )


def vector_icon_nodebase(x: float, y: float, s: float, accent: str) -> str:
    r = s * 0.22
    sc = s / 92.0
    return (
        f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{r:.0f}" fill="{CANVAS}" stroke="{accent}" stroke-opacity=".55"/>'
        f'<g transform="translate({x},{y}) scale({sc:.3f})">'
        f'<path d="M26 46 C38 46, 40 28, 52 28 M26 46 C38 46, 40 64, 52 64 M52 28 L66 46 L52 64" fill="none" stroke="url(#sweep)" stroke-width="3" stroke-linecap="round"/>'
        f'<rect x="16" y="38" width="16" height="16" rx="5" fill="{SURFACE}" stroke="{TEXT}" stroke-width="2"/>'
        f'<rect x="44" y="20" width="16" height="16" rx="5" fill="{SURFACE}" stroke="{VIOLET}" stroke-width="2"/>'
        f'<rect x="44" y="56" width="16" height="16" rx="5" fill="{SURFACE}" stroke="{EMERALD}" stroke-width="2"/>'
        f'<circle cx="68" cy="46" r="8" fill="{CYAN}"/>'
        '</g>'
    )


def companion(p: dict, x: float, y: float, s: float) -> str:
    r = s * 0.24
    slug = p['icon2']
    return (
        f'<rect x="{x-3:.1f}" y="{y-3:.1f}" width="{s+6:.1f}" height="{s+6:.1f}" rx="{r+3:.0f}" fill="{BG}"/>'
        f'<clipPath id="i-{slug}"><rect x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}" rx="{r:.0f}"/></clipPath>'
        f'<image xlink:href="{icon_data(slug)}" x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}" clip-path="url(#i-{slug})" preserveAspectRatio="xMidYMid slice"/>'
        f'<rect x="{x-.5:.1f}" y="{y-.5:.1f}" width="{s+1:.1f}" height="{s+1:.1f}" rx="{r:.0f}" fill="none" stroke="{BORDER_HI}"/>'
    )


def icon_block(p: dict, x: float, y: float, s: float, animated: bool) -> str:
    a = p['accent']
    if p.get('vector_icon') == 'nodebase':
        return (
            f'<circle class="{"halo" if animated else ""}" cx="{x+s/2}" cy="{y+s/2}" r="{s*.78:.0f}" fill="url(#glow)"/>'
            + vector_icon_nodebase(x, y, s, a)
        )
    r = s * 0.22
    return (
        f'<circle class="{"halo" if animated else ""}" cx="{x+s/2}" cy="{y+s/2}" r="{s*.78:.0f}" fill="url(#glow)"/>'
        f'<clipPath id="i-{p["slug"]}"><rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{r:.0f}"/></clipPath>'
        f'<image xlink:href="{icon_data(p["slug"])}" x="{x}" y="{y}" width="{s}" height="{s}" clip-path="url(#i-{p["slug"]})" preserveAspectRatio="xMidYMid slice"/>'
        f'<rect x="{x-.5}" y="{y-.5}" width="{s+1}" height="{s+1}" rx="{r:.0f}" fill="none" stroke="{a}" stroke-opacity=".5"/>'
        + (companion(p, x + s * 0.62, y + s * 0.62, s * 0.48) if p.get('icon2') else '')
    )


def badge(text: str, x: float, y: float, accent: str, anchor_end: bool = False) -> str:
    w = width(text, 10, mono=True, spacing=0.9) + 24
    x0 = x - w if anchor_end else x
    return (
        f'<rect x="{x0:.0f}" y="{y}" width="{w:.0f}" height="24" rx="12" fill="{accent}" fill-opacity=".11" stroke="{accent}" stroke-opacity=".48"/>'
        f'<text class="mono" x="{x0+w/2:.0f}" y="{y+15.5}" font-size="10" font-weight="bold" letter-spacing="0.9" fill="{accent}" text-anchor="middle">{escape(text)}</text>'
    )


def desktop(p: dict, animated: bool) -> str:
    W, H, a = 1000, 294, p['accent']
    tx = 154
    lines = wrap(p['text'], 74, 3)
    body = [
        f'<circle cx="860" cy="145" r="240" fill="url(#glow)"/>',
        icon_block(p, 34, 38, 92, animated),
        f'<text class="mono" x="{tx}" y="54" font-size="11" font-weight="bold" letter-spacing="1.4" fill="{a}">{escape(p["kicker"])}</text>',
        f'<text x="{tx}" y="92" font-size="31" font-weight="800" fill="{TEXT}" letter-spacing="-0.8">{escape(p["title"])}</text>',
        badge(p['badge'], 966, 32, a, True),
    ]
    desc_y = 122 if len(lines) == 3 else 130
    body += [
        f'<text x="{tx}" y="{desc_y+i*21}" font-size="14" fill="{SECONDARY}">{escape(l)}</text>'
        for i, l in enumerate(lines)
    ]
    c, bottom = chips(p['chips'], tx, 188, 530, a, 10.2)
    if bottom > 220:
        raise ValueError(f'Chips for {p["title"]} overflowed desktop row (bottom={bottom})')
    body.append(c)
    body.append(VISUALS[p['visual']](696, 74, 270, 140, a))
    body += [
        f'<line x1="34" y1="234" x2="966" y2="234" stroke="{GRID}"/>',
        f'<text class="mono" x="34" y="266" font-size="11.5" fill="{SECONDARY}"><tspan fill="{a}">◆</tspan>  {escape(p["stack"])}</text>',
        f'<text class="mono" x="966" y="266" font-size="11" fill="{MUTED}" text-anchor="end">{escape(p["platforms"])}  ·  {p["index"]}/{p["total"]}</text>',
    ]
    return frame(W, H, p, animated, ''.join(body))


def mobile(p: dict, animated: bool) -> str:
    W, a = 600, p['accent']
    tx = 126
    lines = wrap(p['text'], 52, 5)
    body = [
        f'<circle cx="490" cy="80" r="200" fill="url(#glow)"/>',
        icon_block(p, 28, 30, 82, animated),
        f'<text class="mono" x="{tx}" y="48" font-size="11" font-weight="bold" letter-spacing="1" fill="{a}">{escape(p["kicker"])}</text>',
        f'<text x="{tx}" y="84" font-size="29" font-weight="800" fill="{TEXT}" letter-spacing="-0.6">{escape(p["title"])}</text>',
        badge(p['badge'], tx, 96, a),
    ]
    y = 160
    body += [f'<text x="28" y="{y+i*25}" font-size="17" fill="{SECONDARY}">{escape(l)}</text>' for i, l in enumerate(lines)]
    y += len(lines) * 25 + 6
    c, y = chips(p['chips'], 28, y, 544, a, 11.8)
    body.append(c)
    y += 18
    body.append(VISUALS[p['visual']](28, y, 544, 124, a))
    y += 144
    body += [
        f'<line x1="28" y1="{y}" x2="572" y2="{y}" stroke="{GRID}"/>',
        f'<text class="mono" x="28" y="{y+31}" font-size="12.5" fill="{SECONDARY}"><tspan fill="{a}">◆</tspan>  {escape(p["stack"])}</text>',
        f'<text class="mono" x="572" y="{y+31}" font-size="12" fill="{MUTED}" text-anchor="end">{p["index"]}/{p["total"]}</text>',
    ]
    return frame(W, y + 52, p, animated, ''.join(body))


if __name__ == '__main__':
    for p in PROJECTS + AI_BUILDS:
        for animated, base in [(True, ROOT / 'assets/work'), (False, ROOT / 'assets/static/work')]:
            base.mkdir(parents=True, exist_ok=True)
            for suffix, render in [('', desktop), ('-mobile', mobile)]:
                svg = render(p, animated)
                ET.fromstring(svg)
                (base / f'{p["slug"]}{suffix}.svg').write_text(svg)
    print(f'Rendered {len(PROJECTS) + len(AI_BUILDS)} work/AI cards (desktop, mobile, static).')
