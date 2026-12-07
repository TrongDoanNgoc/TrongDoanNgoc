#!/usr/bin/env python3
"""Generate Obsidian Neural Studio SVG artwork, badges, and static fallbacks."""
from __future__ import annotations
import json
from html import escape
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
STATIC = ASSETS / 'static'
THEME = json.loads((ASSETS / 'theme.json').read_text())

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
EMERALD = THEME['emerald']
TEXT = THEME['text']
SECONDARY = THEME['secondary']
MUTED = THEME['muted']

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"

COMMON_STATIC_CSS = (
    f'text{{font-family:{SANS}}}'
    f'.mono{{font-family:{MONO}}}'
    '.title-grad{fill:url(#titleGrad)}'
    '.scan,.packet-hide{display:none}'
    '.wire-flow{stroke-dasharray:14 140;stroke-opacity:.45}'
)


def approx_w(text: str, size: float, mono: bool = False, bold: bool = False, spacing: float = 0.0) -> float:
    factor = 0.61 if mono else (0.59 if bold else 0.52)
    return len(text) * size * factor + max(0, len(text) - 1) * spacing


def monogram(x: float, y: float, s: float = 26) -> str:
    return (
        f'<g transform="translate({x},{y})">'
        f'<rect width="{s}" height="{s}" rx="7" fill="{SURFACE}" stroke="{BORDER_HI}"/>'
        f'<path d="M8 9L18 13L8 17M8 9V17" fill="none" stroke="url(#accent)" stroke-width="1.4" stroke-linejoin="round"/>'
        f'<circle cx="8" cy="9" r="2.1" fill="{VIOLET_SOFT}"/>'
        f'<circle cx="18" cy="13" r="2.2" fill="{CYAN}"/>'
        f'<circle cx="8" cy="17" r="2.1" fill="{INDIGO}"/>'
        '</g>'
    )


