# Deployment & Migration Guide

**EthanReedLabs** is compiled to 100% static HTML, CSS, JavaScript, XML, and PNG assets in `dist/`. No server runtime, database, or external font CDN is required. Moving between hosting providers requires changing a single environment variable: `SITE_URL` (and optionally `BASE_PATH` if hosted under a subdirectory).

## Build Environment Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `SITE_URL` | `https://ethanreedlabs.github.io` | Canonical domain used for `<link rel="canonical">`, `hreflang`, Open Graph URLs, RSS feeds, and `sitemap-index.xml`. |
| `BASE_PATH` | `/` | Root URL prefix. Keep `/` for root domains or set `/blog/` for subpath hosting. |

## Build & Verification Commands

```bash
npm ci
python3 -B scripts/verify_blog.py
SITE_URL="https://example.com" npm run build
python3 -B scripts/verify_blog.py --check-dist
```

---

## Target 1: GitHub Pages (Default)

Deployment is automated via [`.github/workflows/deploy.yml`](.github/workflows/deploy.yml):

1. Push to `main` (or trigger `workflow_dispatch`).
2. In repository **Settings -> Pages**, set **Source** to **GitHub Actions**.
3. If attaching a custom domain later, add a `public/CNAME` file and update `SITE_URL` in `.github/workflows/deploy.yml`.

---

## Target 2: Cloudflare Pages

1. Connect the Git repository in Cloudflare Pages.
2. Configure build settings:
   - **Build command**: `npm run build`
   - **Build output directory**: `dist`
   - **Environment variables**: `NODE_VERSION=22`, `SITE_URL=https://example.com`
3. No `_redirects` file is needed because Astro emits clean directory `index.html` files with `trailingSlash: 'always'`.

---

## Target 3: Vercel or Netlify

### Vercel
- **Framework Preset**: Astro
- **Build Command**: `npm run build`
- **Output Directory**: `dist`
- **Environment Variable**: `SITE_URL=https://example.com`

### Netlify
- **Build Command**: `npm run build`
- **Publish Directory**: `dist`
- **Environment Variable**: `SITE_URL=https://example.com`

---

## Target 4: Self-Hosted Nginx or Caddy

Copy the compiled `dist/` directory to `/var/www/ethanreedlabs/` and serve static files directly.

### Sample Nginx Configuration

```nginx
server {
    listen 80;
    listen [::]:80;
    server_name example.com;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name example.com;

    root /var/www/ethanreedlabs;
    index index.html;

    # Immutable cache for hashed Astro assets and diagram PNGs
    location ~* ^/(_astro|images/posts)/ {
        expires 30d;
        add_header Cache-Control "public, max-age=2592000, immutable";
        try_files $uri =404;
    }

    # Short cache for HTML pages, RSS, and sitemap
    location / {
        add_header Cache-Control "public, max-age=300";
        try_files $uri $uri/ =404;
    }

    # Basic security headers
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
}
```

### Sample Caddy Configuration

```caddyfile
example.com {
    root * /var/www/ethanreedlabs
    encode zstd gzip
    file_server
}
```
