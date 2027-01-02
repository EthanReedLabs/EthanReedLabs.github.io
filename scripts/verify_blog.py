#!/usr/bin/env python3
"""Deterministic pre-publish and post-build verification gate for EthanReedLabs blog."""

import sys

sys.dont_write_bytecode = True

import argparse
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

EXCLUDED_DIRS = frozenset({".git", "node_modules", "dist", ".astro", ".harness-traces"})
TEXT_EXTENSIONS = frozenset(
    {
        ".md",
        ".mdx",
        ".astro",
        ".ts",
        ".tsx",
        ".js",
        ".mjs",
        ".cjs",
        ".css",
        ".json",
        ".yaml",
        ".yml",
        ".py",
        ".txt",
        ".html",
        ".xml",
        ".svg",
        ".sh",
    }
)
REQUIRED_FRONTMATTER_KEYS = (
    "title",
    "description",
    "lang",
    "slug",
    "translationKey",
    "pubDate",
    "author",
)

EXPECTED_STYLE_C_IMAGES: Tuple[str, ...] = (
    "p01-fig1-before-after-3plane-styleC.png",
    "p01-fig2-kv-cache-avalanche-styleC.png",
    "p01-fig3-decision-cheatsheet-styleC.png",
    "p02-fig1-fts5-latency-architecture-styleC.png",
    "p02-fig2-minmax-ood-trap-styleC.png",
    "p02-fig3-windows-ntfs-pitfalls-styleC.png",
    "p03-fig1-v13-governance-layers-styleC.png",
    "p03-fig2-pareto-antiregression-loop-styleC.png",
    "p03-fig3-trihost-dispatch-and-v0136-seal-styleC.png",
    "p04-fig1-soul-microkernel-role-matrix-styleC.png",
    "p04-fig2-gate2-blind-audit-firewall-styleC.png",
    "p04-fig3-advisory-lock-and-phase-telemetry-styleC.png",
    "p05-fig1-antiburn-defense-pipeline-styleC.png",
    "p05-fig2-watermark-rotation-and-card-trap-styleC.png",
    "p05-fig3-five-part-adoption-checklist-styleC.png",
)
EXPECTED_STYLE_C_IMAGE_SET = frozenset(EXPECTED_STYLE_C_IMAGES)

EXPECTED_SHARED_V26_STYLE_C_IMAGES: Tuple[str, ...] = (
    "p06-fig1-three-layer-microkernel-routing-styleC.png",
    "p06-fig2-pareto-interleaved-ab-rollback-styleC.png",
)
EXPECTED_SHARED_V27_STYLE_C_IMAGES: Tuple[str, ...] = (
    "p07-fig1-four-layer-observability-gap-styleC.png",
    "p07-fig2-quality-ledger-shift-left-flywheel-styleC.png",
)
EXPECTED_SHARED_V28_STYLE_C_IMAGES: Tuple[str, ...] = (
    "p08-fig1-shift-left-overfire-and-tautology-styleC.png",
    "p08-fig2-six-boundary-comment-guard-architecture-styleC.png",
)
EXPECTED_SHARED_V29_STYLE_C_IMAGES: Tuple[str, ...] = (
    "p09-fig1-five-rulers-and-dual-blind-triangulation-styleC.png",
    "p09-fig2-pareto-wave0-and-cross-repo-ssot-styleC.png",
)
EXPECTED_SHARED_V30_STYLE_C_IMAGES: Tuple[str, ...] = (
    "p10-fig1-l3-control-to-l4-self-compiling-os-styleC.png",
    "p10-fig2-before-after-empirical-scoreboard-styleC.png",
)
EXPECTED_SHARED_V31_STYLE_C_IMAGES: Tuple[str, ...] = (
    "p11-fig1-tiered-gates-and-route-b-ceiling-styleC.png",
    "p11-fig2-three-state-memory-admission-funnel-styleC.png",
)
EXPECTED_SHARED_STYLE_C_IMAGES: Tuple[str, ...] = (
    EXPECTED_SHARED_V26_STYLE_C_IMAGES
    + EXPECTED_SHARED_V27_STYLE_C_IMAGES
    + EXPECTED_SHARED_V28_STYLE_C_IMAGES
    + EXPECTED_SHARED_V29_STYLE_C_IMAGES
    + EXPECTED_SHARED_V30_STYLE_C_IMAGES
    + EXPECTED_SHARED_V31_STYLE_C_IMAGES
)
EXPECTED_SHARED_STYLE_C_IMAGE_SET = frozenset(EXPECTED_SHARED_STYLE_C_IMAGES)

PART10_SLUG = "l3-to-l4-empirical-before-after"
PART11_SLUG = "tiered-gates-ledger-and-memory-admission"

# Dynamically build sensitive tokens so this scanner never triggers on its own source.
_FORBIDDEN_INTERNAL_TOKENS = (
    "-".join(("00", "v2", "editorial", "roadmap")),
    "-".join(("00", "version", "evolution", "index")),
    "/".join(("assets", "v23")),
    "".join(("-style", "B.png")),
    "".join(("PUBLISH", "_GUIDE.md")),
    "".join((".", "leo", "/")),
)

_WIN_PATH_ROOTS = "|".join(
    (
        "".join(("Us", "ers")),
        "".join(("AI", "Projects")),
        "".join(("531", "Project")),
    )
)
_UNIX_PATH_ROOTS = "|".join(
    (
        "".join(("/Us", "ers/")),
        "".join(("/ho", "me/")),
    )
)

_WIN_PATH_RE = re.compile(rf"[A-Za-z]:\\(?:{_WIN_PATH_ROOTS})\\", re.IGNORECASE)
_UNIX_PATH_RE = re.compile(rf"(?:{_UNIX_PATH_ROOTS})[A-Za-z0-9._-]+/")

