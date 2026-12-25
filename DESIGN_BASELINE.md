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

All 15 technical diagrams across the 5-part series use a hand-drawn whiteboard style (Style C) rendered on a `#FDFDFB` canvas. Rather than boxing diagrams into harsh white cards on gray backgrounds, the entire reading surface uses an archival warm-paper ground (`#FAF9F5`) paired with `#FDFDFB` figure frames and `#E6E2D8` hairlines so illustrations feel printed directly onto the page.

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

- **Spacing Scale**: Strict `4px / 8px` rhythm (`4, 8, 12, 16, 24, 32, 48, 64, 80px`).
- **Prose Measure**: `66ch` to `70ch` (locked at `68ch` max-width for optimal EN & ZH readability).
- **Line Height**: `1.72` for English body prose; `1.82` for Chinese body prose (`:lang(zh-CN)`).
- **Responsive Breakpoints**:
  - Mobile: `390px` (single column, collapsible `<details>` TOC, horizontally scrollable tables & code blocks, zero page-level overflow).
  - Tablet: `768px` (relaxed gutters, two-column metadata).
  - Desktop: `1120px`–`1440px` (centered `1120px` container, `68ch` prose column + sticky `240px` right TOC rail).

---

## 4. Non-Negotiable Engineering Guardrails

1. **Zero external font or CDN requests**: No `fonts.googleapis.com`, no third-party analytics, no trackers, no popups, no cookie banners.
2. **Zero emojis in UI chrome**: Every icon (language switch, copy code, check, zoom, chevron, RSS, arrow) is an inline 1.5px stroke SVG with `aria-hidden="true"`.
3. **Zero horizontal overflow**: Enforced at `390px` mobile and `1440px` desktop across homepages and long-form articles.
4. **Reduced motion**: `@media (prefers-reduced-motion: reduce)` disables non-essential transitions and smooth scrolling.
5. **Code hygiene**: Zero `@ts-ignore`, zero `eslint-disable`, zero `TODO` / `FIXME` placeholders in production code.
