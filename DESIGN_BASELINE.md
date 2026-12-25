# EthanReedLabs — Design Baseline

This document locks the visual identity, editorial typography, color tokens, and reading UX standards for **EthanReedLabs**, a bilingual (EN / ZH) static engineering publication built with Astro v5.

## 1. Design Research Reference (`ui-ux-pro-max search.py`)

Design system recommendations were queried locally using `ui-ux-pro-max search.py` prior to layout implementation:

```bash
# Design system synthesis (editorial engineering blog, minimal variance, subtle motion, spacious density)
python -B <ui-ux-pro-max>/scripts/search.py "editorial engineering blog minimalist technical reading warm paper" --design-system --project-name "EthanReedLabs" --format markdown --variance 3 --motion 2 --density 3

# Editorial typography pairings
python -B <ui-ux-pro-max>/scripts/search.py "editorial engineering blog technical reading serif sans" --domain typography -n 5

# Accessibility & reading UX guidelines
python -B <ui-ux-pro-max>/scripts/search.py "editorial reading ux accessibility contrast" --domain ux -n 5

# Astro static architecture guidelines
python -B <ui-ux-pro-max>/scripts/search.py "astro static blog performance" --stack astro -n 5
```

### Condensed Key Recommendations & Adaptations

| Dimension | `ui-ux-pro-max` Guidance | EthanReedLabs Adaptation |
| --- | --- | --- |
| **Style & Dials** | Minimalism & Swiss Style; Variance 3/10 (centered, minimal), Motion 2/10 (subtle), Density 3/10 (spacious). | Warm editorial paper surface (`#FAF9F5`) with strict vertical rhythm, crisp hairline borders, and zero visual clutter. |
| **Typography** | Serif display heading + clean sans-serif body + monospace metadata/code (Magazine / Editorial Classic tri-stack). | Replaced external Google Fonts (`Libre Bodoni` / `Public Sans`) with curated **offline-first system stacks** (Georgia / Noto Serif CJK for display headings; system sans + PingFang SC / Microsoft YaHei for body; `ui-monospace` for code) so the site renders instantly with zero third-party network requests. |
| **Accessibility** | >= 4.5:1 normal text contrast, visible keyboard focus indicators (`2px solid`), descriptive image `alt` text, `prefers-reduced-motion` support. | Primary ink exceeds 14:1 contrast; secondary ink exceeds 9:1; muted metadata exceeds 5.5:1 (WCAG AA+); `2px` terracotta focus rings; zero scroll-scrubbing animations. |
| **Iconography & Chrome** | Never use emojis as UI icons; use crisp vector SVGs and pointer cursors on interactive elements. | 100% inline 1.5px stroke SVGs; zero emojis anywhere in `src/` UI chrome. |
| **Astro Architecture** | Keep `.astro` components static with zero framework runtime JS; use Content Collections (`getCollection`); ship minimal progressive-enhancement JS only where needed. | Pure static Astro v5 (`output: 'static'`), Astro Content Layer API (`defineCollection` + `glob`), zero React/Vue runtime, tiny inline scripts only for progress bar, TOC spy, code copy, and lightbox. |

---

## 2. Aesthetic Direction

**Warm Editorial Paper + Seamless Whiteboard Figures**

All 30 bilingual technical diagrams (15 ZH under `/images/posts/` and 15 EN under `/images/posts/en/`) across the 5-part series use a hand-drawn whiteboard style (Style C) rendered on a `#FDFDFB` canvas. Rather than boxing diagrams into harsh white cards on gray backgrounds, the entire reading surface uses an archival warm-paper ground (`#FAF9F5`) paired with `#FDFDFB` figure frames and `#E6E2D8` hairlines so illustrations feel printed directly onto the page.

---

## 3. Locked Design Tokens

### Color Palette

| Token | Hex | Contrast vs `#FAF9F5` | Usage |
| --- | --- | --- | --- |
| `--bg-page` | `#FAF9F5` | — | Primary page ground (warm archival paper) |
| `--bg-surface` | `#FDFDFB` | — | Article cards, Style C figure canvas, TOC containers |
| `--bg-tint` | `#F3F0E8` | — | Code blocks, badges, callouts, hover tints |
| `--ink-primary` | `#1C1917` | > 14:1 (AAA) | Headings, primary body prose, wordmark |
| `--ink-secondary` | `#44403C` | > 9:1 (AAA) | Subtitles, lead excerpts, navigation links |
| `--ink-muted` | `#655F58` | > 5.5:1 (AA+) | Dates, reading time, figure captions, TOC labels |
| `--accent-terracotta` | `#B83B2E` | 5.38:1 (AA+; 5.57:1 vs `#FDFDFB`) | Primary links, reading progress hairline, active TOC indicator, part badges |
| `--accent-teal` | `#0F766E` | 5.20:1 (AA+; 5.37:1 vs `#FDFDFB`) | Secondary technical accents, inline code highlights, copied confirmation state |
| `--border-hairline` | `#E6E2D8` | — | 1px dividers, card outlines, figure frames, table borders |

