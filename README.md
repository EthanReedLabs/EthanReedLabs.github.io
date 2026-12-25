# EthanReedLabs

Bilingual (English / Simplified Chinese) static engineering publication built with **Astro v5**, focused on AI agent architecture, deterministic operational governance, and long-form technical essays.

## Highlights

- **Pure Static & Zero Trackers**: Compiled to static HTML/CSS/JS with offline-first system typography and zero external font CDNs.
- **Native EN / ZH Bilingual Routing**:
  - `/` and `/en/` — English index
  - `/zh/` — Chinese index
  - `/en/posts/<slug>/` & `/zh/posts/<slug>/` — Paired articles linked via `translationKey` and `hreflang` alternates
  - `/rss-en.xml`, `/rss-zh.xml`, `/sitemap-index.xml` — Bilingual RSS feeds and sitemap
- **Editorial Reading Experience**:
  - Warm archival paper palette (`#FAF9F5` / `#FDFDFB`) matched to hand-drawn whiteboard diagrams
  - Reading progress hairline bar, sticky desktop TOC, collapsible mobile TOC
  - Shiki syntax-highlighted code blocks with one-click copy
  - Zero-dependency `@2x` diagram lightbox (`Escape`, backdrop, or close button)
  - Series navigation across multi-part deep dives

## Quick Start

```bash
# Install dependencies
npm ci

# Start local dev server
npm run dev

# Type-check Astro & content schemas
npm run check

# Verify content hygiene & links
python3 -B scripts/verify_blog.py

# Build static output to dist/
npm run build

# Verify compiled dist/ artifacts
python3 -B scripts/verify_blog.py --check-dist
```

## Documentation

- [DESIGN_BASELINE.md](DESIGN_BASELINE.md) — Visual tokens, typography stacks, and reading UX rules
- [AGENT_PUBLISHING.md](AGENT_PUBLISHING.md) — Publishing workflow, frontmatter schema, and redaction guardrails
- [DEPLOY_MIGRATION.md](DEPLOY_MIGRATION.md) — Portable deployment for GitHub Pages, Cloudflare Pages, Vercel, Netlify, and Nginx/Caddy