_CN_MOBILE_RE = re.compile(r"(?<![0-9A-Za-z])(?:\+?86[-\s]?)?1[3-9]\d{9}(?![0-9A-Za-z])")
_CN_ID_RE = re.compile(
    r"(?<!\d)[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx](?!\d)"
)
_EMAIL_RE = re.compile(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_IPV4_RE = re.compile(r"(?<![0-9.])\b(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})\b(?![0-9.])")

_SECRET_PATTERNS: Tuple[Tuple[str, re.Pattern], ...] = (
    ("api-key-sk", re.compile(r"\b" + "sk" + r"-[A-Za-z0-9_-]{20,}\b")),
    ("gh-classic-token", re.compile(r"\b" + "ghp" + r"_[A-Za-z0-9]{20,}\b")),
    ("gh-pat", re.compile(r"\b" + "github" + "_pat" + r"_[A-Za-z0-9_]{20,}\b")),
    ("google-api-key", re.compile(r"\b" + "AI" + "za[0-9A-Za-z_-]{25,}\b")),
    ("aws-access-key", re.compile(r"\b" + "AK" + "IA[0-9A-Z]{16}\b")),
    (
        "private-key-block",
        re.compile(r"-----" + "BEGIN" + r"(?: [A-Z0-9]+)? " + "PRIVATE KEY" + r"-----"),
    ),
    (
        "bearer-secret",
        re.compile(r"\b" + "Bearer" + r"\s+(?!<|YOUR_|EXAMPLE|REDACTED)[A-Za-z0-9._-]{24,}\b"),
    ),
    (
        "dsn-credentials",
        re.compile(r"\b(?:postgres|postgresql|mysql|redis|mongodb)://[^/\s:@]+:[^/\s@]{6,}@"),
    ),
)

_HYGIENE_TOKENS = (
    "".join(("TO", "DO")),
    "".join(("FIX", "ME")),
    "".join(("@ts-", "ignore")),
    "".join(("eslint-", "disable")),
)
_HYGIENE_RE = re.compile(r"(?<![A-Za-z0-9_])(?:" + "|".join(re.escape(t) for t in _HYGIENE_TOKENS) + r")(?![A-Za-z0-9_])")

_MD_IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)\)")
_MD_POST_LINK_RE = re.compile(r"\]\(/(en|zh)/posts/([a-z0-9-]+)/?(?:#[^)\s]*)?\)")
_MD_REL_MD_LINK_RE = re.compile(r"\]\((?!https?://)([^)\s]+\.md(?:#[^)\s]*)?)\)")
_EN_PLURAL_PRONOUN_RE = re.compile(r"\b(?:we|our|us)\b", re.IGNORECASE)
_ZH_PLURAL_PRONOUN = "\u6211\u4eec"
_HTML_IMG_POST_RE = re.compile(r"""(/images/posts/(?:[A-Za-z0-9._-]+/)*[A-Za-z0-9._-]+\.png)""")
_HTML_POST_LINK_RE = re.compile(r"""href=["']/(en|zh)/posts/([a-z0-9-]+)/?(?:#[^"']*)?["']""")
_GOOGLE_FONTS_HOST = ".".join(("fonts", "googleapis", "com"))
_GOOGLE_STATIC_HOST = ".".join(("fonts", "gstatic", "com"))


def is_allowed_email(email: str) -> bool:
    lower = email.lower()
    if lower.endswith(("@2x.png", "@3x.png")):
        return True
    local, _, domain = lower.partition("@")
    if domain in ("example.com", "example.org", "example.net", "users.noreply.github.com"):
        return True
    if local in ("noreply", "no-reply"):
        return True
    if domain.endswith(".example.com") or domain.endswith(".example.org"):
        return True
    return False


def is_forbidden_ipv4(octets: Tuple[int, int, int, int]) -> bool:
    a, b, c, d = octets
    if any(x < 0 or x > 255 for x in octets):
        return False
    # Allow loopback, unspecified, and RFC 5737 documentation/test ranges
    if octets in ((127, 0, 0, 1), (0, 0, 0, 0)):
        return False
    if (a, b, c) in ((192, 0, 2), (198, 51, 100), (203, 0, 113)):
        return False
    return True


def has_emoji_char(text: str) -> Optional[str]:
    for ch in text:
        cp = ord(ch)
        if (
            0x1F300 <= cp <= 0x1FAFF
            or 0x2600 <= cp <= 0x27BF
            or cp == 0xFE0F
            or cp == 0x200D
        ):
            return f"U+{cp:04X}"
    return None


def iter_redaction_files(blog_dir: Path) -> List[Path]:
    files: List[Path] = []
    # Root text files
    for entry in sorted(blog_dir.iterdir()):
        if entry.is_file() and entry.name != "package-lock.json":
            if entry.suffix.lower() in TEXT_EXTENSIONS:
                files.append(entry)

    # Scanned directories
    for subdir_name in ("src", "scripts", "public", ".github"):
        subdir = blog_dir / subdir_name
        if not subdir.is_dir():
            continue
        for root, dirnames, filenames in os.walk(subdir):
            dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDED_DIRS)
            for fname in sorted(filenames):
                fpath = Path(root) / fname
                if fpath.suffix.lower() in TEXT_EXTENSIONS:
                    files.append(fpath)
    return files


def get_extra_blocklist() -> List[str]:
    return [
        item.strip()
        for item in os.environ.get("BLOG_EXTRA_BLOCKLIST", "").split(",")
        if item.strip()
    ]