def neural_topology(ox: float, oy: float, scale: float = 1.0, animated: bool = True) -> str:
    """Multi-surface AI architecture diagram (local box 0..520 x 0..340, hub at 260,170)."""
    cx, cy = 260, 170
    # Clean symmetric cubic Beziers from inner card edges to central hub edges
    wires = [
        ('M186 58 C222 58, 224 122, 236 130', VIOLET, '0s'),
        ('M334 58 C298 58, 296 122, 284 130', EMERALD, '-1.4s'),
        ('M186 276 C222 276, 224 218, 236 210', CYAN, '-0.7s'),
        ('M334 276 C298 276, 296 218, 284 210', INDIGO, '-2.1s'),
    ]
    wire_svg = []
    for d, col, delay in wires:
        wire_svg.append(f'<path d="{d}" fill="none" stroke="{BORDER_HI}" stroke-width="1.35"/>')
        cls = 'wire-flow'
        style = f' style="animation-delay:{delay}"' if animated else ''
        wire_svg.append(
            f'<path class="{cls}"{style} d="{d}" fill="none" stroke="{col}" stroke-width="2.2" stroke-linecap="round"/>'
        )
    # Cross bridge between Models and Agent layer
    wire_svg.append(f'<path d="M186 42 H334" fill="none" stroke="{BORDER}" stroke-dasharray="3 5"/>')
    wire_svg.append(f'<path d="M186 292 H334" fill="none" stroke="{BORDER}" stroke-dasharray="3 5"/>')

    hub_aura = f'<circle class="{"pulse-soft" if animated else ""}" cx="{cx}" cy="{cy}" r="74" fill="url(#hubGlow)"/>'
    rings = (
        f'<circle cx="{cx}" cy="{cy}" r="146" fill="none" stroke="{BORDER}" stroke-dasharray="2 8" opacity=".85"/>'
        f'<circle cx="{cx}" cy="{cy}" r="102" fill="none" stroke="{BORDER}" opacity=".65"/>'
        f'<g class="{"orbit" if animated else ""}" style="transform-origin:{cx}px {cy}px">'
        f'<circle cx="{cx+146}" cy="{cy}" r="3.5" fill="{CYAN}"/>'
        f'<circle cx="{cx-146}" cy="{cy}" r="3" fill="{VIOLET}"/>'
        f'<circle cx="{cx}" cy="{cy-102}" r="2.2" fill="{EMERALD}"/>'
        '</g>'
    )

    # Tiny coordinate reticles
    reticles = (
        f'<text x="260" y="29" text-anchor="middle" class="mono" font-size="8.5" fill="{MUTED}" letter-spacing="1.4">ORCHESTRATION</text>'
        f'<text x="260" y="311" text-anchor="middle" class="mono" font-size="8.5" fill="{MUTED}" letter-spacing="1.4">MULTI-SURFACE</text>'
    )

    # Card TL: MODELS (10..186, 16..98)
    card_tl = (
        f'<g class="{"float-a" if animated else ""}">'
        f'<rect x="10" y="16" width="176" height="82" rx="12" fill="{BG}" fill-opacity=".92" stroke="{BORDER_HI}"/>'
        f'<line x1="22" y1="16.5" x2="174" y2="16.5" stroke="{VIOLET}" stroke-opacity=".45"/>'
        f'<circle cx="26" cy="34" r="3.2" fill="{VIOLET}"/>'
        f'<text x="36" y="37.5" class="mono" font-size="9.5" fill="{SECONDARY}" letter-spacing="1">MODELS</text>'
        f'<text x="172" y="37.5" text-anchor="end" class="mono" font-size="8.5" fill="{MUTED}">LLM</text>'
        f'<text x="24" y="61" font-size="12.5" font-weight="600" fill="{TEXT}">Gemini · Claude · GPT</text>'
        f'<rect x="24" y="74" width="148" height="6" rx="3" fill="{SURFACE}"/>'
        f'<rect x="24" y="74" width="108" height="6" rx="3" fill="url(#accent)"/>'
        f'<circle cx="186" cy="58" r="3" fill="{VIOLET}"/>'
        '</g>'
    )

    # Card TR: AGENT LAYER (334..510, 16..98)
    card_tr = (
        f'<g class="{"float-b" if animated else ""}">'
        f'<rect x="334" y="16" width="176" height="82" rx="12" fill="{BG}" fill-opacity=".92" stroke="{BORDER_HI}"/>'
        f'<line x1="346" y1="16.5" x2="498" y2="16.5" stroke="{EMERALD}" stroke-opacity=".45"/>'
        f'<circle cx="350" cy="34" r="3.2" fill="{EMERALD}"/>'
        f'<text x="360" y="37.5" class="mono" font-size="9.5" fill="{SECONDARY}" letter-spacing="1">AGENTS</text>'
        f'<text x="496" y="37.5" text-anchor="end" class="mono" font-size="8.5" fill="{MUTED}">MCP</text>'
        f'<text x="348" y="61" font-size="12.5" font-weight="600" fill="{TEXT}">Skills · Tools · Evals</text>'
        f'<rect x="348" y="71" width="42" height="15" rx="7.5" fill="{EMERALD}" fill-opacity=".14" stroke="{EMERALD}" stroke-opacity=".45"/>'
        f'<text x="369" y="81.5" text-anchor="middle" class="mono" font-size="7.8" fill="{EMERALD}">MCP</text>'
        f'<rect x="396" y="71" width="48" height="15" rx="7.5" fill="{CYAN}" fill-opacity=".12" stroke="{CYAN}" stroke-opacity=".4"/>'
        f'<text x="420" y="81.5" text-anchor="middle" class="mono" font-size="7.8" fill="{CYAN}">TOOLS</text>'
        f'<rect x="450" y="71" width="46" height="15" rx="7.5" fill="{VIOLET}" fill-opacity=".12" stroke="{VIOLET}" stroke-opacity=".4"/>'
        f'<text x="473" y="81.5" text-anchor="middle" class="mono" font-size="7.8" fill="{VIOLET_SOFT}">READY</text>'
        f'<circle cx="334" cy="58" r="3" fill="{EMERALD}"/>'
        '</g>'
    )

    # Central Hub: AI CORE (206..314, 130..210)
    hub = (
        f'<g>'
        f'<rect x="206" y="130" width="108" height="80" rx="18" fill="#10131e" stroke="url(#accent)" stroke-width="1.6"/>'
        f'<rect x="211" y="135" width="98" height="70" rx="14" fill="{SURFACE}" fill-opacity=".55" stroke="{BORDER}"/>'
        f'<path d="M260 147 L269 156 L260 165 L251 156 Z" fill="none" stroke="url(#accent)" stroke-width="1.6"/>'
        f'<circle class="{"pulse" if animated else ""}" cx="260" cy="156" r="2.6" fill="{CYAN}"/>'
        f'<text x="260" y="182" text-anchor="middle" class="mono" font-size="10.5" font-weight="bold" fill="{TEXT}" letter-spacing="1.2">AI CORE</text>'
        f'<text x="260" y="195" text-anchor="middle" class="mono" font-size="8" fill="{CYAN}" letter-spacing="1">GATEWAY</text>'
        '</g>'
    )

    # Card BL: MOBILE (10..186, 226..328)
    card_bl = (
        f'<g class="{"float-b" if animated else ""}">'
        f'<rect x="10" y="226" width="176" height="102" rx="12" fill="{BG}" fill-opacity=".94" stroke="{BORDER_HI}"/>'
        f'<line x1="22" y1="226.5" x2="174" y2="226.5" stroke="{CYAN}" stroke-opacity=".45"/>'
        f'<circle cx="26" cy="244" r="3.2" fill="{CYAN}"/>'
        f'<text x="36" y="247.5" class="mono" font-size="9.5" fill="{SECONDARY}" letter-spacing="1">MOBILE</text>'
        f'<text x="172" y="247.5" text-anchor="end" class="mono" font-size="8" fill="{MUTED}">iOS · AND</text>'
        f'<text x="24" y="269" font-size="12.5" font-weight="600" fill="{TEXT}">RN · Expo · Flutter</text>'
        f'<rect x="24" y="278" width="148" height="36" rx="7" fill="{CANVAS}" stroke="{BORDER}"/>'
        f'<path d="M33 305 L53 296 L71 300 L92 287 L112 293 L134 284 L161 289" fill="none" stroke="{CYAN}" stroke-opacity=".22" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="M33 305 L53 296 L71 300 L92 287 L112 293 L134 284 L161 289" fill="none" stroke="url(#accent)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="{"trace" if animated else ""}"/>'
        f'<circle class="{"pulse" if animated else ""}" cx="161" cy="289" r="3" fill="{CYAN}"/>'
        f'<circle cx="186" cy="276" r="3" fill="{CYAN}"/>'
        '</g>'
    )

    # Card BR: WEB (334..510, 226..328)
    card_br = (
        f'<g class="{"float-a" if animated else ""}">'
        f'<rect x="334" y="226" width="176" height="102" rx="12" fill="{BG}" fill-opacity=".94" stroke="{BORDER_HI}"/>'
        f'<line x1="346" y1="226.5" x2="498" y2="226.5" stroke="{INDIGO}" stroke-opacity=".45"/>'
        f'<circle cx="350" cy="244" r="2.6" fill="{BORDER_HI}"/>'
        f'<circle cx="359" cy="244" r="2.6" fill="{BORDER_HI}"/>'
        f'<circle cx="368" cy="244" r="2.6" fill="{INDIGO}"/>'
        f'<text x="380" y="247.5" class="mono" font-size="9.5" fill="{SECONDARY}" letter-spacing="1">WEB</text>'
        f'<text x="496" y="247.5" text-anchor="end" class="mono" font-size="8" fill="{MUTED}">APP</text>'
        f'<text x="348" y="269" font-size="12.5" font-weight="600" fill="{TEXT}">Next.js 16 · React 19</text>'
        f'<rect x="348" y="278" width="148" height="36" rx="7" fill="{CANVAS}" stroke="{BORDER}"/>'
        f'<line x1="372" y1="296" x2="472" y2="296" stroke="{BORDER_HI}" stroke-width="1.4"/>'
        f'<line class="{"wire-mini" if animated else ""}" x1="372" y1="296" x2="472" y2="296" stroke="{VIOLET_SOFT}" stroke-width="2" stroke-linecap="round"/>'
        f'<rect x="358" y="287" width="28" height="18" rx="5" fill="{SURFACE}" stroke="{VIOLET}" stroke-opacity=".6"/>'
        f'<rect x="408" y="287" width="28" height="18" rx="5" fill="{SURFACE}" stroke="{CYAN}" stroke-opacity=".7"/>'
        f'<rect x="458" y="287" width="28" height="18" rx="5" fill="{SURFACE}" stroke="{EMERALD}" stroke-opacity=".65"/>'
        f'<circle cx="372" cy="296" r="2.6" fill="{VIOLET_SOFT}"/>'
        f'<circle cx="422" cy="296" r="2.6" fill="{CYAN}"/>'
        f'<circle cx="472" cy="296" r="2.6" fill="{EMERALD}"/>'
        f'<circle cx="334" cy="276" r="3" fill="{INDIGO}"/>'
        '</g>'
    )

    return (
        f'<g transform="translate({ox},{oy}) scale({scale})">'
        + hub_aura + rings + reticles + ''.join(wire_svg) + card_tl + card_tr + card_bl + card_br + hub
        + '</g>'
    )


