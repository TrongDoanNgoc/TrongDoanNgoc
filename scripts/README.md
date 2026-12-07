# Profile artwork & telemetry pipeline

This profile uses self-contained SVG artwork rendered in the **Obsidian Neural Studio** aesthetic (`#09090b` canvas, `#0e1017` cards, `#232736` hairline borders, `#a78bfa` violet, `#38bdf8` cyan, and `#34d399` emerald status accents).

Desktop and mobile variants are selected with GitHub-supported `<picture>` elements. Every animated SVG respects `prefers-reduced-motion`, paired with explicit static fallbacks under `assets/static/` generated via `scripts/build-static.py`.

## Generators

- **`python3 scripts/build-artwork.py`**: Generates `header`, `focus` (3-card Bento strip), `terminal` (agent iteration loop), `divider`, and `footer` SVGs (desktop, mobile, and static fallbacks), plus self-contained contact pills in `assets/badges/` and store pills in `assets/stores/`.
- **`python3 scripts/build-work-cards.py`**: Renders selected production apps (`PROJECTS`) and the open-source `nodebase` AI workflow card (`AI_BUILDS`) into `assets/work/` and `assets/static/work/`. Fails fast if description copy or chip rows overflow.
- **`python3 scripts/build-static.py`**: Strips `<style>` animations into `assets/static/` fallbacks for reduced motion.

## Theme tokens

`assets/theme.json` is the single source of truth for all Python generators. When retheming, update `assets/theme.json`, `.github/profile-3d.json`, the snake palette in `.github/workflows/profile-art.yml`, and the palette maps in `scripts/style-widgets.py`.

## Daily GitHub telemetry & extensions

- **`.github/workflows/profile-art.yml`** (01:25 UTC daily): Runs `python3 scripts/update-profile.py` (authenticated `gh api graphql`) to refresh `assets/github/activity*.svg`, `assets/github/languages.svg` (non-fork public source repos), `assets/github/contributions.svg`, and the 4 repository cards (`private-nest-app`, `private-nest-web`, `nodebase`, `portfolio`), plus the pinned `Platane/snk` snake action and `build-static.py`.
- **`.github/workflows/profile-widgets.yml`** (02:45 UTC daily): Refreshes the isometric 3D contribution skyline (`lavender-city*.svg`), Galaga arcade replay (collapsed inside `<details>`), and Lowlighter Metrics (rendered only when non-empty). Runs `scripts/style-widgets.py` and `scripts/render-widgets.py` to update `<!--START_SECTION:extensions-->`.
- Optional Actions repository variables: `PROFILE_BLOG_FEED` (RSS/Atom URL) and `SPOTIFY_WIDGET_URL` (public HTTPS [Spotify Readme](https://github.com/tthn0/Spotify-Readme) root URL; requires Spotify Premium since Feb 2026).
- WakaTime workflow (`<!--START_SECTION:waka-->`) remains independent inside a collapsible `<details>` block.