def scan_text_redaction(
    rel: str,
    text: str,
    extra_blocklist: List[str],
    *,
    prefix: str = "redaction",
) -> List[str]:
    violations: List[str] = []
    lines = text.splitlines()
    for lineno, line in enumerate(lines, 1):
        for m in _CN_MOBILE_RE.finditer(line):
            violations.append(f"{prefix}[pii-mobile] {rel}:{lineno}: {m.group(0)}")
        for m in _CN_ID_RE.finditer(line):
            violations.append(f"{prefix}[pii-cn-id] {rel}:{lineno}: {m.group(0)}")
        for m in _EMAIL_RE.finditer(line):
            if not is_allowed_email(m.group(0)):
                violations.append(f"{prefix}[pii-email] {rel}:{lineno}: {m.group(0)}")
        for label, pat in _SECRET_PATTERNS:
            if pat.search(line):
                violations.append(f"{prefix}[secret-{label}] {rel}:{lineno}")
        for m in _IPV4_RE.finditer(line):
            octets = tuple(int(g) for g in m.groups())
            if is_forbidden_ipv4(octets):
                violations.append(f"{prefix}[raw-ipv4] {rel}:{lineno}: {m.group(0)}")
        if _WIN_PATH_RE.search(line):
            violations.append(f"{prefix}[local-win-path] {rel}:{lineno}")
        if _UNIX_PATH_RE.search(line):
            violations.append(f"{prefix}[local-unix-path] {rel}:{lineno}")
        for tok in _FORBIDDEN_INTERNAL_TOKENS:
            if tok in line:
                violations.append(f"{prefix}[internal-draft-leak] {rel}:{lineno}: {tok}")
        lower_line = line.lower()
        for blocked in extra_blocklist:
            if blocked.lower() in lower_line:
                violations.append(f"{prefix}[extra-blocklist] {rel}:{lineno}: {blocked}")
    return violations


def scan_redaction(blog_dir: Path) -> List[str]:
    violations: List[str] = []
    extra_blocklist = get_extra_blocklist()

    for fpath in iter_redaction_files(blog_dir):
        rel = fpath.relative_to(blog_dir).as_posix()
        try:
            text = fpath.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        violations.extend(scan_text_redaction(rel, text, extra_blocklist, prefix="redaction"))
    return violations


def parse_scalar(raw: str) -> Any:
    val = raw.strip()
    if not val:
        return ""
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        if val.startswith('"'):
            try:
                return json.loads(val)
            except json.JSONDecodeError:
                return val[1:-1]
        return val[1:-1]
    if val == "true":
        return True
    if val == "false":
        return False
    if val == "[]":
        return []
    if val.startswith("[") and val.endswith("]"):
        inner = val[1:-1].strip()
        if not inner:
            return []
        return [parse_scalar(part) for part in inner.split(",")]
    if re.fullmatch(r"-?\d+", val):
        return int(val)
    return val


def parse_frontmatter(text: str) -> Tuple[Optional[Dict[str, Any]], str]:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    if not normalized.startswith("---\n"):
        return None, normalized
    end_idx = normalized.find("\n---\n", 4)
    if end_idx == -1:
        if normalized.endswith("\n---"):
            end_idx = len(normalized) - 4
            body = ""
        else:
            return None, normalized
    else:
        body = normalized[end_idx + 5 :]

    fm_block = normalized[4:end_idx]
    data: Dict[str, Any] = {}
    current_list_key: Optional[str] = None
    for raw_line in fm_block.split("\n"):
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        if raw_line.startswith("  - ") or raw_line.startswith("- "):
            if current_list_key is None:
                continue
            item_val = raw_line.split("- ", 1)[1]
            data.setdefault(current_list_key, []).append(parse_scalar(item_val))
            continue
        if ":" not in raw_line:
            continue
        key, _, rest = raw_line.partition(":")
        key = key.strip()
        rest_stripped = rest.strip()
        if rest_stripped == "":
            data[key] = []
            current_list_key = key
        else:
            data[key] = parse_scalar(rest_stripped)
            current_list_key = None
    return data, body


def validate_png_file(path: Path) -> Optional[str]:
    if not path.is_file():
        return "missing file"
    raw = path.read_bytes()
    if len(raw) == 0:
        return "empty file"
    if not raw.startswith(PNG_MAGIC):
        return "invalid PNG magic bytes"
    return None


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_bilingual_image_ref(img_ref: str, lang: str) -> Optional[str]:
    if lang not in ("en", "zh"):
        return f"unsupported lang '{lang}'"
    if img_ref.startswith("/images/posts/") and not img_ref.startswith("/images/posts/en/"):
        shared_name = img_ref[len("/images/posts/") :]
        if "/" not in shared_name and shared_name in EXPECTED_SHARED_STYLE_C_IMAGE_SET:
            return None
    if lang == "en":
        prefix = "/images/posts/en/"
        if not img_ref.startswith(prefix):
            return f"EN reference must start with '{prefix}', got '{img_ref}'"
        basename = img_ref[len(prefix) :]
        if "/" in basename or basename not in EXPECTED_STYLE_C_IMAGE_SET:
            return f"EN reference basename '{basename}' is not in expected Style C set"
        return None
    prefix = "/images/posts/"
    if not img_ref.startswith(prefix) or img_ref.startswith("/images/posts/en/"):
        return f"ZH reference must be under '{prefix}' (not '/images/posts/en/'), got '{img_ref}'"
    basename = img_ref[len(prefix) :]
    if "/" in basename or basename not in EXPECTED_STYLE_C_IMAGE_SET:
        return f"ZH reference basename '{basename}' is not in expected Style C set"
    return None