def header_css(animated: bool) -> str:
    if not animated:
        return COMMON_STATIC_CSS
    return (
        f'text{{font-family:{SANS}}}'
        f'.mono{{font-family:{MONO}}}'
        '.title-grad{fill:url(#titleGrad)}'
        '.orbit{animation:spin 26s linear infinite}'
        '.pulse{animation:pulse 2.8s ease-in-out infinite}'
        '.pulse-soft{animation:pulseSoft 4.6s ease-in-out infinite}'
        '.float-a{animation:floatY 6.5s ease-in-out infinite}'
        '.float-b{animation:floatY 7.5s ease-in-out infinite reverse}'
        '.wire-flow{stroke-dasharray:20 140;stroke-dashoffset:160;animation:flow 3.6s linear infinite}'
        '.wire-mini{stroke-dasharray:16 84;stroke-dashoffset:100;animation:flowMini 2.6s linear infinite}'
        '.trace{stroke-dasharray:220;stroke-dashoffset:0;animation:trace 5.5s ease-in-out infinite}'
        '.bloom{transform-box:fill-box;transform-origin:center;animation:bloom 14s ease-in-out infinite alternate}'
        '.bloom-b{animation-delay:-7s;animation-direction:alternate-reverse}'
        '.scan{animation:scan 9s ease-in-out infinite}'
        '@keyframes spin{to{transform:rotate(360deg)}}'
        '@keyframes pulse{0%,100%{opacity:.45}50%{opacity:1}}'
        '@keyframes pulseSoft{0%,100%{opacity:.4}50%{opacity:.85}}'
        '@keyframes floatY{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}'
        '@keyframes flow{to{stroke-dashoffset:0}}'
        '@keyframes flowMini{to{stroke-dashoffset:0}}'
        '@keyframes trace{0%{stroke-dashoffset:220}55%,100%{stroke-dashoffset:0}}'
        '@keyframes bloom{from{transform:translate(-18px,10px) scale(.95)}to{transform:translate(18px,-12px) scale(1.08)}}'
        '@keyframes scan{0%,100%{transform:translateY(0);opacity:0}15%,85%{opacity:.35}50%{transform:translateY(340px);opacity:.45}}'
        '@media(prefers-reduced-motion:reduce){*{animation:none!important}.scan{display:none}}'
    )


def header_defs(w: int, h: int, gx: float, gy: float, gr: float) -> str:
    return (
        '<defs>'
        f'<clipPath id="hc"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="20"/></clipPath>'
        '<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">'
        '<circle cx="12" cy="12" r="1.05" fill="#4e5676" fill-opacity=".48"/>'
        '</pattern>'
        f'<radialGradient id="maskGrad" cx="{gx}" cy="{gy}" r="{gr}" gradientUnits="userSpaceOnUse">'
        '<stop offset="0" stop-color="#ffffff" stop-opacity=".95"/>'
        '<stop offset=".65" stop-color="#ffffff" stop-opacity=".35"/>'
        '<stop offset="1" stop-color="#ffffff" stop-opacity="0"/>'
        '</radialGradient>'
        f'<mask id="dotMask"><rect width="{w}" height="{h}" fill="url(#maskGrad)"/></mask>'
        '<linearGradient id="frameStroke" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{BORDER_HI}"/><stop offset="1" stop-color="{BORDER}"/>'
        '</linearGradient>'
        '<linearGradient id="topSheen" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#ffffff" stop-opacity="0"/>'
        '<stop offset=".35" stop-color="#c4b5fd" stop-opacity=".38"/>'
        '<stop offset=".65" stop-color="#38bdf8" stop-opacity=".38"/>'
        '<stop offset="1" stop-color="#ffffff" stop-opacity="0"/>'
        '</linearGradient>'
        '<linearGradient id="titleGrad" x1="0" y1="0" x2="1" y2=".15">'
        f'<stop offset="0" stop-color="#ffffff"/><stop offset=".48" stop-color="{VIOLET_SOFT}"/><stop offset="1" stop-color="{CYAN}"/>'
        '</linearGradient>'
        '<linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{VIOLET}"/><stop offset=".55" stop-color="{INDIGO}"/><stop offset="1" stop-color="{CYAN}"/>'
        '</linearGradient>'
        '<radialGradient id="vBloom"><stop stop-color="#7c3aed" stop-opacity=".24"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="cBloom"><stop stop-color="#0ea5e9" stop-opacity=".16"/><stop offset="1" stop-color="#0ea5e9" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="lBloom"><stop stop-color="#6366f1" stop-opacity=".09"/><stop offset="1" stop-color="#6366f1" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="hubGlow"><stop stop-color="#8b5cf6" stop-opacity=".34"/><stop offset=".55" stop-color="#38bdf8" stop-opacity=".12"/><stop offset="1" stop-color="#38bdf8" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="scanLine" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#38bdf8" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="#38bdf8" stop-opacity=".5"/>'
        '<stop offset="1" stop-color="#38bdf8" stop-opacity="0"/>'
        '</linearGradient>'
        '</defs>'
    )


def render_pills(items: list[tuple[str, str]], x: float, y: float, size: float = 11.0, gap: float = 8.0) -> str:
    out = []
    cx = x
    for label, dot in items:
        tw = approx_w(label, size, mono=True, spacing=0.4)
        w = tw + 34
        out.append(
            f'<rect x="{cx:.0f}" y="{y}" width="{w:.0f}" height="30" rx="15" fill="{SURFACE}" stroke="{BORDER_HI}"/>'
            f'<circle cx="{cx+13:.0f}" cy="{y+15}" r="3" fill="{dot}"/>'
            f'<text x="{cx+23:.0f}" y="{y+19}" class="mono" font-size="{size}" letter-spacing="0.4" fill="#e2e5f0">{escape(label)}</text>'
        )
        cx += w + gap
    return ''.join(out)


def build_header_desktop(animated: bool) -> str:
    W, H = 1200, 520
    pills = [
        ('REACT NATIVE', CYAN),
        ('FLUTTER', INDIGO),
        ('NEXT.JS', TEXT),
        ('TYPESCRIPT', VIOLET),
        ('AI / MCP', EMERALD),
    ]
    body = [
        f'<rect width="{W}" height="{H}" rx="20" fill="{CANVAS}"/>',
        f'<g clip-path="url(#hc)">',
        f'<ellipse class="{"bloom" if animated else ""}" cx="930" cy="145" rx="430" ry="260" fill="url(#vBloom)"/>',
        f'<ellipse class="{"bloom bloom-b" if animated else ""}" cx="820" cy="430" rx="350" ry="210" fill="url(#cBloom)"/>',
        f'<ellipse cx="180" cy="250" rx="300" ry="220" fill="url(#lBloom)"/>',
        f'<rect width="{W}" height="{H}" fill="url(#dots)" mask="url(#dotMask)"/>',
        f'<rect class="scan" x="625" y="96" width="520" height="1.5" fill="url(#scanLine)"/>',
        # Top chrome bar
        f'<path d="M48 68H1152" stroke="{GRID}"/>',
        monogram(48, 21, 26),
        f'<text x="84" y="39" class="mono" font-size="14.5" font-weight="bold" fill="{TEXT}" letter-spacing="0.6">DNT<tspan fill="{CYAN}">.</tspan></text>',
        f'<line x1="128" y1="26" x2="128" y2="42" stroke="{BORDER_HI}"/>',
        f'<text x="142" y="38.5" class="mono" font-size="10.5" fill="{MUTED}" letter-spacing="1.8">PRODUCT &amp; AI-NATIVE ENGINEER</text>',
        # Location status pill
        f'<rect x="920" y="20" width="232" height="28" rx="14" fill="{BG}" stroke="{BORDER_HI}"/>',
        f'<circle cx="938" cy="34" r="5.5" fill="{EMERALD}" fill-opacity=".18"/>',
        f'<circle class="{"pulse" if animated else ""}" cx="938" cy="34" r="3" fill="{EMERALD}"/>',
        f'<text x="952" y="37.5" class="mono" font-size="10" fill="{SECONDARY}" letter-spacing="1">HO CHI MINH CITY · UTC+7</text>',
        # Eyebrow
        f'<rect x="48" y="120" width="22" height="2.5" rx="1.25" fill="url(#accent)"/>',
        f'<text x="80" y="125" class="mono" font-size="11.5" fill="{VIOLET_SOFT}" letter-spacing="2.1">DOAN NGOC TRONG</text>',
        # Display title
        f'<text x="45" y="204" font-size="66" font-weight="800" fill="{TEXT}" letter-spacing="-2.6">Mobile. Web.</text>',
        f'<text x="45" y="276" class="title-grad" font-size="66" font-weight="800" fill="{VIOLET_SOFT}" letter-spacing="-2.6">AI-native craft.</text>',
        # Subheadline
        f'<text x="48" y="328" font-size="17.5" fill="{SECONDARY}">Shipping production fintech, healthcare, and indie products</text>',
        f'<text x="48" y="355" font-size="17.5" fill="{SECONDARY}">with LLM workflows, agent tooling, and high-craft interfaces.</text>',
        # Stack pills
        render_pills(pills, 48, 395, 10.5, 8),
        # Right multi-surface neural topology
        neural_topology(628, 97, 1.0, animated),
        # Bottom telemetry bar
        f'<path d="M48 468H1152" stroke="{GRID}"/>',
        f'<text x="48" y="497" class="mono" font-size="10" fill="{MUTED}" letter-spacing="1.4">FINTECH  /  HEALTHCARE  /  EDTECH  /  AI WORKFLOWS  /  INDIE</text>',
        f'<text x="1152" y="497" text-anchor="end" class="mono" font-size="10" fill="{SECONDARY}" letter-spacing="1">NOW <tspan fill="{CYAN}">●</tspan> HD SECURITIES  ·  PRIVATE NEST</text>',
        '</g>',
        f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="20" fill="none" stroke="url(#frameStroke)"/>',
        f'<line x1="140" y1="1.5" x2="1060" y2="1.5" stroke="url(#topSheen)" stroke-width="1.2"/>',
    ]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">'
        '<title id="title">Doan Ngoc Trong — Mobile. Web. AI-native craft.</title>'
        '<desc id="desc">Obsidian neural profile header showing multi-surface mobile, web, and AI architecture. Motion respects prefers-reduced-motion.</desc>'
        f'<style>{header_css(animated)}</style>'
        f'{header_defs(W, H, 890, 265, 360)}'
        f'{"".join(body)}</svg>\n'
    )