### Typography Stacks (100% Offline, Zero External CDNs)

- **Display / Editorial Headings (`--font-serif`)**:
  `Georgia, "Iowan Old Style", "Noto Serif CJK SC", "Songti SC", "STSong", "SimSun", serif`
- **Body Prose & UI Chrome (`--font-sans`)**:
  `-apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif`
- **Code & Technical Metadata (`--font-mono`)**:
  `ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace`

### Layout & Rhythm

- **Spacing Scale**: Strict `4px / 8px` rhythm (`4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80px`).
- **Unified Widescreen Container (`--container-max`)**: `min(1360px, 94vw)` shared across header, homepage, article shell, and footer so left alignment stays consistent site-wide (`~1354px` outer / `~1306px` inner at `1440px` desktop; capped at `1360px` on `1680px+` ultrawide screens).
- **Desktop Article Grid (`> 1080px`)**: `grid-template-columns: minmax(0, 1fr) var(--toc-width)` with `--toc-width: 220px` and `gap: var(--space-10)` (`40px`, stepping down to `32px` at `<= 1240px`). This allocates `~1046px` to `.article-main` at `1440px` desktop (`~1052px` at `1680px+`).
- **Full-Width Prose & Technical Alignment (`--prose-max`)**: Locked at `100%` of `.article-main` across `.article-header`, `.article-subtitle`, running prose (`.prose > p`, `ul`, `ol`, `blockquote`, `h2`–`h4`, `hr`), data tables (`.table-scroll` / `table`), Shiki code blocks (`.code-block-wrap` / `pre`), Style C whiteboard figures (`.prose-figure` / `img`), and series navigation (`.series-nav`), so paragraphs flow cleanly to the exact same `~1046px` right edge at `1440px` desktop (`~1052px` at `1680px+`) as surrounding tables, code blocks, and diagrams with zero early-wrap right-edge gap.
- **Desktop Tables & Code Zero-Scroll Policy**:
  - **Tables**: `font-size: 0.875rem`, `10px 12px` cells, `table-layout: auto`, wrappable headers (`white-space: normal; overflow-wrap: break-word`) so all 3-to-7-column comparison and telemetry tables render with zero horizontal scroll at `1440px` desktop while preserving graceful `.table-scroll` horizontal scroll on narrow/mobile viewports (`<= 768px` sets `min-width: 88px` on `th` to prevent column squishing).
  - **Code Blocks**: `font-size: 0.8125rem`, `14px 18px` padding, `tab-size: 4`, fitting ~140 monospace characters per line natively at `1440px`, with `white-space: pre-wrap; word-break: normal; overflow-wrap: break-word` enabled on desktop (`>= 1081px`) so occasional 145–171 char Python lines wrap cleanly at word boundaries (`scrollWidth <= clientWidth`), while narrow/mobile viewports (`<= 1080px`) keep `white-space: pre; overflow-x: auto`.
- **Line Height**: `1.75` for English body prose (`.prose`, `1.0625rem`); `1.84` for Chinese body prose (`html[lang^="zh"] .prose`, `1.03125rem`).
- **Responsive Breakpoints**:
  - Mobile (`390px`): single column (`16px` inline gutter), collapsible `<details>` TOC, horizontally scrollable tables & code blocks inside local wrappers, zero page-level overflow.
  - Tablet (`768px`–`1080px`): single-column article flow with collapsible TOC and full-width figures/tables.
  - Desktop (`1280px`–`1680px+`): `min(1360px, 94vw)` widescreen shell with `minmax(0, 1fr)` technical canvas + sticky `220px` right TOC rail; homepage cards expand Style C thumbnail previews to `clamp(320px, 34%, 440px)` alongside `66ch`-capped summaries.

---

## 4. Non-Negotiable Engineering Guardrails

1. **Zero external font or CDN requests**: No `fonts.googleapis.com`, no third-party analytics, no trackers, no popups, no cookie banners.
2. **Zero emojis in UI chrome**: Every icon (language switch, copy code, check, zoom, chevron, RSS, GitHub, arrow) is an inline 1.5px stroke SVG with `aria-hidden="true"`.
3. **Zero horizontal overflow**: Enforced at `390px` mobile and `1440px` desktop across homepages and long-form articles.
4. **Reduced motion**: `@media (prefers-reduced-motion: reduce)` disables non-essential transitions and smooth scrolling.
5. **Code hygiene**: Zero `@ts-ignore`, zero `eslint-disable`, zero `TODO` / `FIXME` placeholders in production code.