def scan_content(blog_dir: Path) -> Tuple[List[str], Dict[str, Set[str]]]:
    violations: List[str] = []
    posts_root = blog_dir / "src" / "content" / "posts"
    slugs_by_lang: Dict[str, Set[str]] = {"en": set(), "zh": set()}
    non_draft_keys: Dict[str, Dict[str, str]] = {"en": {}, "zh": {}}
    parsed_posts: List[Tuple[Path, str, Dict[str, Any], str]] = []

    if not posts_root.is_dir():
        violations.append("content[missing-dir] src/content/posts does not exist")
        return violations, slugs_by_lang

    for lang in ("en", "zh"):
        lang_dir = posts_root / lang
        if not lang_dir.is_dir():
            violations.append(f"content[missing-lang-dir] src/content/posts/{lang} missing")
            continue
        for md_file in sorted(lang_dir.glob("*.md")):
            rel = md_file.relative_to(blog_dir).as_posix()
            text = md_file.read_text(encoding="utf-8")
            fm, body = parse_frontmatter(text)
            if fm is None:
                violations.append(f"content[frontmatter-missing] {rel}")
                continue
            for key in REQUIRED_FRONTMATTER_KEYS:
                if key not in fm or fm[key] in ("", None):
                    violations.append(f"content[frontmatter-key] {rel}: missing '{key}'")
            if fm.get("lang") != lang:
                violations.append(
                    f"content[lang-mismatch] {rel}: frontmatter lang={fm.get('lang')!r} != {lang!r}"
                )
            slug = str(fm.get("slug", ""))
            if slug != md_file.stem:
                violations.append(
                    f"content[slug-mismatch] {rel}: frontmatter slug={slug!r} != filename {md_file.stem!r}"
                )
            desc = str(fm.get("description", ""))
            if len(desc) > 180:
                violations.append(
                    f"content[description-length] {rel}: len={len(desc)} > 180"
                )
            slugs_by_lang[lang].add(slug)
            if not fm.get("draft", False):
                tkey = str(fm.get("translationKey", ""))
                if tkey in non_draft_keys[lang]:
                    violations.append(
                        f"content[duplicate-translationKey] {rel}: duplicate '{tkey}' in {lang}"
                    )
                non_draft_keys[lang][tkey] = slug
            parsed_posts.append((md_file, lang, fm, body))

    # Bilingual 1:1 symmetry for non-draft posts
    all_keys = sorted(set(non_draft_keys["en"]) | set(non_draft_keys["zh"]))
    for tkey in all_keys:
        if tkey not in non_draft_keys["en"]:
            violations.append(f"content[bilingual-asymmetry] missing EN pair for '{tkey}'")
        if tkey not in non_draft_keys["zh"]:
            violations.append(f"content[bilingual-asymmetry] missing ZH pair for '{tkey}'")

    # All 30 bilingual-split Style C PNGs (15 ZH + 15 EN) + 2 shared v26 PNGs must exist in public/
    public_dir = blog_dir / "public"
    for img_name in EXPECTED_STYLE_C_IMAGES:
        zh_err = validate_png_file(public_dir / "images" / "posts" / img_name)
        if zh_err:
            violations.append(
                f"content[public-image-invalid] public/images/posts/{img_name}: {zh_err}"
            )
        en_err = validate_png_file(public_dir / "images" / "posts" / "en" / img_name)
        if en_err:
            violations.append(
                f"content[public-image-invalid] public/images/posts/en/{img_name}: {en_err}"
            )
    for img_name in EXPECTED_SHARED_STYLE_C_IMAGES:
        shared_err = validate_png_file(public_dir / "images" / "posts" / img_name)
        if shared_err:
            violations.append(
                f"content[public-image-invalid] public/images/posts/{img_name}: {shared_err}"
            )

    # Bilingual image separation + existence + internal link resolution + zero unrewritten .md links
    for md_file, lang, fm, body in parsed_posts:
        rel = md_file.relative_to(blog_dir).as_posix()
        hero = fm.get("heroImage")
        if not isinstance(hero, str) or not hero:
            violations.append(f"content[hero-missing] {rel}: missing heroImage")
        else:
            sep_err = validate_bilingual_image_ref(hero, lang)
            if sep_err:
                violations.append(f"content[hero-path] {rel}: {sep_err}")
            else:
                err = validate_png_file(public_dir / hero.lstrip("/"))
                if err:
                    violations.append(f"content[hero-missing] {rel}: {hero} ({err})")

        for img_match in _MD_IMAGE_RE.finditer(body):
            img_href = img_match.group(1)
            if img_href.startswith(("http://", "https://")):
                continue
            sep_err = validate_bilingual_image_ref(img_href, lang)
            if sep_err:
                violations.append(f"content[image-path] {rel}: {sep_err}")
                continue
            err = validate_png_file(public_dir / img_href.lstrip("/"))
            if err:
                violations.append(f"content[image-missing] {rel}: {img_href} ({err})")

        for link_match in _MD_POST_LINK_RE.finditer(body):
            target_lang, target_slug = link_match.group(1), link_match.group(2)
            if target_slug not in slugs_by_lang.get(target_lang, set()):
                violations.append(
                    f"content[broken-post-link] {rel}: /{target_lang}/posts/{target_slug}/"
                )

        for md_match in _MD_REL_MD_LINK_RE.finditer(body):
            violations.append(
                f"content[unrewritten-md-link] {rel}: {md_match.group(1)}"
            )

        full_post_text = "\n".join(
            (str(fm.get("title", "")), str(fm.get("subtitle", "")), str(fm.get("description", "")), body)
        )
        if lang == "en":
            plural_hits = _EN_PLURAL_PRONOUN_RE.findall(full_post_text)
            if plural_hits:
                violations.append(
                    f"content[en-plural-pronoun] {rel}: count={len(plural_hits)} first={plural_hits[0]!r}"
                )
            em_dash_count = full_post_text.count("\u2014")
            if em_dash_count > 0:
                violations.append(
                    f"content[en-em-dash] {rel}: count={em_dash_count}"
                )
        elif lang == "zh":
            zh_plural_count = full_post_text.count(_ZH_PLURAL_PRONOUN)
            if zh_plural_count > 0:
                violations.append(
                    f"content[zh-plural-pronoun] {rel}: count={zh_plural_count}"
                )

    return violations, slugs_by_lang