def build_header_mobile(animated: bool) -> str:
    W, H = 600, 740
    body = [
        f'<rect width="{W}" height="{H}" rx="20" fill="{CANVAS}"/>',
        f'<g clip-path="url(#hc)">',
        f'<ellipse class="{"bloom" if animated else ""}" cx="420" cy="210" rx="280" ry="260" fill="url(#vBloom)"/>',
        f'<ellipse class="{"bloom bloom-b" if animated else ""}" cx="180" cy="560" rx="260" ry="220" fill="url(#cBloom)"/>',
        f'<rect width="{W}" height="{H}" fill="url(#dots)" mask="url(#dotMask)"/>',
        # Top chrome
        f'<path d="M28 66H572" stroke="{GRID}"/>',
        monogram(28, 20, 26),
        f'<text x="64" y="38" class="mono" font-size="15" font-weight="bold" fill="{TEXT}">DNT<tspan fill="{CYAN}">.</tspan></text>',
        f'<rect x="396" y="19" width="176" height="28" rx="14" fill="{BG}" stroke="{BORDER_HI}"/>',
        f'<circle class="{"pulse" if animated else ""}" cx="414" cy="33" r="3" fill="{EMERALD}"/>',
        f'<text x="427" y="36.5" class="mono" font-size="10.5" fill="{SECONDARY}" letter-spacing="0.9">HCMC · UTC+7</text>',
        # Eyebrow & headline
        f'<rect x="28" y="106" width="22" height="2.5" rx="1.25" fill="url(#accent)"/>',
        f'<text x="60" y="111" class="mono" font-size="12.5" fill="{VIOLET_SOFT}" letter-spacing="2">DOAN NGOC TRONG</text>',
        f'<text x="26" y="180" font-size="58" font-weight="800" fill="{TEXT}" letter-spacing="-2.4">Mobile. Web.</text>',
        f'<text x="26" y="242" class="title-grad" font-size="56" font-weight="800" fill="{VIOLET_SOFT}" letter-spacing="-2.4">AI-native craft.</text>',
        f'<text x="28" y="286" font-size="18.5" fill="{SECONDARY}">Fintech, healthcare, and indie products</text>',
        f'<text x="28" y="314" font-size="18.5" fill="{SECONDARY}">built with LLM workflows &amp; agent tooling.</text>',
        # Topology centered
        neural_topology(40, 344, 1.0, animated),
        # Footer strip
        f'<path d="M28 690H572" stroke="{GRID}"/>',
        f'<text x="300" y="718" text-anchor="middle" class="mono" font-size="11.5" fill="{SECONDARY}" letter-spacing="0.8">RN · FLUTTER · NEXT.JS · TYPESCRIPT · AI / MCP</text>',
        '</g>',
        f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="20" fill="none" stroke="url(#frameStroke)"/>',
        f'<line x1="80" y1="1.5" x2="520" y2="1.5" stroke="url(#topSheen)" stroke-width="1.2"/>',
    ]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">'
        '<title id="title">Doan Ngoc Trong — Mobile. Web. AI-native craft.</title>'
        '<desc id="desc">Mobile profile header with multi-surface AI architecture diagram.</desc>'
        f'<style>{header_css(animated)}</style>'
        f'{header_defs(W, H, 300, 500, 310)}'
        f'{"".join(body)}</svg>\n'
    )


def build_focus_desktop(animated: bool) -> str:
    W, H = 1000, 166
    cards = [
        ('01 // CURRENT ROLE', CYAN, 'HD Invest', 'HD Securities · Jun 2026 — Present', 'Flutter · Dart · NFC eKYC · Live orders'),
        ('02 // INDIE FLAGSHIP', VIOLET, 'Private Nest', 'iOS · Android · Web · Live on stores', 'Expo 58 · Next.js 16 · Supabase · Gemini'),
        ('03 // AI WORKFLOW', EMERALD, 'Agent-Native', 'Human-in-the-loop product delivery', 'Claude Code · Cursor · Codex · T3 · MCP'),
    ]
    cw, gap = 320, 20
    css = (
        f'text{{font-family:{SANS}}}.mono{{font-family:{MONO}}}'
        + ('.pulse{animation:pulse 2.8s ease-in-out infinite}@keyframes pulse{0%,100%{opacity:.4}50%{opacity:1}}'
           '@media(prefers-reduced-motion:reduce){*{animation:none!important}}' if animated else '')
    )
    parts = [f'<defs>']
    for i, (_, col, _, _, _) in enumerate(cards):
        parts.append(
            f'<radialGradient id="fg{i}" cx=".85" cy=".1" r=".7">'
            f'<stop stop-color="{col}" stop-opacity=".16"/><stop offset="1" stop-color="{col}" stop-opacity="0"/>'
            '</radialGradient>'
            f'<clipPath id="fc{i}"><rect x="{i*(cw+gap)+1}" y="1" width="{cw-2}" height="{H-2}" rx="16"/></clipPath>'
        )
    parts.append('</defs>')
    for i, (kicker, col, title, sub, meta) in enumerate(cards):
        x = i * (cw + gap)
        parts.append(
            f'<rect x="{x+1}" y="1" width="{cw-2}" height="{H-2}" rx="16" fill="{BG}" stroke="{BORDER}"/>'
            f'<g clip-path="url(#fc{i})">'
            f'<rect x="{x}" y="0" width="{cw}" height="{H}" fill="url(#fg{i})"/>'
            f'<line x1="{x+24}" y1="1.5" x2="{x+cw-24}" y2="1.5" stroke="{col}" stroke-opacity=".5"/>'
            f'<circle class="{"pulse" if animated else ""}" cx="{x+26}" cy="31" r="3.5" fill="{col}"/>'
            f'<text x="{x+38}" y="35" class="mono" font-size="10" fill="{col}" letter-spacing="1.2">{escape(kicker)}</text>'
            f'<text x="{x+24}" y="76" font-size="25" font-weight="700" fill="{TEXT}" letter-spacing="-0.6">{escape(title)}</text>'
            f'<text x="{x+24}" y="102" font-size="13.5" fill="{SECONDARY}">{escape(sub)}</text>'
            f'<line x1="{x+24}" y1="122" x2="{x+cw-24}" y2="122" stroke="{GRID}"/>'
            f'<text x="{x+24}" y="145" class="mono" font-size="10.5" fill="{MUTED}">{escape(meta)}</text>'
            '</g>'
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title">'
        '<title id="title">Current focus: HD Invest at HD Securities, Private Nest indie app, and Agent-Native AI workflow.</title>'
        f'<style>{css}</style>{"".join(parts)}</svg>\n'
    )


