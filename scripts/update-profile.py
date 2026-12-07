#!/usr/bin/env python3
"""Render Obsidian Neural GitHub telemetry & repository cards via gh GraphQL API."""
from __future__ import annotations
import json
import subprocess
import textwrap
from datetime import datetime, timezone
from html import escape
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/github'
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
EMERALD = THEME['emerald']
ROSE = THEME['rose']
TEXT = THEME['text']
SECONDARY = THEME['secondary']
MUTED = THEME['muted']

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"

LANG_COLORS = [CYAN, VIOLET, INDIGO, EMERALD, VIOLET_SOFT, ROSE]

REPO_META = {
    'private_nest_app': dict(
        filename='private-nest-app.svg',
        tag='INDIE · MOBILE',
        accent=VIOLET,
        stack='Expo 58 · RN 0.88 · Gemini AI',
        fallback='Private couple & home app with shared memories, funds, mood, trips, Live Activity, Face ID vault, and opt-in Google Gemini suggestions.',
    ),
    'private_nest_web': dict(
        filename='private-nest-web.svg',
        tag='INDIE · WEB',
        accent=EMERALD,
        stack='Next.js 16 · HeroUI v3 · Supabase',
        fallback='Web companion for Private Nest covering accounts, couple invites, and shared photo memories on Next.js 16, React 19, Tailwind v4, and Supabase.',
    ),
    'nodebase': dict(
        filename='nodebase.svg',
        tag='OPEN SOURCE · AI',
        accent=CYAN,
        stack='AI SDK v5 · React Flow · Inngest',
        fallback='Visual node-based multi-model AI workflow builder supporting Anthropic Claude, OpenAI, and Google Gemini with durable background runs.',
    ),
    'portfolio': dict(
        filename='portfolio.svg',
        tag='PORTFOLIO · WEB',
        accent=INDIGO,
        stack='Next.js · TypeScript · UI Craft',
        fallback='Personal portfolio showcasing selected mobile, web, and fintech engineering work deployed at portfolio-dnt.vercel.app.',
    ),
}

QUERY = '''query {
  user(login: "TrongDoanNgoc") {
    contributionsCollection { contributionCalendar {
      totalContributions weeks { contributionDays { contributionCount contributionLevel date } }
    } }
    repositories(first: 1, privacy: PUBLIC, ownerAffiliations: OWNER) { totalCount }
    sourceRepos: repositories(first: 100, privacy: PUBLIC, isFork: false, ownerAffiliations: OWNER) {
      totalCount
      nodes {
        languages(first: 8, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
    followers { totalCount }
  }
  private_nest_app: repository(owner: "TrongDoanNgoc", name: "private-nest-app") {
    name description stargazerCount forkCount pushedAt primaryLanguage { name }
  }
  private_nest_web: repository(owner: "TrongDoanNgoc", name: "private-nest-web") {
    name description stargazerCount forkCount pushedAt primaryLanguage { name }
  }
  nodebase: repository(owner: "TrongDoanNgoc", name: "nodebase") {
    name description stargazerCount forkCount pushedAt primaryLanguage { name }
  }
  portfolio: repository(owner: "TrongDoanNgoc", name: "portfolio-dnt") {
    name description stargazerCount forkCount pushedAt primaryLanguage { name }
  }
}'''


def wrap_svg(w: int, h: int, title: str, body: str, extra_defs: str = '', accent: str = CYAN) -> str:
    svg_str = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title">'
        f'<title id="title">{escape(title)}</title>'
        f'<style>text{{font-family:{SANS}}}.mono{{font-family:{MONO}}}'
        '.trace{stroke-dasharray:2000;animation:draw 7s ease-in-out infinite}'
        '.pulse{animation:pulse 2.6s ease-in-out infinite}'
        '@keyframes draw{0%{stroke-dashoffset:2000}60%,100%{stroke-dashoffset:0}}'
        '@keyframes pulse{0%,100%{opacity:.4}50%{opacity:1}}'
        '@media(prefers-reduced-motion:reduce){*{animation:none!important}.trace{stroke-dasharray:none;stroke-dashoffset:0}}</style>'
        '<defs>'
        f'<linearGradient id="gradient" x1="0" x2="1"><stop stop-color="{VIOLET}"/><stop offset=".5" stop-color="{INDIGO}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>'
        f'<linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity=".22"/><stop offset=".6" stop-color="{VIOLET}" stop-opacity=".08"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>'
        f'<clipPath id="clip"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18"/></clipPath>'
        f'{extra_defs}'
        '</defs>'
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="{BG}" stroke="{BORDER}"/>'
        f'<g clip-path="url(#clip)">{body}</g>'
        f'<line x1="52" y1="1.5" x2="{w-52}" y2="1.5" stroke="{accent}" stroke-opacity=".4"/>'
        '</svg>\n'
    )
    ET.fromstring(svg_str)
    return svg_str