def scan_hygiene(blog_dir: Path) -> List[str]:
    violations: List[str] = []

    # 1. Zero emojis in UI chrome
    for ui_rel in ("src/components", "src/layouts", "src/pages"):
        ui_dir = blog_dir / ui_rel
        if not ui_dir.is_dir():
            continue
        for root, dirnames, filenames in os.walk(ui_dir):
            dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDED_DIRS)
            for fname in sorted(filenames):
                fpath = Path(root) / fname
                if fpath.suffix.lower() not in TEXT_EXTENSIONS:
                    continue
                rel = fpath.relative_to(blog_dir).as_posix()
                for lineno, line in enumerate(fpath.read_text(encoding="utf-8").splitlines(), 1):
                    emoji = has_emoji_char(line)
                    if emoji:
                        violations.append(f"hygiene[ui-emoji] {rel}:{lineno}: {emoji}")

    # 2. Zero .pyc files anywhere in repo
    for root, dirnames, filenames in os.walk(blog_dir):
        dirnames[:] = sorted(d for d in dirnames if d not in (".git", "node_modules"))
        for fname in sorted(filenames):
            if fname.endswith(".pyc"):
                rel = (Path(root) / fname).relative_to(blog_dir).as_posix()
                violations.append(f"hygiene[pyc-file] {rel}")

    # 3. Zero forbidden placeholder/lint-bypass markers in code under src/ and scripts/
    #    (Editorial prose under src/content/posts/ may discuss placeholder-marker gates as subject matter.)
    for code_dir_name in ("src", "scripts"):
        code_dir = blog_dir / code_dir_name
        if not code_dir.is_dir():
            continue
        for root, dirnames, filenames in os.walk(code_dir):
            dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDED_DIRS)
            for fname in sorted(filenames):
                fpath = Path(root) / fname
                if fpath.suffix.lower() not in TEXT_EXTENSIONS:
                    continue
                rel = fpath.relative_to(blog_dir).as_posix()
                if rel.startswith("src/content/posts/"):
                    continue
                for lineno, line in enumerate(fpath.read_text(encoding="utf-8").splitlines(), 1):
                    m = _HYGIENE_RE.search(line)
                    if m:
                        violations.append(f"hygiene[marker] {rel}:{lineno}: {m.group(0)}")

    return violations


def scan_dist(blog_dir: Path, slugs_by_lang: Dict[str, Set[str]]) -> List[str]:
    violations: List[str] = []
    dist_dir = blog_dir / "dist"
    if not dist_dir.is_dir():
        return ["dist[missing] dist/ directory does not exist"]

    required_files = [
        dist_dir / "index.html",
        dist_dir / "en" / "index.html",
        dist_dir / "zh" / "index.html",
        dist_dir / "sitemap-index.xml",
    ]
    for lang in ("en", "zh"):
        for slug in sorted(slugs_by_lang.get(lang, set())):
            required_files.append(dist_dir / lang / "posts" / slug / "index.html")

    for req in required_files:
        rel = req.relative_to(blog_dir).as_posix()
        if not req.is_file() or req.stat().st_size == 0:
            violations.append(f"dist[missing-or-empty] {rel}")

    for feed_pattern in ("*rss*.xml", "*atom*.xml", "*feed*.xml"):
        for rss_file in sorted(dist_dir.rglob(feed_pattern)):
            rel = rss_file.relative_to(blog_dir).as_posix()
            violations.append(f"dist[unexpected-rss-file] {rel}")

    for img_name in EXPECTED_STYLE_C_IMAGES:
        zh_img_path = dist_dir / "images" / "posts" / img_name
        zh_err = validate_png_file(zh_img_path)
        if zh_err:
            violations.append(f"dist[image-invalid] dist/images/posts/{img_name}: {zh_err}")
        en_img_path = dist_dir / "images" / "posts" / "en" / img_name
        en_err = validate_png_file(en_img_path)
        if en_err:
            violations.append(f"dist[image-invalid] dist/images/posts/en/{img_name}: {en_err}")
    for img_name in EXPECTED_SHARED_STYLE_C_IMAGES:
        shared_img_path = dist_dir / "images" / "posts" / img_name
        shared_err = validate_png_file(shared_img_path)
        if shared_err:
            violations.append(f"dist[image-invalid] dist/images/posts/{img_name}: {shared_err}")

    extra_blocklist = get_extra_blocklist()
    for html_path in sorted(dist_dir.rglob("*.html")):
        rel = html_path.relative_to(blog_dir).as_posix()
        html = html_path.read_text(encoding="utf-8", errors="replace")
        if _GOOGLE_FONTS_HOST in html or _GOOGLE_STATIC_HOST in html:
            violations.append(f"dist[external-font] {rel}: external Google Fonts link found")
        if 'rel="canonical"' not in html and "rel='canonical'" not in html:
            violations.append(f"dist[missing-canonical] {rel}")
        if "hreflang=" not in html:
            violations.append(f"dist[missing-hreflang] {rel}")
        if "application/rss+xml" in html.lower():
            violations.append(f"dist[unexpected-rss-link] {rel}: application/rss+xml tag found")
        if re.search(r'href=["\'][^"\']*rss[^"\']*\.xml', html, re.IGNORECASE):
            violations.append(f"dist[unexpected-rss-href] {rel}: RSS href link found")

        violations.extend(
            scan_text_redaction(rel, html, extra_blocklist, prefix="dist-redaction")
        )

        for link_match in _HTML_POST_LINK_RE.finditer(html):
            target_lang, target_slug = link_match.group(1), link_match.group(2)
            target_page = dist_dir / target_lang / "posts" / target_slug / "index.html"
            if (
                target_slug not in slugs_by_lang.get(target_lang, set())
                or not target_page.is_file()
            ):
                violations.append(
                    f"dist[broken-post-link] {rel} -> /{target_lang}/posts/{target_slug}/"
                )

        page_lang: Optional[str] = None
        if rel in ("dist/index.html", "dist/en/index.html") or rel.startswith("dist/en/posts/"):
            page_lang = "en"
        elif rel == "dist/zh/index.html" or rel.startswith("dist/zh/posts/"):
            page_lang = "zh"

        for img_ref in sorted(set(_HTML_IMG_POST_RE.findall(html))):
            target_img = dist_dir / img_ref.lstrip("/")
            err = validate_png_file(target_img)
            if err:
                violations.append(f"dist[broken-html-image] {rel} -> {img_ref} ({err})")
            if page_lang is not None:
                sep_err = validate_bilingual_image_ref(img_ref, page_lang)
                if sep_err:
                    violations.append(f"dist[{page_lang}-image-leak] {rel} -> {sep_err}")

    for lang in ("en", "zh"):
        lang_slugs = slugs_by_lang.get(lang, set())
        if PART10_SLUG in lang_slugs or PART11_SLUG in lang_slugs:
            part10_html_path = dist_dir / lang / "posts" / PART10_SLUG / "index.html"
            expected_p11_href = f"/{lang}/posts/{PART11_SLUG}/"
            if not part10_html_path.is_file():
                violations.append(
                    f"dist[missing-part10-page] dist/{lang}/posts/{PART10_SLUG}/index.html"
                )
            else:
                p10_html = part10_html_path.read_text(encoding="utf-8", errors="replace")
                if (
                    f'href="{expected_p11_href}"' not in p10_html
                    and f"href='{expected_p11_href}'" not in p10_html
                ):
                    violations.append(
                        f"dist[missing-part10-to-part11-link] "
                        f"dist/{lang}/posts/{PART10_SLUG}/index.html -> {expected_p11_href}"
                    )

    return violations