def build_focus_mobile(animated: bool) -> str:
    W, ch, gap = 600, 130, 14
    H = ch * 3 + gap * 2
    cards = [
        ('01 // CURRENT ROLE', CYAN, 'HD Invest', 'HD Securities · Jun 2026 — Present', 'Flutter · Dart · NFC eKYC · Live orders'),
        ('02 // INDIE FLAGSHIP', VIOLET, 'Private Nest', 'iOS · Android · Web · Live on stores', 'Expo 58 · Next.js 16 · Supabase · Gemini'),
        ('03 // AI WORKFLOW', EMERALD, 'Agent-Native', 'Human-in-the-loop product delivery', 'Claude Code · Cursor · Codex · T3 · MCP'),
    ]
    css = (
        f'text{{font-family:{SANS}}}.mono{{font-family:{MONO}}}'
        + ('.pulse{animation:pulse 2.8s ease-in-out infinite}@keyframes pulse{0%,100%{opacity:.4}50%{opacity:1}}'
           '@media(prefers-reduced-motion:reduce){*{animation:none!important}}' if animated else '')
    )
    parts = ['<defs>']
    for i, (_, col, _, _, _) in enumerate(cards):
        parts.append(
            f'<radialGradient id="fg{i}" cx=".9" cy=".15" r=".7">'
            f'<stop stop-color="{col}" stop-opacity=".16"/><stop offset="1" stop-color="{col}" stop-opacity="0"/>'
            '</radialGradient>'
        )
    parts.append('</defs>')
    for i, (kicker, col, title, sub, meta) in enumerate(cards):
        y = i * (ch + gap)
        parts.append(
            f'<rect x="1" y="{y+1}" width="{W-2}" height="{ch-2}" rx="16" fill="{BG}" stroke="{BORDER}"/>'
            f'<rect x="1" y="{y+1}" width="{W-2}" height="{ch-2}" rx="16" fill="url(#fg{i})"/>'
            f'<line x1="28" y1="{y+1.5}" x2="572" y2="{y+1.5}" stroke="{col}" stroke-opacity=".48"/>'
            f'<circle class="{"pulse" if animated else ""}" cx="28" cy="{y+29}" r="4" fill="{col}"/>'
            f'<text x="42" y="{y+33}" class="mono" font-size="11.5" fill="{col}" letter-spacing="1.2">{escape(kicker)}</text>'
            f'<text x="28" y="{y+70}" font-size="27" font-weight="700" fill="{TEXT}" letter-spacing="-0.5">{escape(title)}</text>'
            f'<text x="572" y="{y+68}" text-anchor="end" font-size="13.5" fill="{SECONDARY}">{escape(sub)}</text>'
            f'<text x="28" y="{y+104}" class="mono" font-size="12.5" fill="{MUTED}">{escape(meta)}</text>'
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title">'
        '<title id="title">Current focus: HD Invest, Private Nest, and Agent-Native AI workflow.</title>'
        f'<style>{css}</style>{"".join(parts)}</svg>\n'
    )