def t(x: float, y: float, value: object, size: float = 15, color: str | None = None, extra: str = '') -> str:
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color or TEXT}" {extra}>{escape(str(value))}</text>'


def smooth_path(pts: list[tuple[float, float]]) -> str:
    if len(pts) < 2:
        return ''
    parts = [f'M{pts[0][0]:.1f},{pts[0][1]:.1f}']
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        mx = (x0 + x1) / 2
        parts.append(f'C{mx:.1f},{y0:.1f} {mx:.1f},{y1:.1f} {x1:.1f},{y1:.1f}')
    return ' '.join(parts)


def render(data: dict) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    user = data['user']
    calendar = user['contributionsCollection']['contributionCalendar']
    weeks = calendar['weeks']
    days = [d for week in weeks for d in week['contributionDays']]
    date_range = f"{days[0]['date']} — {days[-1]['date']}"
    weekly = [sum(d['contributionCount'] for d in week['contributionDays']) for week in weeks]
    peak = max(weekly) or 1
    active_days = sum(d['contributionCount'] > 0 for d in days)
    total_contribs = calendar['totalContributions']
    public_repos = user['repositories']['totalCount']
    source_count = user['sourceRepos']['totalCount']

    # 1. Desktop activity card (1000x344)
    kpis = [
        (f'{total_contribs:,}', 'Contributions (12m)', CYAN),
        (f'{active_days:,}', 'Active build days', VIOLET),
        (f'{public_repos:,}', f'Public repos ({source_count} source)', EMERALD),
    ]
    body = [
        f'<circle class="pulse" cx="34" cy="34" r="3.5" fill="{EMERALD}"/>',
        t(46, 38, 'TELEMETRY // GITHUB BUILD LOG', 11.5, SECONDARY, 'class="mono" letter-spacing="1.4"'),
        t(968, 38, date_range, 11, MUTED, 'class="mono" text-anchor="end"'),
        f'<line x1="30" y1="54" x2="970" y2="54" stroke="{GRID}"/>',
    ]
    kw, kgap = 300, 20
    for i, (val, label, col) in enumerate(kpis):
        kx = 30 + i * (kw + kgap)
        body.append(
            f'<rect x="{kx}" y="70" width="{kw}" height="92" rx="12" fill="{CANVAS}" stroke="{BORDER}"/>'
            f'<line x1="{kx+18}" y1="70.5" x2="{kx+kw-18}" y2="70.5" stroke="{col}" stroke-opacity=".45"/>'
            + t(kx + 20, 118, val, 36, TEXT, 'font-weight="800" letter-spacing="-1"')
            + f'<circle cx="{kx+24}" cy="141" r="2.8" fill="{col}"/>'
            + t(kx + 34, 145, label, 12.5, SECONDARY)
        )
    # Graph panel
    gx, gy, gw, gh = 30, 180, 940, 116
    body.append(f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="12" fill="{CANVAS}" stroke="{BORDER}"/>')
    for s in range(1, 4):
        ly = gy + 22 + s * (gh - 36) / 3
        body.append(f'<line x1="{gx+14}" y1="{ly:.1f}" x2="{gx+gw-14}" y2="{ly:.1f}" stroke="{GRID}" stroke-dasharray="2 6"/>')
    body.append(t(gx + 16, gy + 20, f'WEEKLY CADENCE  ·  PEAK {peak:,} COMMITS/WK', 9.5, MUTED, 'class="mono" letter-spacing="1"'))
    pts = [
        (gx + 18 + i * (gw - 36) / max(1, len(weekly) - 1), gy + gh - 14 - v / peak * (gh - 48))
        for i, v in enumerate(weekly)
    ]
    curve = smooth_path(pts)
    area = f'{curve} L{pts[-1][0]:.1f},{gy+gh-14:.1f} L{pts[0][0]:.1f},{gy+gh-14:.1f} Z'
    body.append(f'<path d="{area}" fill="url(#areaGrad)"/>')
    body.append(f'<path class="trace" d="{curve}" stroke="url(#gradient)" stroke-width="2.4" fill="none" stroke-linecap="round"/>')
    ex, ey = pts[-1]
    body.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="6" fill="{CYAN}" fill-opacity=".2"/>')
    body.append(f'<circle class="pulse" cx="{ex:.1f}" cy="{ey:.1f}" r="3.2" fill="{CYAN}"/>')
    body.append(t(30, 323, 'Daily refresh via GitHub Actions · GraphQL telemetry', 10.5, MUTED, 'class="mono"'))
    body.append(t(970, 323, f'Updated {datetime.now(timezone.utc):%Y-%m-%d} UTC', 10.5, MUTED, 'class="mono" text-anchor="end"'))
    (OUT / 'activity.svg').write_text(wrap_svg(1000, 344, f'GitHub activity: {total_contribs:,} contributions ({date_range})', ''.join(body)))

    # 2. Mobile activity card (560x284)
    mbody = [
        f'<circle class="pulse" cx="28" cy="30" r="3.5" fill="{EMERALD}"/>',
        t(40, 34, 'GITHUB BUILD LOG', 12, SECONDARY, 'class="mono" letter-spacing="1.4"'),
        t(532, 34, date_range, 10.5, MUTED, 'class="mono" text-anchor="end"'),
        f'<line x1="24" y1="48" x2="536" y2="48" stroke="{GRID}"/>',
    ]
    for i, (val, label, col) in enumerate(kpis):
        ry = 62 + i * 64
        mbody.append(
            f'<rect x="24" y="{ry}" width="512" height="54" rx="12" fill="{CANVAS}" stroke="{BORDER}"/>'
            f'<circle cx="42" cy="{ry+27}" r="3.2" fill="{col}"/>'
            + t(56, ry + 35, val, 26, TEXT, 'font-weight="800" letter-spacing="-0.6"')
            + t(516, ry + 32, label, 13.5, SECONDARY, 'text-anchor="end"')
        )
    mbody.append(t(24, 266, f'Peak {peak:,}/wk · Updated {datetime.now(timezone.utc):%Y-%m-%d} UTC', 10.5, MUTED, 'class="mono"'))
    (OUT / 'activity-mobile.svg').write_text(wrap_svg(560, 284, f'GitHub activity summary ({date_range})', ''.join(mbody)))

    # 3. Native Language Composition card (1000x136) — replaces empty metrics.svg
    totals: dict[str, int] = {}
    for repo in user['sourceRepos']['nodes'] or []:
        for edge in (repo.get('languages') or {}).get('edges') or []:
            name = edge['node']['name']
            totals[name] = totals.get(name, 0) + edge['size']
    ranked = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
    total_bytes = sum(totals.values()) or 1
    top = ranked[:6]
    lbody = [
        t(30, 35, 'SOURCE REPOSITORY LANGUAGES', 11.5, SECONDARY, 'class="mono" letter-spacing="1.4"'),
        t(970, 35, f'{source_count} non-fork public repos', 10.5, MUTED, 'class="mono" text-anchor="end"'),
        f'<clipPath id="barClip"><rect x="30" y="54" width="940" height="14" rx="7"/></clipPath>',
        f'<rect x="30" y="54" width="940" height="14" rx="7" fill="{CANVAS}" stroke="{BORDER}"/>',
        '<g clip-path="url(#barClip)">',
    ]
    bx = 30.0
    gap = 1.5
    usable = 940.0 - gap * max(0, len(top) - 1)
    top_sum = sum(v for _, v in top) or 1
    for i, (name, sz) in enumerate(top):
        seg_w = (970.0 - bx) if i == len(top) - 1 else max(4.0, usable * sz / top_sum)
        col = LANG_COLORS[i % len(LANG_COLORS)]
        lbody.append(f'<rect x="{bx:.1f}" y="54" width="{max(2.0, seg_w):.1f}" height="14" fill="{col}"/>')
        bx += seg_w + gap
    lbody.append('</g>')
    # Evenly spaced legend row using native tspan spacing
    col_w = 940.0 / max(1, len(top))
    for i, (name, sz) in enumerate(top):
        pct = sz / total_bytes * 100
        col = LANG_COLORS[i % len(LANG_COLORS)]
        lx = 30.0 + i * col_w
        lbody.append(f'<circle cx="{lx+5:.1f}" cy="97" r="4" fill="{col}"/>')
        lbody.append(
            f'<text x="{lx+15:.1f}" y="101" font-size="12.5" font-weight="600" fill="{TEXT}">'
            f'{escape(name)}<tspan dx="7" class="mono" font-size="11" font-weight="400" fill="{MUTED}">{pct:.1f}%</tspan></text>'
        )
    lbody.append(t(30, 124, 'Public source repositories only · private enterprise work (Flutter, Dart, RN) excluded', 10, MUTED, 'class="mono"'))
    (OUT / 'languages.svg').write_text(wrap_svg(1000, 138, 'Public source repository language breakdown.', ''.join(lbody), accent=VIOLET))

    # 4. Contribution heatmap (1000x236)
    palette = THEME['contributions']
    levels = ['NONE', 'FIRST_QUARTILE', 'SECOND_QUARTILE', 'THIRD_QUARTILE', 'FOURTH_QUARTILE']
    heat = [
        t(32, 36, 'CONTRIBUTION MATRIX // 52 WEEKS', 11.5, SECONDARY, 'class="mono" letter-spacing="1.4"'),
        t(968, 36, f'{total_contribs:,} total', 11, CYAN, 'class="mono" text-anchor="end"'),
    ]
    for col_idx, week in enumerate(weeks):
        for day in week['contributionDays']:
            row = (datetime.fromisoformat(day['date']).weekday() + 1) % 7
            color = palette[levels.index(day['contributionLevel'])]
            heat.append(
                f'<rect x="{32+col_idx*17.6:.1f}" y="{58+row*18}" width="13" height="13" rx="3" fill="{color}">'
                f'<title>{day["date"]}: {day["contributionCount"]} contributions</title></rect>'
            )
    heat.append(t(32, 211, date_range, 11, MUTED, 'class="mono"'))
    heat.append(t(840, 210, 'Less', 10, MUTED, 'class="mono" text-anchor="end"'))
    for i, color in enumerate(palette):
        heat.append(f'<rect x="{848+i*18}" y="199" width="12" height="12" rx="3" fill="{color}"/>')
    heat.append(t(946, 210, 'More', 10, MUTED, 'class="mono"'))
    (OUT / 'contributions.svg').write_text(wrap_svg(1000, 234, f'Contribution calendar ({date_range})', ''.join(heat)))

    # 5. Four featured repository cards (500x196)
    for key, meta in REPO_META.items():
        repo = data.get(key)
        if not repo:
            continue
        acc = meta['accent']
        desc = (repo.get('description') or '').strip() or meta['fallback']
        lines = textwrap.wrap(desc, width=54)
        lang = (repo.get('primaryLanguage') or {}).get('name', 'TypeScript')
        pushed = (repo.get('pushedAt') or '')[:7]
        stars = repo.get('stargazerCount', 0)
        forks = repo.get('forkCount', 0)
        stats_parts = [lang]
        if pushed:
            stats_parts.append(f'updated {pushed}')
        if stars > 0:
            stats_parts.append(f'★ {stars}')
        if forks > 0:
            stats_parts.append(f'⑂ {forks}')
        rbody = [
            f'<rect x="24" y="22" width="{len(meta["tag"])*6.8+20:.0f}" height="21" rx="10.5" fill="{acc}" fill-opacity=".12" stroke="{acc}" stroke-opacity=".45"/>',
            t(34, 36, meta['tag'], 9, acc, 'class="mono" font-weight="bold" letter-spacing="0.8"'),
            t(476, 37, '↗', 15, MUTED, 'text-anchor="end"'),
            t(24, 72, repo['name'], 22, TEXT, 'font-weight="800" letter-spacing="-0.5"'),
        ]
        for i, line in enumerate(lines[:3]):
            if i == 2 and len(lines) > 3:
                line = line.rstrip('., ') + '…'
            rbody.append(t(24, 100 + i * 20, line, 13.5, SECONDARY))
        rbody.extend([
            f'<line x1="24" y1="158" x2="476" y2="158" stroke="{GRID}"/>',
            f'<circle cx="29" cy="177" r="3.2" fill="{acc}"/>',
            t(39, 181, '  ·  '.join(stats_parts), 11, SECONDARY, 'class="mono"'),
            t(476, 181, meta['stack'], 10, MUTED, 'class="mono" text-anchor="end"'),
        ])
        (OUT / meta['filename']).write_text(
            wrap_svg(500, 198, f'{repo["name"]} GitHub repository', ''.join(rbody), accent=acc)
        )


if __name__ == '__main__':
    result = subprocess.run(
        ['gh', 'api', 'graphql', '-f', f'query={QUERY}'],
        check=True,
        capture_output=True,
        text=True,
        timeout=60,
    )
    payload = json.loads(result.stdout)
    if payload.get('errors'):
        raise SystemExit('GitHub returned GraphQL errors; existing assets retained.')
    render(payload['data'])
    print('Updated GitHub telemetry, languages, heatmap, and 4 repo cards.')