def scan_source_parity(blog_dir: Path, source_dir: Path, check_dist: bool) -> List[str]:
    violations: List[str] = []
    if not source_dir.is_dir():
        return [f"source[missing-dir] source directory does not exist: {source_dir.name}"]

    src_zh_dir = source_dir / "assets" / "v24"
    src_en_dir = src_zh_dir / "en"
    src_v26_dir = source_dir / "assets" / "v26"
    src_v27_dir = source_dir / "assets" / "v27"
    src_v28_dir = source_dir / "assets" / "v28"
    src_v29_dir = source_dir / "assets" / "v29"
    src_v30_dir = source_dir / "assets" / "v30"
    src_v31_dir = source_dir / "assets" / "v31"
    if not src_zh_dir.is_dir():
        violations.append("source[missing-dir] missing assets/v24 in source directory")
    if not src_en_dir.is_dir():
        violations.append("source[missing-dir] missing assets/v24/en in source directory")
    if not src_v26_dir.is_dir():
        violations.append("source[missing-dir] missing assets/v26 in source directory")
    if not src_v27_dir.is_dir():
        violations.append("source[missing-dir] missing assets/v27 in source directory")
    if not src_v28_dir.is_dir():
        violations.append("source[missing-dir] missing assets/v28 in source directory")
    if not src_v29_dir.is_dir():
        violations.append("source[missing-dir] missing assets/v29 in source directory")
    if not src_v30_dir.is_dir():
        violations.append("source[missing-dir] missing assets/v30 in source directory")
    if not src_v31_dir.is_dir():
        violations.append("source[missing-dir] missing assets/v31 in source directory")
    if violations:
        return violations

    targets: List[Tuple[str, Path, Path]] = [
        (
            "public",
            blog_dir / "public" / "images" / "posts",
            blog_dir / "public" / "images" / "posts" / "en",
        )
    ]
    if check_dist:
        targets.append(
            (
                "dist",
                blog_dir / "dist" / "images" / "posts",
                blog_dir / "dist" / "images" / "posts" / "en",
            )
        )

    for img_name in EXPECTED_STYLE_C_IMAGES:
        for lang_label, src_path in (
            ("zh", src_zh_dir / img_name),
            ("en", src_en_dir / img_name),
        ):
            src_err = validate_png_file(src_path)
            if src_err:
                violations.append(f"source[invalid-png] {lang_label}/{img_name}: {src_err}")
                continue
            src_digest = sha256_file(src_path)
            for scope_name, zh_dir, en_dir in targets:
                dest_path = (zh_dir if lang_label == "zh" else en_dir) / img_name
                dest_err = validate_png_file(dest_path)
                if dest_err:
                    violations.append(
                        f"source[dest-invalid] {scope_name}/{lang_label}/{img_name}: {dest_err}"
                    )
                    continue
                dest_digest = sha256_file(dest_path)
                if dest_digest != src_digest:
                    violations.append(
                        f"source[sha256-mismatch] {scope_name}/{lang_label}/{img_name}: "
                        f"dest={dest_digest[:12]} != src={src_digest[:12]}"
                    )

    for series_tag, src_shared_dir, expected_shared in (
        ("v26", src_v26_dir, EXPECTED_SHARED_V26_STYLE_C_IMAGES),
        ("v27", src_v27_dir, EXPECTED_SHARED_V27_STYLE_C_IMAGES),
        ("v28", src_v28_dir, EXPECTED_SHARED_V28_STYLE_C_IMAGES),
        ("v29", src_v29_dir, EXPECTED_SHARED_V29_STYLE_C_IMAGES),
        ("v30", src_v30_dir, EXPECTED_SHARED_V30_STYLE_C_IMAGES),
        ("v31", src_v31_dir, EXPECTED_SHARED_V31_STYLE_C_IMAGES),
    ):
        for img_name in expected_shared:
            src_path = src_shared_dir / img_name
            src_err = validate_png_file(src_path)
            if src_err:
                violations.append(f"source[invalid-png] {series_tag}/{img_name}: {src_err}")
                continue
            src_digest = sha256_file(src_path)
            for scope_name, zh_dir, _en_dir in targets:
                dest_path = zh_dir / img_name
                dest_err = validate_png_file(dest_path)
                if dest_err:
                    violations.append(
                        f"source[dest-invalid] {scope_name}/{series_tag}/{img_name}: {dest_err}"
                    )
                    continue
                dest_digest = sha256_file(dest_path)
                if dest_digest != src_digest:
                    violations.append(
                        f"source[sha256-mismatch] {scope_name}/{series_tag}/{img_name}: "
                        f"dest={dest_digest[:12]} != src={src_digest[:12]}"
                    )

    return violations


