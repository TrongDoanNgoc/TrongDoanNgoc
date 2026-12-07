"""Publish only available, non-empty widget assets and configured personal feeds."""
from __future__ import annotations
import os
from html import escape
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]
START = '<!--START_SECTION:extensions-->'
END = '<!--END_SECTION:extensions-->'


def has_real_metrics(path: Path) -> bool:
    if not path.is_file():
        return False
    text = path.read_text(errors='ignore')
    return '0 Languages' not in text and 'No recent contributions matching filters found' not in text


def section(root: Path, feed_url: str = '', spotify_url: str = '') -> str:
    blocks = []

    def exists(name: str) -> bool:
        return (root / 'assets/widgets' / name).is_file()

    if exists('lavender-city.svg') and exists('lavender-city-static.svg'):
        blocks.append('''### 3D contribution topology

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/widgets/lavender-city-static.svg" />
  <img src="assets/widgets/lavender-city.svg" width="100%" alt="An isometric 3D contribution skyline rendered from my GitHub activity calendar in the Obsidian Neural palette." />
</picture>

<sub>Rendered daily with <a href="https://github.com/yoshi389111/github-profile-3d-contrib">GitHub Profile 3D Contrib</a>.</sub>''')

    if has_real_metrics(root / 'assets/widgets/metrics.svg'):
        blocks.append('''### Extended GitHub metrics

<img src="assets/widgets/metrics.svg" width="100%" alt="GitHub Metrics: most-used languages and notable public contributions." />

<sub>Generated with <a href="https://github.com/lowlighter/metrics">Metrics</a>.</sub>''')

    if exists('galaga.svg'):
        blocks.append('''<details>
<summary><b>Arcade replay / Galaga contribution game</b></summary>

<br />

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/github/contributions.svg" />
  <img src="assets/widgets/galaga.svg" width="100%" alt="A Galaga-style spaceship turns my real GitHub contributions into an animated arcade replay." />
</picture>

<sub>Powered by <a href="https://github.com/abozanona/pacman-contribution-graph">Arcade Contribution Graph</a>.</sub>

</details>''')

    posts = root / 'assets/feeds/posts.md'
    if feed_url and posts.exists():
        content = posts.read_text()
        content = content.split('<!-- BLOG-POST-LIST:START -->')[-1].split('<!-- BLOG-POST-LIST:END -->')[0].strip()
        if content:
            blocks.append('## `08` · Field notes\n\nLatest writing and demos.\n\n' + content)

    if spotify_url:
        parts = urlsplit(spotify_url)
        if parts.scheme != 'https' or not parts.hostname or parts.username or parts.password:
            raise ValueError('SPOTIFY_WIDGET_URL must be a public HTTPS widget URL without credentials.')
        query = dict(parse_qsl(parts.query))
        query.update(theme='dark', spin='true', eq_color='a78bfa')
        url = escape(urlunsplit(parts._replace(query=urlencode(query))))
        static = dict(query)
        static['spin'] = 'false'
        reduced = escape(urlunsplit(parts._replace(query=urlencode(static))))
        blocks.append(f'''## `09` · After hours

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="{reduced}" />
  <img src="{url}" width="480" alt="Spotify listening card showing the currently or most recently played track." />
</picture>

<sub>Powered by <a href="https://github.com/tthn0/Spotify-Readme">Spotify Readme</a>.</sub>''')

    return '\n\n'.join(blocks)


if __name__ == '__main__':
    path = ROOT / 'README.md'
    readme = path.read_text()
    if readme.count(START) != 1 or readme.count(END) != 1:
        raise ValueError('README widget markers must occur exactly once.')
    body = section(ROOT, os.getenv('PROFILE_BLOG_FEED', ''), os.getenv('SPOTIFY_WIDGET_URL', ''))
    begin = readme.index(START) + len(START)
    end = readme.index(END)
    path.write_text(readme[:begin] + '\n\n' + body + '\n\n' + readme[end:])
    print('Updated README extensions block.')