def build_terminal_desktop(animated: bool) -> str:
    W, H = 1000, 278
    css = (
        f'text{{font-family:{MONO}}}'
        f'.sans{{font-family:{SANS}}}'
        + (
            '.type{animation:typing 10s steps(52,end) infinite}'
            '.cursor{animation:blink 1.1s steps(2,end) infinite}'
            '.pulse{animation:pulse 2.4s ease-in-out infinite}'
            '.loop{stroke-dasharray:26 240;stroke-dashoffset:266;animation:loop 4.2s linear infinite}'
            '@keyframes typing{0%,6%{clip-path:inset(0 100% 0 0)}36%,90%{clip-path:inset(0 0 0 0)}100%{clip-path:inset(0 100% 0 0)}}'
            '@keyframes blink{50%{opacity:0}}'
            '@keyframes pulse{0%,100%{opacity:.4}50%{opacity:1}}'
            '@keyframes loop{to{stroke-dashoffset:0}}'
            '@media(prefers-reduced-motion:reduce){*{animation:none!important}}'
            if animated else
            '.loop{stroke-dasharray:18 240;stroke-opacity:.45}'
        )
    )
    rows = [
        (VIOLET, 'spec  ', 'Interaction states, typed contracts & clean boundaries'),
        (CYAN, 'build ', 'Expo · Flutter · Next.js 16 · Supabase · Gemini AI'),
        (INDIGO, 'agent ', 'Claude Code · Cursor · Codex · T3 Code · MCP skills'),
        (EMERALD, 'ship  ', 'Human review, telemetry, perf checks & store release'),
    ]
    rows_svg = []
    for i, (col, tag, desc) in enumerate(rows):
        y = 122 + i * 31
        rows_svg.append(
            f'<text x="28" y="{y}" font-size="13.5" fill="{col}">◆ <tspan font-weight="bold">{tag}</tspan></text>'
            f'<text x="112" y="{y}" font-size="13" fill="#d4d8e8">{escape(desc)}</text>'
            f'<text x="656" y="{y}" text-anchor="end" font-size="11" fill="{MUTED}">ok</text>'
        )

    # Right loop panel (x=688..976)
    nodes = [
        (732, 108, 'SPEC', VIOLET),
        (890, 108, 'BUILD', CYAN),
        (890, 194, 'EVAL', INDIGO),
        (732, 194, 'SHIP', EMERALD),
    ]
    node_svg = []
    for nx, ny, label, col in nodes:
        node_svg.append(
            f'<rect x="{nx-40}" y="{ny-18}" width="80" height="36" rx="10" fill="{SURFACE}" stroke="{col}" stroke-opacity=".55"/>'
            f'<circle cx="{nx-24}" cy="{ny}" r="2.8" fill="{col}"/>'
            f'<text x="{nx+5}" y="{ny+4}" text-anchor="middle" font-size="10.5" font-weight="bold" fill="{TEXT}" letter-spacing="0.8">{label}</text>'
        )

    body = (
        '<defs>'
        '<linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{VIOLET}"/><stop offset=".5" stop-color="{CYAN}"/><stop offset="1" stop-color="{EMERALD}"/>'
        '</linearGradient>'
        '<radialGradient id="tg" cx=".85" cy=".5" r=".45">'
        '<stop stop-color="#8b5cf6" stop-opacity=".14"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/>'
        '</radialGradient>'
        '</defs>'
        f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="{BG}" stroke="{BORDER}"/>'
        f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="url(#tg)"/>'
        f'<path d="M1 44H{W-1}" stroke="{BORDER}"/>'
        f'<circle cx="24" cy="22" r="4.5" fill="#2d3348"/><circle cx="41" cy="22" r="4.5" fill="#2d3348"/><circle cx="58" cy="22" r="4.5" fill="#2d3348"/>'
        f'<text x="82" y="26.5" font-size="11.5" fill="{SECONDARY}">trong@studio  —  agent-loop  ·  <tspan fill="{MUTED}">~/workspace</tspan></text>'
        f'<rect x="816" y="11" width="160" height="22" rx="11" fill="{EMERALD}" fill-opacity=".1" stroke="{EMERALD}" stroke-opacity=".35"/>'
        f'<circle class="{"pulse" if animated else ""}" cx="831" cy="22" r="2.8" fill="{EMERALD}"/>'
        f'<text x="842" y="25.5" font-size="9.5" fill="{EMERALD}" letter-spacing="0.8">MCP · CONNECTED</text>'
        # Command line
        f'<text x="28" y="83" font-size="14.5" fill="{CYAN}" font-weight="bold">❯</text>'
        f'<g class="{"type" if animated else ""}"><text x="50" y="83" font-size="14" fill="{TEXT}">ship --surface mobile,web --ai gemini,mcp --verify</text></g>'
        f'<line x1="28" y1="98" x2="656" y2="98" stroke="{GRID}"/>'
        + ''.join(rows_svg) +
        f'<text x="28" y="252" font-size="13.5" fill="{VIOLET}">❯ <tspan fill="{MUTED}">ready for next iteration </tspan><tspan class="{"cursor" if animated else ""}" fill="{CYAN}">▍</tspan></text>'
        # Vertical divider
        f'<line x1="680" y1="44" x2="680" y2="{H-1}" stroke="{BORDER}"/>'
        f'<text x="811" y="73" text-anchor="middle" font-size="9.5" fill="{MUTED}" letter-spacing="1.6">ITERATION LOOP</text>'
        f'<rect x="732" y="108" width="158" height="86" rx="22" fill="none" stroke="{BORDER_HI}" stroke-width="1.4"/>'
        f'<rect class="loop" x="732" y="108" width="158" height="86" rx="22" fill="none" stroke="url(#accent)" stroke-width="2.4" stroke-linecap="round"/>'
        + ''.join(node_svg) +
        f'<text x="811" y="240" text-anchor="middle" font-size="9.5" fill="{SECONDARY}">mode: <tspan fill="{TEXT}">human-in-the-loop</tspan></text>'
        f'<text x="811" y="256" text-anchor="middle" font-size="9" fill="{MUTED}">bun · ts strict · eas workflows</text>'
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title">'
        '<title id="title">Agentic engineering loop: spec, build across mobile/web/AI, orchestrate agent tools, and human-verify releases.</title>'
        f'<style>{css}</style>{body}</svg>\n'
    )


def build_terminal_mobile(animated: bool) -> str:
    W, H = 600, 290
    css = (
        f'text{{font-family:{MONO}}}'
        + (
            '.type{animation:typing 10s steps(40,end) infinite}'
            '.cursor{animation:blink 1.1s steps(2,end) infinite}'
            '.pulse{animation:pulse 2.4s ease-in-out infinite}'
            '@keyframes typing{0%,6%{clip-path:inset(0 100% 0 0)}36%,90%{clip-path:inset(0 0 0 0)}100%{clip-path:inset(0 100% 0 0)}}'
            '@keyframes blink{50%{opacity:0}}'
            '@keyframes pulse{0%,100%{opacity:.4}50%{opacity:1}}'
            '@media(prefers-reduced-motion:reduce){*{animation:none!important}}'
            if animated else ''
        )
    )
    rows = [
        (VIOLET, 'spec ', 'States, contracts & architecture'),
        (CYAN, 'build', 'Expo · Flutter · Next.js · Gemini'),
        (INDIGO, 'agent', 'Claude · Cursor · Codex · MCP'),
        (EMERALD, 'ship ', 'Human review, telemetry & release'),
    ]
    rows_svg = []
    for i, (col, tag, desc) in enumerate(rows):
        y = 128 + i * 33
        rows_svg.append(
            f'<text x="24" y="{y}" font-size="14.5" fill="{col}">◆ <tspan font-weight="bold">{tag}</tspan></text>'
            f'<text x="112" y="{y}" font-size="14" fill="#d4d8e8">{escape(desc)}</text>'
        )
    body = (
        f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="{BG}" stroke="{BORDER}"/>'
        f'<path d="M1 44H{W-1}" stroke="{BORDER}"/>'
        f'<circle cx="24" cy="22" r="4.5" fill="#2d3348"/><circle cx="41" cy="22" r="4.5" fill="#2d3348"/><circle cx="58" cy="22" r="4.5" fill="#2d3348"/>'
        f'<text x="80" y="26.5" font-size="12" fill="{SECONDARY}">trong@studio — agent-loop</text>'
        f'<circle class="{"pulse" if animated else ""}" cx="496" cy="22" r="3" fill="{EMERALD}"/>'
        f'<text x="508" y="26" font-size="10.5" fill="{EMERALD}">MCP LIVE</text>'
        f'<text x="24" y="84" font-size="15" fill="{CYAN}" font-weight="bold">❯</text>'
        f'<g class="{"type" if animated else ""}"><text x="46" y="84" font-size="14.5" fill="{TEXT}">ship --surface mobile,web --verify</text></g>'
        f'<line x1="24" y1="100" x2="576" y2="100" stroke="{GRID}"/>'
        + ''.join(rows_svg) +
        f'<text x="24" y="264" font-size="14" fill="{VIOLET}">❯ <tspan fill="{MUTED}">human-in-the-loop </tspan><tspan class="{"cursor" if animated else ""}" fill="{CYAN}">▍</tspan></text>'
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title">'
        '<title id="title">Agentic engineering loop across mobile, web, and AI.</title>'
        f'<style>{css}</style>{body}</svg>\n'
    )