def run_self_test() -> Tuple[bool, List[Dict[str, Any]]]:
    """Verify fail-closed detection against synthetic negative counterexamples."""
    cases: List[Dict[str, Any]] = []

    def _write_utf8(path: Path, content: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")

    def _make_html(body: str) -> str:
        return (
            "<!doctype html><html><head>"
            '<link rel="canonical" href="https://example.com/">'
            '<link rel="alternate" hreflang="en" href="https://example.com/">'
            f"</head><body>{body}</body></html>\n"
        )

    def _make_post(lang: str, slug: str, body: str, hero: str) -> str:
        return (
            "---\n"
            f'title: "Sample {lang}"\n'
            f'subtitle: "Sample subtitle"\n'
            f'description: "Sample concise description"\n'
            f'lang: "{lang}"\n'
            f'slug: "{slug}"\n'
            'translationKey: "sample-key"\n'
            "pubDate: 2027-01-02\n"
            'author: "EthanReedLabs"\n'
            f'heroImage: "{hero}"\n'
            "---\n\n"
            f"{body}\n"
        )

    hero_img = "/images/posts/p11-fig1-tiered-gates-and-route-b-ceiling-styleC.png"
    private_dir_tok = "".join((".", "leo", "/"))
    win_path_sample = "C:\\" + "".join(("Us", "ers")) + "\\demo\\notes.txt"
    unix_path_sample = "".join(("/ho", "me/")) + "demo/notes.txt"
    raw_ipv4_sample = ".".join(("10", "42", "7", "9"))

    with tempfile.TemporaryDirectory(prefix="verify_blog_selftest_") as tmp:
        root = Path(tmp)

        # 1. Private control-plane dir token leak in source and built dist HTML
        d1 = root / "case_private_dir"
        _write_utf8(d1 / "src" / "note.ts", f'const p = "{private_dir_tok}state.md";\n')
        _write_utf8(d1 / "dist" / "index.html", _make_html(f"<p>{private_dir_tok}state.md</p>"))
        r1_src = scan_redaction(d1)
        r1_dist = scan_dist(d1, {"en": set(), "zh": set()})
        ok1 = any("redaction[internal-draft-leak]" in v for v in r1_src) and any(
            "dist-redaction[internal-draft-leak]" in v for v in r1_dist
        )
        cases.append(
            {
                "name": "private_dir_leak_source_and_dist",
                "passed": ok1,
                "src_hits": len(r1_src),
                "dist_hits": sum(1 for v in r1_dist if "dist-redaction[internal-draft-leak]" in v),
            }
        )

        # 2. Author plural pronouns (EN "we" and ZH plural)
        d2 = root / "case_plural_pronouns"
        _write_utf8(
            d2 / "src" / "content" / "posts" / "en" / "sample-en.md",
            _make_post("en", "sample-en", "We deployed the pipeline without review.", hero_img),
        )
        _write_utf8(
            d2 / "src" / "content" / "posts" / "zh" / "sample-zh.md",
            _make_post(
                "zh",
                "sample-zh",
                f"{_ZH_PLURAL_PRONOUN}部署了流水线。",
                hero_img,
            ),
        )
        r2, _ = scan_content(d2)
        ok2 = any("content[en-plural-pronoun]" in v for v in r2) and any(
            "content[zh-plural-pronoun]" in v for v in r2
        )
        cases.append(
            {
                "name": "author_plural_pronouns_en_and_zh",
                "passed": ok2,
                "en_hits": sum(1 for v in r2 if "content[en-plural-pronoun]" in v),
                "zh_hits": sum(1 for v in r2 if "content[zh-plural-pronoun]" in v),
            }
        )

        # 3. Broken internal post links in source Markdown and built dist HTML
        d3 = root / "case_broken_post_link"
        _write_utf8(
            d3 / "src" / "content" / "posts" / "en" / "sample-en.md",
            _make_post("en", "sample-en", "See [Missing](/en/posts/ghost-slug/).", hero_img),
        )
        _write_utf8(
            d3 / "dist" / "en" / "posts" / "sample-en" / "index.html",
            _make_html('<a href="/zh/posts/ghost-slug/">Broken</a>'),
        )
        r3_src, slugs3 = scan_content(d3)
        r3_dist = scan_dist(d3, slugs3)
        ok3 = any("content[broken-post-link]" in v for v in r3_src) and any(
            "dist[broken-post-link]" in v for v in r3_dist
        )
        cases.append(
            {
                "name": "broken_internal_post_link",
                "passed": ok3,
                "src_hits": sum(1 for v in r3_src if "content[broken-post-link]" in v),
                "dist_hits": sum(1 for v in r3_dist if "dist[broken-post-link]" in v),
            }
        )

        # 4. Local filesystem paths (Windows and Unix) in source and dist HTML
        d4 = root / "case_local_paths"
        _write_utf8(
            d4 / "src" / "paths.ts",
            f'const a = "{win_path_sample}";\nconst b = "{unix_path_sample}";\n',
        )
        _write_utf8(
            d4 / "dist" / "index.html",
            _make_html(f"<p>{win_path_sample}</p><p>{unix_path_sample}</p>"),
        )
        r4_src = scan_redaction(d4)
        r4_dist = scan_dist(d4, {"en": set(), "zh": set()})
        ok4 = (
            any("redaction[local-win-path]" in v for v in r4_src)
            and any("redaction[local-unix-path]" in v for v in r4_src)
            and any("dist-redaction[local-win-path]" in v for v in r4_dist)
            and any("dist-redaction[local-unix-path]" in v for v in r4_dist)
        )
        cases.append(
            {
                "name": "local_filesystem_paths_win_and_unix",
                "passed": ok4,
                "src_hits": len(r4_src),
                "dist_hits": sum(
                    1
                    for v in r4_dist
                    if "dist-redaction[local-win-path]" in v
                    or "dist-redaction[local-unix-path]" in v
                ),
            }
        )

        # 5. Raw IPv4 in source and built dist HTML
        d5 = root / "case_raw_ipv4"
        _write_utf8(d5 / "src" / "host.ts", f'const ip = "{raw_ipv4_sample}";\n')
        _write_utf8(d5 / "dist" / "index.html", _make_html(f"<code>{raw_ipv4_sample}</code>"))
        r5_src = scan_redaction(d5)
        r5_dist = scan_dist(d5, {"en": set(), "zh": set()})
        ok5 = any("redaction[raw-ipv4]" in v for v in r5_src) and any(
            "dist-redaction[raw-ipv4]" in v for v in r5_dist
        )
        cases.append(
            {
                "name": "raw_ipv4_source_and_dist",
                "passed": ok5,
                "src_hits": sum(1 for v in r5_src if "redaction[raw-ipv4]" in v),
                "dist_hits": sum(1 for v in r5_dist if "dist-redaction[raw-ipv4]" in v),
            }
        )

        # 6. Missing image in source and built dist HTML
        d6 = root / "case_missing_image"
        _write_utf8(
            d6 / "src" / "content" / "posts" / "en" / "sample-en.md",
            _make_post(
                "en",
                "sample-en",
                "![Fig](/images/posts/p11-fig2-three-state-memory-admission-funnel-styleC.png)",
                hero_img,
            ),
        )
        _write_utf8(
            d6 / "dist" / "en" / "posts" / "sample-en" / "index.html",
            _make_html(f'<img src="{hero_img}" alt="Missing">'),
        )
        r6_src, slugs6 = scan_content(d6)
        r6_dist = scan_dist(d6, slugs6)
        ok6 = (
            any("content[hero-missing]" in v for v in r6_src)
            and any("content[image-missing]" in v for v in r6_src)
            and any("dist[broken-html-image]" in v for v in r6_dist)
        )
        cases.append(
            {
                "name": "missing_image_source_and_dist",
                "passed": ok6,
                "src_hits": sum(
                    1
                    for v in r6_src
                    if "content[hero-missing]" in v or "content[image-missing]" in v
                ),
                "dist_hits": sum(1 for v in r6_dist if "dist[broken-html-image]" in v),
            }
        )

        # 7. Missing Part 10 -> Part 11 link in built dist HTML
        d7 = root / "case_p10_to_p11_link"
        _write_utf8(
            d7 / "dist" / "en" / "posts" / PART10_SLUG / "index.html",
            _make_html("<p>Part 10 without next link</p>"),
        )
        r7_dist = scan_dist(d7, {"en": {PART10_SLUG, PART11_SLUG}, "zh": set()})
        ok7 = any("dist[missing-part10-to-part11-link]" in v for v in r7_dist)
        cases.append(
            {
                "name": "missing_part10_to_part11_link",
                "passed": ok7,
                "dist_hits": sum(
                    1 for v in r7_dist if "dist[missing-part10-to-part11-link]" in v
                ),
            }
        )

    return all(c["passed"] for c in cases), cases


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    default_blog_dir = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Run redaction, content symmetry, hygiene, source parity, and optional dist verification gates."
    )
    parser.add_argument(
        "--blog-dir",
        default=str(default_blog_dir),
        help="Target blog repository root.",
    )
    parser.add_argument(
        "--source-dir",
        default=os.environ.get("SULDE_DOCS_DIR", ""),
        help="Optional SuldeDocuments directory to verify SHA-256 parity for all curated Style C PNGs.",
    )
    parser.add_argument(
        "--check-dist",
        action="store_true",
        help="Also validate built static artifacts in dist/.",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run fail-closed negative counterexample self-tests in an isolated temporary directory.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON summary to stdout.",
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    if args.self_test:
        ok, cases = run_self_test()
        report = {
            "ok": ok,
            "mode": "self-test",
            "cases_total": len(cases),
            "cases_passed": sum(1 for c in cases if c["passed"]),
            "cases": cases,
        }
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        elif ok:
            print(
                f"[PASS] verify_blog --self-test: {report['cases_passed']}/{report['cases_total']} "
                "negative counterexamples caught fail-closed"
            )
        else:
            print("[FAIL] verify_blog --self-test: one or more counterexamples escaped", file=sys.stderr)
            for case in cases:
                if not case["passed"]:
                    print(f"  - {case}", file=sys.stderr)
        return 0 if ok else 2

    blog_dir = Path(args.blog_dir).resolve()
    source_dir = Path(args.source_dir).resolve() if args.source_dir else None

    redaction_issues = scan_redaction(blog_dir)
    content_issues, slugs_by_lang = scan_content(blog_dir)
    hygiene_issues = scan_hygiene(blog_dir)
    dist_issues = scan_dist(blog_dir, slugs_by_lang) if args.check_dist else []
    source_issues = (
        scan_source_parity(blog_dir, source_dir, args.check_dist)
        if source_dir is not None
        else []
    )

    all_issues = (
        redaction_issues + content_issues + hygiene_issues + dist_issues + source_issues
    )
    report = {
        "ok": len(all_issues) == 0,
        "posts": {lang: len(slugs) for lang, slugs in slugs_by_lang.items()},
        "checked_dist": args.check_dist,
        "checked_source_parity": source_dir is not None,
        "counts": {
            "redaction": len(redaction_issues),
            "content": len(content_issues),
            "hygiene": len(hygiene_issues),
            "dist": len(dist_issues),
            "source_parity": len(source_issues),
            "total": len(all_issues),
        },
        "violations": all_issues,
    }

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        if report["ok"]:
            print(
                f"[PASS] verify_blog: 0 violations "
                f"(posts EN={report['posts']['en']} ZH={report['posts']['zh']}, "
                f"check_dist={args.check_dist}, "
                f"source_parity={report['checked_source_parity']})"
            )
        else:
            print(f"[FAIL] verify_blog: {len(all_issues)} violation(s)", file=sys.stderr)
            for item in all_issues:
                print(f"  - {item}", file=sys.stderr)

    return 0 if report["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
