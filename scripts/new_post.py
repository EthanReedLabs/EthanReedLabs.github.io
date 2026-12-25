#!/usr/bin/env python3
"""Scaffold bilingual Zod-compliant Astro blog posts under src/content/posts/{en,zh}/."""

import sys

sys.dont_write_bytecode = True

import argparse
import datetime
import json
import re
from pathlib import Path
from typing import List, Optional

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
AUTHOR_NAME = "EthanReedLabs"


def yaml_quote(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def parse_tags(raw: str) -> List[str]:
    if not raw.strip():
        return []
    return [item.strip() for item in raw.split(",") if item.strip()]


def build_post_markdown(
    *,
    lang: str,
    slug: str,
    translation_key: str,
    title: str,
    subtitle: str,
    description: str,
    pub_date: str,
    tags: List[str],
    series: Optional[str],
    series_order: Optional[int],
    draft: bool,
    hero_image: Optional[str],
) -> str:
    lines = [
        "---",
        f"title: {yaml_quote(title)}",
        f"subtitle: {yaml_quote(subtitle)}",
        f"description: {yaml_quote(description)}",
        f"lang: {yaml_quote(lang)}",
        f"slug: {yaml_quote(slug)}",
        f"translationKey: {yaml_quote(translation_key)}",
        f"pubDate: {pub_date}",
    ]
    if series:
        lines.append(f"series: {yaml_quote(series)}")
    if series_order is not None:
        lines.append(f"seriesOrder: {series_order}")
    if tags:
        lines.append("tags:")
        for tag in tags:
            lines.append(f"  - {yaml_quote(tag)}")
    else:
        lines.append("tags: []")
    lines.append(f"author: {yaml_quote(AUTHOR_NAME)}")
    lines.append("readingTimeMinutes: 5")
    lines.append(f"draft: {'true' if draft else 'false'}")
    if hero_image:
        lines.append(f"heroImage: {yaml_quote(hero_image)}")
    lines.append("---")

    if lang == "en":
        body = (
            "\n\n## 1. Context and Problem Statement\n\n"
            "Describe the concrete engineering baseline, failure mode, and measured metrics here.\n\n"
            "## 2. Architecture and Deterministic Design\n\n"
            "Document the design invariants, trade-offs, and verification evidence here.\n"
        )
    else:
        body = (
            "\n\n## 一、工程背景与实证基线\n\n"
            "在此记录真实的工程现场、故障机理与量化基线数据。\n\n"
            "## 二、架构设计与确定性验证\n\n"
            "在此拆解核心设计不变量、取舍边界与可复现验证结果。\n"
        )
    return "\n".join(lines) + body


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    default_blog_dir = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Create new bilingual (EN/ZH) post scaffolds with Zod-compliant frontmatter."
    )
    parser.add_argument("--slug", required=True, help="URL slug matching [a-z0-9-]+.")
    parser.add_argument(
        "--translation-key",
        required=True,
        help="Shared translationKey pairing EN and ZH versions.",
    )
    parser.add_argument("--title-en", default="", help="English post title.")
    parser.add_argument("--title-zh", default="", help="Chinese post title.")
    parser.add_argument("--subtitle-en", default="", help="Optional English subtitle.")
    parser.add_argument("--subtitle-zh", default="", help="Optional Chinese subtitle.")
    parser.add_argument(
        "--description-en",
        default="",
        help="Concise English meta description (<= 180 chars).",
    )
    parser.add_argument(
        "--description-zh",
        default="",
        help="Concise Chinese meta description (<= 180 chars).",
    )
    parser.add_argument(
        "--tags",
        default="",
        help="Comma-separated tag list (e.g. architecture,systems).",
    )
    parser.add_argument("--series", default="", help="Optional series title.")
    parser.add_argument(
        "--series-order",
        type=int,
        default=None,
        help="Optional positive integer order within series.",
    )
    parser.add_argument(
        "--date",
        default=datetime.date.today().isoformat(),
        help="Publication date YYYY-MM-DD (default: today).",
    )
    parser.add_argument(
        "--lang",
        choices=("both", "en", "zh"),
        default="both",
        help="Language variant(s) to scaffold (default: both).",
    )
    parser.add_argument(
        "--hero-image",
        default="",
        help="Optional hero image path under /images/posts/...",
    )
    parser.add_argument(
        "--draft",
        action="store_true",
        help="Mark scaffolded post(s) as draft: true.",
    )
    parser.add_argument(
        "--blog-dir",
        default=str(default_blog_dir),
        help="Target blog repository root.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing post files if present.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview target paths and content without writing files.",
    )
    return parser.parse_args(argv)


def validate_args(args: argparse.Namespace) -> List[str]:
    errors: List[str] = []
    if not SLUG_RE.match(args.slug):
        errors.append("--slug must match lowercase [a-z0-9-]+ with no leading/trailing hyphen")
    if not SLUG_RE.match(args.translation_key):
        errors.append("--translation-key must match lowercase [a-z0-9-]+")
    if not DATE_RE.match(args.date):
        errors.append("--date must be YYYY-MM-DD")
    else:
        try:
            datetime.date.fromisoformat(args.date)
        except ValueError:
            errors.append(f"--date is not a valid calendar date: {args.date}")
    if args.series_order is not None and args.series_order <= 0:
        errors.append("--series-order must be a positive integer")
    langs = ("en", "zh") if args.lang == "both" else (args.lang,)
    if "en" in langs and not args.title_en.strip():
        errors.append("--title-en is required when --lang includes en")
    if "zh" in langs and not args.title_zh.strip():
        errors.append("--title-zh is required when --lang includes zh")
    if len(args.description_en.strip()) > 180:
        errors.append("--description-en must be <= 180 characters")
    if len(args.description_zh.strip()) > 180:
        errors.append("--description-zh must be <= 180 characters")
    if args.hero_image and not args.hero_image.startswith("/images/posts/"):
        errors.append("--hero-image must start with /images/posts/")
    return errors


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    errors = validate_args(args)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 2

    blog_dir = Path(args.blog_dir)
    langs = ("en", "zh") if args.lang == "both" else (args.lang,)
    tags = parse_tags(args.tags)
    series = args.series.strip() or None
    hero_image = args.hero_image.strip() or None

    targets = []
    for lang in langs:
        title = args.title_en.strip() if lang == "en" else args.title_zh.strip()
        subtitle = args.subtitle_en.strip() if lang == "en" else args.subtitle_zh.strip()
        desc = (args.description_en if lang == "en" else args.description_zh).strip()
        if not desc:
            desc = title[:180]
        dest = blog_dir / "src" / "content" / "posts" / lang / f"{args.slug}.md"
        if dest.exists() and not args.force:
            print(
                f"ERROR: target already exists (pass --force to overwrite): {dest}",
                file=sys.stderr,
            )
            return 2
        content = build_post_markdown(
            lang=lang,
            slug=args.slug,
            translation_key=args.translation_key,
            title=title,
            subtitle=subtitle,
            description=desc,
            pub_date=args.date,
            tags=tags,
            series=series,
            series_order=args.series_order,
            draft=args.draft,
            hero_image=hero_image,
        )
        targets.append((dest, content))

    for dest, content in targets:
        if args.dry_run:
            print(f"[DRY-RUN] would write: {dest}")
            print(content)
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8", newline="\n")
            print(f"[CREATED] {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
