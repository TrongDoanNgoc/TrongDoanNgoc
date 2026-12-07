"""Create static SVG fallbacks selected by README picture media queries."""
from __future__ import annotations
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"

SOURCES = [
    'header.svg',
    'header-mobile.svg',
    'focus.svg',
    'focus-mobile.svg',
    'footer.svg',
    'footer-mobile.svg',
    'terminal.svg',
    'terminal-mobile.svg',
    'divider.svg',
    'github/activity.svg',
    'github/activity-mobile.svg',
    'github/languages.svg',
]

BASE_CSS = (
    f'text{{font-family:{SANS}}}'
    f'.mono{{font-family:{MONO}}}'
    '.title-grad{fill:url(#titleGrad)}'
    '.gradient-title{fill:url(#titleGrad)}'
    '.scan,.beam,.shoot{display:none}'
    '.wire-flow{stroke-dasharray:14 140;stroke-opacity:.45}'
    '.loop{stroke-dasharray:18 240;stroke-opacity:.45}'
)

for name in SOURCES:
    src = ROOT / 'assets' / name
    if not src.is_file():
        continue
    tree = ET.parse(src)
    root = tree.getroot()
    for parent in root.iter():
        for child in list(parent):
            if child.tag == f'{{{NS}}}style':
                parent.remove(child)
    style = ET.SubElement(root, f'{{{NS}}}style')
    style.text = BASE_CSS + (f'text{{font-family:{MONO}}}' if name.startswith('terminal') else '')
    dest = ROOT / 'assets/static' / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    tree.write(dest, encoding='unicode')