def build_divider(animated: bool) -> str:
    W, H = 1200, 28
    css = (
        '.beam{stroke-dasharray:180 1200;stroke-dashoffset:1380;animation:glide 5.5s linear infinite}'
        '@keyframes glide{to{stroke-dashoffset:0}}'
        '@media(prefers-reduced-motion:reduce){*{animation:none!important}.beam{display:none}}'
        if animated else '.beam{display:none}'
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="presentation">'
        '<defs>'
        '<linearGradient id="lineFade" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#2a3044" stop-opacity="0"/>'
        '<stop offset=".18" stop-color="#2a3044" stop-opacity="1"/>'
        '<stop offset=".82" stop-color="#2a3044" stop-opacity="1"/>'
        '<stop offset="1" stop-color="#2a3044" stop-opacity="0"/>'
        '</linearGradient>'
        '<linearGradient id="beamGrad" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{VIOLET}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{CYAN}" stop-opacity=".95"/>'
        f'<stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/>'
        '</linearGradient>'
        '</defs>'
        f'<style>{css}</style>'
        '<line x1="0" y1="14" x2="1200" y2="14" stroke="url(#lineFade)" stroke-width="1"/>'
        '<line class="beam" x1="80" y1="14" x2="1120" y2="14" stroke="url(#beamGrad)" stroke-width="1.6"/>'
        f'<line x1="572" y1="14" x2="584" y2="14" stroke="{VIOLET}" stroke-opacity=".55" stroke-width="1.2"/>'
        f'<line x1="616" y1="14" x2="628" y2="14" stroke="{CYAN}" stroke-opacity=".55" stroke-width="1.2"/>'
        f'<path d="M600 9 L605 14 L600 19 L595 14 Z" fill="{BG}" stroke="{VIOLET_SOFT}" stroke-width="1.2"/>'
        f'<circle cx="600" cy="14" r="1.4" fill="{CYAN}"/>'
        '</svg>\n'
    )


def build_footer_desktop(animated: bool) -> str:
    W, H = 1200, 192
    css = (
        f'text{{font-family:{SANS}}}.mono{{font-family:{MONO}}}'
        + ('.pulse{animation:pulse 3s ease-in-out infinite}.bloom{animation:bloom 12s ease-in-out infinite alternate}'
           '@keyframes pulse{0%,100%{opacity:.45}50%{opacity:1}}'
           '@keyframes bloom{from{opacity:.55}to{opacity:1}}'
           '@media(prefers-reduced-motion:reduce){*{animation:none!important}}' if animated else '')
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title">'
        '<title id="title">Let’s build something sharp. Contact Doan Ngoc Trong.</title>'
        '<defs>'
        f'<clipPath id="fc"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="20"/></clipPath>'
        '<pattern id="fdots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="12" cy="12" r="1" fill="#4e5676" fill-opacity=".35"/></pattern>'
        '<radialGradient id="fmask" cx="980" cy="96" r="360" gradientUnits="userSpaceOnUse"><stop stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
        f'<mask id="fm"><rect width="{W}" height="{H}" fill="url(#fmask)"/></mask>'
        '<radialGradient id="fv" cx=".78" cy=".2" r=".55"><stop stop-color="#7c3aed" stop-opacity=".22"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="fc2" cx=".2" cy=".95" r=".45"><stop stop-color="#0ea5e9" stop-opacity=".14"/><stop offset="1" stop-color="#0ea5e9" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{VIOLET}"/><stop offset="1" stop-color="{CYAN}"/>'
        '</linearGradient>'
        '<linearGradient id="topSheen" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{CYAN}" stop-opacity=".42"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/>'
        '</linearGradient>'
        '</defs>'
        f'<style>{css}</style>'
        f'<rect width="{W}" height="{H}" rx="20" fill="{CANVAS}"/>'
        '<g clip-path="url(#fc)">'
        f'<rect class="{"bloom" if animated else ""}" width="{W}" height="{H}" fill="url(#fv)"/>'
        f'<rect width="{W}" height="{H}" fill="url(#fc2)"/>'
        f'<rect width="{W}" height="{H}" fill="url(#fdots)" mask="url(#fm)"/>'
        f'<rect x="48" y="42" width="18" height="2.5" rx="1.25" fill="url(#accent)"/>'
        f'<text x="76" y="47" class="mono" font-size="10.5" letter-spacing="2" fill="{VIOLET_SOFT}">NEXT CONVERSATION</text>'
        f'<text x="46" y="102" font-size="44" font-weight="800" fill="{TEXT}" letter-spacing="-1.4">Let’s build something sharp.</text>'
        f'<text x="48" y="138" font-size="16.5" fill="{SECONDARY}">High-craft mobile &amp; web products. Grounded AI systems. Shipped to production.</text>'
        # Right CTA pill
        f'<rect x="812" y="71" width="340" height="50" rx="25" fill="{SURFACE}" stroke="url(#accent)" stroke-width="1.3"/>'
        f'<circle class="{"pulse" if animated else ""}" cx="838" cy="96" r="4" fill="{EMERALD}"/>'
        f'<text x="854" y="100.5" class="mono" font-size="12.5" fill="{TEXT}">trong.doanngoc2023@gmail.com</text>'
        f'<text x="1128" y="101" text-anchor="end" font-size="16" fill="{CYAN}">↗</text>'
        '</g>'
        f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="20" fill="none" stroke="{BORDER_HI}"/>'
        f'<line x1="160" y1="1.5" x2="1040" y2="1.5" stroke="url(#topSheen)" stroke-width="1.2"/>'
        '</svg>\n'
    )


def build_footer_mobile(animated: bool) -> str:
    W, H = 600, 232
    css = (
        f'text{{font-family:{SANS}}}.mono{{font-family:{MONO}}}'
        + ('.pulse{animation:pulse 3s ease-in-out infinite}@keyframes pulse{0%,100%{opacity:.45}50%{opacity:1}}'
           '@media(prefers-reduced-motion:reduce){*{animation:none!important}}' if animated else '')
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title">'
        '<title id="title">Let’s build something sharp. Contact Doan Ngoc Trong.</title>'
        '<defs>'
        '<radialGradient id="fv" cx=".85" cy=".15" r=".65"><stop stop-color="#7c3aed" stop-opacity=".22"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{VIOLET}"/><stop offset="1" stop-color="{CYAN}"/>'
        '</linearGradient>'
        '</defs>'
        f'<style>{css}</style>'
        f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="20" fill="{CANVAS}" stroke="{BORDER_HI}"/>'
        f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="20" fill="url(#fv)"/>'
        f'<rect x="28" y="34" width="18" height="2.5" rx="1.25" fill="url(#accent)"/>'
        f'<text x="56" y="39" class="mono" font-size="11.5" letter-spacing="2" fill="{VIOLET_SOFT}">NEXT CONVERSATION</text>'
        f'<text x="26" y="92" font-size="38" font-weight="800" fill="{TEXT}" letter-spacing="-1.2">Let’s build something sharp.</text>'
        f'<text x="28" y="128" font-size="16.5" fill="{SECONDARY}">High-craft interfaces &amp; grounded AI systems.</text>'
        f'<rect x="28" y="156" width="544" height="48" rx="24" fill="{SURFACE}" stroke="url(#accent)" stroke-width="1.2"/>'
        f'<circle class="{"pulse" if animated else ""}" cx="56" cy="180" r="4" fill="{EMERALD}"/>'
        f'<text x="74" y="185" class="mono" font-size="14" fill="{TEXT}">trong.doanngoc2023@gmail.com</text>'
        f'<text x="546" y="185" text-anchor="end" font-size="17" fill="{CYAN}">↗</text>'
        '</svg>\n'
    )


