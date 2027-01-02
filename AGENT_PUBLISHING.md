# EthanReedLabs Agent Publishing Handbook

This handbook defines the deterministic publishing workflow for AI agents adding or updating bilingual engineering articles in the `EthanReedLabs` static Astro blog.

## 1. Content Layout & Frontmatter Contract

Every article is published as a synchronized bilingual pair under `src/content/posts/`:

- English: `src/content/posts/en/<slug>.md`
- Chinese: `src/content/posts/zh/<slug>.md`

Required YAML frontmatter fields (validated by Astro's Zod schema and `scripts/verify_blog.py`):

```yaml
---
title: "Concise Plain-Text Title (No Backticks)"
subtitle: "Editorial subtitle displayed under the article heading"
description: "Concise plain-text meta/OG summary (<= 180 characters)"
lang: "en" # "en" or "zh", must match parent directory
slug: "my-post-slug" # lowercase [a-z0-9-]+, must match filename stem
translationKey: "my-post-key" # shared 1:1 key pairing EN and ZH posts
pubDate: 2026-12-25 # YYYY-MM-DD
series: "Optional Series Name"
seriesOrder: 1 # optional positive integer
tags:
  - "systems"
  - "architecture"
author: "EthanReedLabs"
readingTimeMinutes: 8
draft: false
heroImage: "/images/posts/my-post-fig1-styleC.png"
---
```

Body rules:

- Do **not** include a leading `# H1` heading in the Markdown body; the Astro layout renders `frontmatter.title` as the single semantic `<h1>`.
- Start body sections at `##`.
- All cross-article links must use root-relative Astro routes (`/en/posts/<slug>/` or `/zh/posts/<slug>/`), never raw `.md` filenames.
- All post figures must live under `public/images/posts/` and be referenced as `/images/posts/<filename>.png`.

## 2. Scaffolding a New Bilingual Post

Always run Python with `-B` so no `.pyc` bytecode is emitted in the repository:

```bash
python -B scripts/new_post.py \
  --slug deterministic-cache-bounds \
  --translation-key deterministic-cache-bounds \
  --title-en "Deterministic Prefix Cache Bounds" \
  --title-zh "确定性前缀缓存边界" \
  --description-en "Measuring KV-cache fracture cost and freezing session prefixes in production." \
  --description-zh "量化生产环境中前缀缓存断裂成本并冻结会话前缀。" \
  --tags "kv-cache,architecture" \
  --date 2026-12-25
```

- Pass `--dry-run` first to preview output paths and YAML frontmatter.
- Existing files are never overwritten unless `--force` is explicitly provided.
- For a single-language draft, pass `--lang en` (or `zh`) together with `--draft`; non-draft posts must always have a 1:1 EN/ZH pair before release.

## 3. Syncing Curated Series Content

When refreshing the curated 11-part series from an external read-only source directory:

```bash
python -B scripts/sync_from_suldedocs.py --source-dir "<PATH_TO_SOURCE_DOCS>" --dry-run
python -B scripts/sync_from_suldedocs.py --source-dir "<PATH_TO_SOURCE_DOCS>"
```

Alternatively, export `SULDE_DOCS_DIR` and omit `--source-dir`.

Guarantees:

- Strictly read-only on the source directory; strictly whitelist-only (22 curated bilingual articles, 15 bilingual-split v24 Style C PNG pairs, 2 shared v26 Style C PNGs, 2 shared v27 Style C PNGs, 2 shared v28 Style C PNGs, 2 shared v29 Style C PNGs, 2 shared v30 Style C PNGs, and 2 shared v31 Style C PNGs).
- Strips leading `# H1` and extracts subtitle/description (`<= 180` chars), computes reading time (`~230` WPM EN / `~420` CJK chars/min ZH), rewrites relative figure links to `/images/posts/...`, and normalizes cross-article links.
- 100% idempotent: running twice produces zero byte changes on the second pass.

## 4. Style C Figure Conventions

- Canvas background: warm paper `#FDFDFB` so diagrams sit seamlessly on the `#FAF9F5` editorial page without harsh boxes.
- Naming pattern: `public/images/posts/<prefix>-fig<N>-<topic>-styleC.png`.
- Format: valid non-empty PNG (`\x89PNG` header), crisp high-DPI (`@2x`) lettering legible inside both inline `66-70ch` frames and the full-screen lightbox.
- Always provide descriptive Markdown alt text (`![Descriptive caption](/images/posts/...)`) because the lightbox reuses it as the figure caption.

## 5. Mandatory Pre-Publish Verification Gate

Run all four gates before committing or publishing:

```bash
# 1. Source redaction, bilingual symmetry, link/image integrity, and repo hygiene
python -B scripts/verify_blog.py

# 2. Production static build
npm run build

# 3. Built dist/ completeness, canonical/hreflang, image integrity, zero external fonts
python -B scripts/verify_blog.py --check-dist

# 4. Headless browser @2x screenshots + real DOM interaction tests
python -B scripts/playwright_verify.py
```

Every command must exit `0`.

## 6. Redaction & Hygiene Redlines

Never commit any of the following anywhere in the repository:

- **Personal PII**: phone numbers, government ID numbers, or personal email addresses (use only `example.com` / `example.org` / `noreply` placeholders when documenting configs).
- **Secrets & credentials**: API keys, personal access tokens, private key blocks, bearer tokens, or database DSNs with passwords.
- **Raw IPv4 addresses**: neither RFC 1918 private LAN addresses nor public server IPs (use only `127.0.0.1`, `0.0.0.0`, or RFC 5737 documentation ranges `192.0.2.x` / `198.51.100.x` / `203.0.113.x` when examples require an IP).
- **Local filesystem paths**: never hardcode local user home directories or machine-specific drive paths in scripts, docs, or frontmatter.
- **Internal drafts & legacy assets**: never include internal `00-*` planning/index drafts, legacy draft asset directories, Style B figures, or internal publishing runbooks.
- **Repo clutter**: zero `.pyc` files, zero emojis in UI components/layouts/pages, and zero lint-bypass or unfinished placeholder markers in `src/` or `scripts/`.