def build_contact_badges() -> None:
    out = ASSETS / 'badges'
    out.mkdir(parents=True, exist_ok=True)
    specs = [
        ('portfolio', 'Portfolio', VIOLET_SOFT,
         '<circle cx="10" cy="10" r="7.5" fill="none" stroke="currentColor" stroke-width="1.5"/>'
         '<ellipse cx="10" cy="10" rx="3.5" ry="7.5" fill="none" stroke="currentColor" stroke-width="1.3"/>'
         '<path d="M2.8 10h14.4" stroke="currentColor" stroke-width="1.3"/>', 124),
        ('linkedin', 'LinkedIn', CYAN,
         '<rect x="3" y="3" width="14" height="14" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.5"/>'
         '<path d="M6.8 9v4.5M6.8 6.5v.2M10 13.5V9m0 1.4c0-1 .8-1.6 1.7-1.6s1.5.6 1.5 1.8v2.9" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>', 122),
        ('x', '@trongdn2', TEXT,
         '<path d="M3.5 3.5h3l3.3 4.6 3.8-4.6h2.2L11 9.2l5.2 7.3h-3l-3.6-5-4.2 5H3.2l5.2-6.1z" fill="currentColor"/>', 136),
        ('private-nest', 'Private Nest', EMERALD,
         '<path d="M10 3.2 16.5 8.5v7a1.3 1.3 0 0 1-1.3 1.3H4.8a1.3 1.3 0 0 1-1.3-1.3v-7z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/>'
         '<circle cx="10" cy="11.5" r="2.1" fill="currentColor"/>', 148),
        ('email', 'Email', VIOLET_SOFT,
         '<rect x="2.5" y="4.5" width="15" height="11" rx="2" fill="none" stroke="currentColor" stroke-width="1.5"/>'
         '<path d="m3.5 6 6.5 4.8L16.5 6" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/>', 108),
    ]
    for slug, label, col, icon_svg, w in specs:
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="38" viewBox="0 0 {w} 38" role="img" aria-label="{escape(label)}">'
            f'<rect x=".75" y=".75" width="{w-1.5}" height="36.5" rx="11" fill="{BG}" stroke="{BORDER_HI}"/>'
            f'<line x1="16" y1="1.2" x2="{w-16}" y2="1.2" stroke="{col}" stroke-opacity=".45"/>'
            f'<g transform="translate(13,9)" color="{col}">{icon_svg}</g>'
            f'<text x="41" y="23.5" font-family="{SANS}" font-size="13" font-weight="600" fill="{TEXT}">{escape(label)}</text>'
            f'<text x="{w-13}" y="23" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{MUTED}">↗</text>'
            '</svg>\n'
        )
        ET.fromstring(svg)
        (out / f'{slug}.svg').write_text(svg)


def build_store_badges() -> None:
    out = ASSETS / 'stores'
    out.mkdir(parents=True, exist_ok=True)
    apple = '<path d="M12.152 6.896c-.948 0-2.415-1.078-3.96-1.04-2.04.027-3.91 1.183-4.961 3.014-2.117 3.675-.546 9.103 1.519 12.09 1.013 1.454 2.208 3.09 3.792 3.039 1.52-.065 2.09-.987 3.935-.987 1.831 0 2.35.987 3.96.948 1.637-.026 2.676-1.48 3.676-2.948 1.156-1.688 1.636-3.325 1.662-3.415-.039-.013-3.182-1.221-3.22-4.857-.026-3.04 2.48-4.494 2.597-4.559-1.429-2.09-3.623-2.324-4.39-2.376-2-.156-3.675 1.09-4.61 1.09zM15.53 3.83c.843-1.012 1.4-2.427 1.245-3.83-1.207.052-2.662.805-3.532 1.818-.78.896-1.454 2.338-1.273 3.714 1.338.104 2.715-.688 3.559-1.701z"/>'
    play = '<path d="M3.609 1.814 13.792 12 3.61 22.186a.996.996 0 0 1-.61-.92V2.734a1 1 0 0 1 .609-.92zm10.89 10.893 2.302 2.302-10.937 6.333 8.635-8.635zm3.199-3.199 2.807 1.626a1 1 0 0 1 0 1.732l-2.808 1.626L15.206 12l2.492-2.492zM5.864 2.658 16.802 8.99l-2.303 2.303-8.635-8.635z"/>'
    globe = '<circle cx="12" cy="12" r="9.5"/><ellipse cx="12" cy="12" rx="4.2" ry="9.5"/><path d="M2.5 12h19M4.3 6.8h15.4M4.3 17.2h15.4"/>'
    gh = '<path fill-rule="evenodd" d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.53 1.032 1.53 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0 1 12 6.844a9.59 9.59 0 0 1 2.504.337c1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.02 10.02 0 0 0 22 12.017C22 6.484 17.522 2 12 2z"/>'

    items = [
        ('app-store', 'App Store', apple, True, 162, CYAN),
        ('google-play', 'Google Play', play, True, 168, EMERALD),
        ('web-biedu', 'BiEdu Web', globe, False, 162, VIOLET_SOFT),
        ('web-bikids', 'Bikids Web', globe, False, 162, VIOLET_SOFT),
        ('web-private-nest', 'Web App', globe, False, 148, VIOLET_SOFT),
        ('github-repo', 'Source Code', gh, True, 174, CYAN),
    ]
    for slug, label, path_svg, filled, w, col in items:
        style_attr = f'fill="{TEXT}"' if filled else f'fill="none" stroke="{col}" stroke-width="1.6"'
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="44" viewBox="0 0 {w} 44" role="img" aria-label="{escape(label)}">'
            f'<rect x=".75" y=".75" width="{w-1.5}" height="42.5" rx="10" fill="{BG}" stroke="{BORDER_HI}"/>'
            f'<g transform="translate(14,10) scale(.92)" {style_attr}>{path_svg}</g>'
            f'<text x="45" y="27.5" fill="{TEXT}" font-size="14" font-weight="600" font-family="{SANS}">{escape(label)}</text>'
            f'<text x="{w-13}" y="27" text-anchor="end" fill="{MUTED}" font-size="11" font-family="{MONO}">↗</text>'
            '</svg>\n'
        )
        ET.fromstring(svg)
        (out / f'{slug}.svg').write_text(svg)


def write_pair(name: str, fn) -> None:
    for animated, root in [(True, ASSETS), (False, STATIC)]:
        svg = fn(animated)
        ET.fromstring(svg)
        dest = root / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(svg)


if __name__ == '__main__':
    write_pair('header.svg', build_header_desktop)
    write_pair('header-mobile.svg', build_header_mobile)
    write_pair('focus.svg', build_focus_desktop)
    write_pair('focus-mobile.svg', build_focus_mobile)
    write_pair('terminal.svg', build_terminal_desktop)
    write_pair('terminal-mobile.svg', build_terminal_mobile)
    write_pair('divider.svg', build_divider)
    write_pair('footer.svg', build_footer_desktop)
    write_pair('footer-mobile.svg', build_footer_mobile)
    build_contact_badges()
    build_store_badges()
    print('Generated Obsidian Neural artwork, contact badges, and store badges.')
