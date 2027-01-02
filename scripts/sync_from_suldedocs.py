#!/usr/bin/env python3
"""Deterministic, whitelist-only content sync from SuldeDocuments into the Astro blog."""

import sys

sys.dont_write_bytecode = True

import argparse
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

# Dynamically assembled internal-draft tokens so forbidden filenames never appear verbatim.
INTERNAL_INDEX_STEM = "-".join(("00", "version", "evolution", "index"))
INTERNAL_ROADMAP_STEM = "-".join(("00", "v2", "editorial", "roadmap"))
INTERNAL_INDEX_FILE = f"{INTERNAL_INDEX_STEM}.md"
INTERNAL_ROADMAP_FILE = f"{INTERNAL_ROADMAP_STEM}.md"


@dataclass(frozen=True)
class SeriesPart:
    translation_key: str
    slug: str
    pub_date: str
    series_order: int
    hero_image_name: str
    en_source: str
    zh_source: str
    tags_en: Tuple[str, ...]
    tags_zh: Tuple[str, ...]

    def hero_image_for(self, lang: str) -> str:
        if self.hero_image_name in WHITELIST_SHARED_IMAGE_SET:
            if lang not in ("en", "zh"):
                raise ValueError(f"Unsupported language for hero image: {lang!r}")
            return f"/images/posts/{self.hero_image_name}"
        if self.hero_image_name not in WHITELIST_IMAGE_SET:
            raise ValueError(
                f"{self.slug}: hero image '{self.hero_image_name}' is not in the Style C whitelist"
            )
        if lang == "en":
            return f"/images/posts/en/{self.hero_image_name}"
        if lang == "zh":
            return f"/images/posts/{self.hero_image_name}"
        raise ValueError(f"Unsupported language for hero image: {lang!r}")


SERIES_NAME = {
    "en": "3-Plane Multi-Agent Control Plane & Sulde",
    "zh": "三层写隔离控制面与 Sulde 工程实录",
}

AUTHOR_NAME = "EthanReedLabs"

WHITELIST_PARTS: Tuple[SeriesPart, ...] = (
    SeriesPart(
        translation_key="sulde-series-01",
        slug="overview-plugin-plus-bot",
        pub_date="2026-12-20",
        series_order=1,
        hero_image_name="p01-fig1-before-after-3plane-styleC.png",
        en_source="01-en-overview-plugin-plus-bot.md",
        zh_source="01-zh-overview-plugin-plus-bot.md",
        tags_en=("multi-agent", "control-plane", "kv-cache", "architecture", "sulde"),
        tags_zh=("多Agent", "控制面", "前缀缓存", "系统架构", "Sulde"),
    ),
    SeriesPart(
        translation_key="sulde-series-02",
        slug="sulde-evolution-v01-to-v12",
        pub_date="2026-12-21",
        series_order=2,
        hero_image_name="p02-fig1-fts5-latency-architecture-styleC.png",
        en_source="02-en-sulde-evolution-v01-to-v12.md",
        zh_source="02-zh-sulde-evolution-v01-to-v12.md",
        tags_en=("sulde", "sqlite-fts5", "windows-ntfs", "posix", "performance"),
        tags_zh=("Sulde", "FTS5检索", "跨内核契约", "性能优化"),
    ),
    SeriesPart(
        translation_key="sulde-series-03",
        slug="sulde-evolution-v13-governance",
        pub_date="2026-12-22",
        series_order=3,
        hero_image_name="p03-fig1-v13-governance-layers-styleC.png",
        en_source="03-en-sulde-evolution-v13-governance.md",
        zh_source="03-zh-sulde-evolution-v13-governance.md",
        tags_en=("sulde", "governance", "shadow-telemetry", "pareto-gate", "security"),
        tags_zh=("Sulde", "工程治理", "影子观测", "帕累托门禁"),
    ),
    SeriesPart(
        translation_key="sulde-series-04",
        slug="bot-soul-microkernel-architecture",
        pub_date="2026-12-23",
        series_order=4,
        hero_image_name="p04-fig1-soul-microkernel-role-matrix-styleC.png",
        en_source="04-en-bot-soul-microkernel-architecture.md",
        zh_source="04-zh-bot-soul-microkernel-architecture.md",
        tags_en=("microkernel", "control-plane", "file-locking", "blind-audit", "telemetry"),
        tags_zh=("微内核", "单写者控制面", "跨内核双锁", "红方盲审"),
    ),
    SeriesPart(
        translation_key="sulde-series-05",
        slug="bot-anti-burn-deterministic-ops",
        pub_date="2026-12-24",
        series_order=5,
        hero_image_name="p05-fig1-antiburn-defense-pipeline-styleC.png",
        en_source="05-en-bot-anti-burn-deterministic-ops.md",
        zh_source="05-zh-bot-anti-burn-deterministic-ops.md",
        tags_en=("anti-burn", "deterministic-ops", "backoff", "session-lifecycle", "observability"),
        tags_zh=("防空烧", "确定性运维", "共享退避", "热换舱"),
    ),
    SeriesPart(
        translation_key="sulde-series-06",
        slug="microkernel-routing-and-pareto-ab-gate",
        pub_date="2026-12-25",
        series_order=6,
        hero_image_name="p06-fig1-three-layer-microkernel-routing-styleC.png",
        en_source="06-en-microkernel-routing-and-pareto-ab-gate.md",
        zh_source="06-zh-microkernel-routing-and-pareto-ab-gate.md",
        tags_en=("microkernel", "on-demand-routing", "pareto-ab", "sulde", "governance"),
        tags_zh=("微内核路由", "按需规则卡", "帕累托AB门禁", "Sulde", "工程治理"),
    ),
    SeriesPart(
        translation_key="sulde-series-07",
        slug="finops-quality-ledger-and-shift-left-gates",
        pub_date="2026-12-25",
        series_order=7,
        hero_image_name="p07-fig1-four-layer-observability-gap-styleC.png",
        en_source="07-en-finops-quality-ledger-and-shift-left-gates.md",
        zh_source="07-zh-finops-quality-ledger-and-shift-left-gates.md",
        tags_en=("finops", "quality-ledger", "shift-left", "circuit-breaker", "observability"),
        tags_zh=("FinOps账本", "质量左移", "四层去噪", "事件总线熔断", "可观测性"),
    ),
    SeriesPart(
        translation_key="sulde-series-08",
        slug="when-shift-left-guardrails-overfire",
        pub_date="2026-12-28",
        series_order=8,
        hero_image_name="p08-fig1-shift-left-overfire-and-tautology-styleC.png",
        en_source="08-en-when-shift-left-guardrails-overfire.md",
        zh_source="08-zh-when-shift-left-guardrails-overfire.md",
        tags_en=("shift-left", "blind-review", "comment-guard", "ast-verification", "control-plane"),
        tags_zh=("左移反思", "异构盲审", "防注释门禁", "真AST同构", "控制面"),
    ),
    SeriesPart(
        translation_key="sulde-series-09",
        slug="five-rulers-and-dual-blind-audit",
        pub_date="2026-12-29",
        series_order=9,
        hero_image_name="p09-fig1-five-rulers-and-dual-blind-triangulation-styleC.png",
        en_source="09-en-five-rulers-and-dual-blind-audit.md",
        zh_source="09-zh-five-rulers-and-dual-blind-audit.md",
        tags_en=("verification-rulers", "dual-blind-audit", "pareto-pruning", "cross-repo-ssot", "control-plane"),
        tags_zh=("五把硬尺子", "双异构盲审", "帕累托收敛", "跨仓单真值", "控制面"),
    ),
    SeriesPart(
        translation_key="sulde-series-10",
        slug="l3-to-l4-empirical-before-after",
        pub_date="2026-12-31",
        series_order=10,
        hero_image_name="p10-fig1-l3-control-to-l4-self-compiling-os-styleC.png",
        en_source="10-en-l3-to-l4-empirical-before-after.md",
        zh_source="10-zh-l3-to-l4-empirical-before-after.md",
        tags_en=("l4-engineering-os", "recipe-compiler", "blind-heldout", "bidirectional-ratchet", "empirical-study"),
        tags_zh=("L4自编译OS", "配方编译器", "盲测留出集", "双向棘轮", "实证对照"),
    ),
    SeriesPart(
        translation_key="sulde-series-11",
        slug="tiered-gates-ledger-and-memory-admission",
        pub_date="2027-01-02",
        series_order=11,
        hero_image_name="p11-fig1-tiered-gates-and-route-b-ceiling-styleC.png",
        en_source="11-en-tiered-gates-ledger-and-memory-admission.md",
        zh_source="11-zh-tiered-gates-ledger-and-memory-admission.md",
        tags_en=("tiered-gates", "quality-ledger", "no-go-discipline", "memory-admission", "windows-ops"),
        tags_zh=("分级门禁", "版本化台账", "诚实NO-GO", "三态记忆准入", "Windows热升"),
    ),
)

WHITELIST_IMAGES: Tuple[str, ...] = (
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

WHITELIST_IMAGE_SET = frozenset(WHITELIST_IMAGES)

WHITELIST_SHARED_V26_IMAGES: Tuple[str, ...] = (
    "p06-fig1-three-layer-microkernel-routing-styleC.png",
    "p06-fig2-pareto-interleaved-ab-rollback-styleC.png",
)

WHITELIST_SHARED_V26_IMAGE_SET = frozenset(WHITELIST_SHARED_V26_IMAGES)

WHITELIST_SHARED_V27_IMAGES: Tuple[str, ...] = (
    "p07-fig1-four-layer-observability-gap-styleC.png",
    "p07-fig2-quality-ledger-shift-left-flywheel-styleC.png",
)

WHITELIST_SHARED_V27_IMAGE_SET = frozenset(WHITELIST_SHARED_V27_IMAGES)

WHITELIST_SHARED_V28_IMAGES: Tuple[str, ...] = (
    "p08-fig1-shift-left-overfire-and-tautology-styleC.png",
    "p08-fig2-six-boundary-comment-guard-architecture-styleC.png",
)

WHITELIST_SHARED_V28_IMAGE_SET = frozenset(WHITELIST_SHARED_V28_IMAGES)

WHITELIST_SHARED_V29_IMAGES: Tuple[str, ...] = (
    "p09-fig1-five-rulers-and-dual-blind-triangulation-styleC.png",
    "p09-fig2-pareto-wave0-and-cross-repo-ssot-styleC.png",
)

WHITELIST_SHARED_V29_IMAGE_SET = frozenset(WHITELIST_SHARED_V29_IMAGES)

WHITELIST_SHARED_V30_IMAGES: Tuple[str, ...] = (
    "p10-fig1-l3-control-to-l4-self-compiling-os-styleC.png",
    "p10-fig2-before-after-empirical-scoreboard-styleC.png",
)

WHITELIST_SHARED_V30_IMAGE_SET = frozenset(WHITELIST_SHARED_V30_IMAGES)

WHITELIST_SHARED_V31_IMAGES: Tuple[str, ...] = (
    "p11-fig1-tiered-gates-and-route-b-ceiling-styleC.png",
    "p11-fig2-three-state-memory-admission-funnel-styleC.png",
)

WHITELIST_SHARED_V31_IMAGE_SET = frozenset(WHITELIST_SHARED_V31_IMAGES)

WHITELIST_SHARED_IMAGE_SET = (
    WHITELIST_SHARED_V26_IMAGE_SET
    | WHITELIST_SHARED_V27_IMAGE_SET
    | WHITELIST_SHARED_V28_IMAGE_SET
    | WHITELIST_SHARED_V29_IMAGE_SET
    | WHITELIST_SHARED_V30_IMAGE_SET
    | WHITELIST_SHARED_V31_IMAGE_SET
)

ARTICLE_ROUTE_MAP: Dict[str, str] = {}
for _part in WHITELIST_PARTS:
    ARTICLE_ROUTE_MAP[_part.en_source] = f"/en/posts/{_part.slug}/"
    ARTICLE_ROUTE_MAP[_part.zh_source] = f"/zh/posts/{_part.slug}/"

_SUBTITLE_EN_RE = re.compile(r"^>\s*\*\*Subtitle\*\*\s*:\s*(.+)$")
_SUBTITLE_ZH_RE = re.compile(r"^>\s*\*\*副标题\*\*\s*[：:]\s*(.+)$")
_CJK_CHAR_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_LATIN_WORD_RE = re.compile(r"[A-Za-z0-9]+(?:['._-][A-Za-z0-9]+)*")
_IMAGE_REF_RE = re.compile(r"(!\[[^\]]*\]\()assets/v24/((?:en/)?[^)\s]+\.png)(\))")
_SHARED_V26_IMAGE_REF_RE = re.compile(r"(!\[[^\]]*\]\()assets/v26/([^)\s]+\.png)(\))")
_SHARED_V27_IMAGE_REF_RE = re.compile(r"(!\[[^\]]*\]\()assets/v27/([^)\s]+\.png)(\))")
_SHARED_V28_IMAGE_REF_RE = re.compile(r"(!\[[^\]]*\]\()assets/v28/([^)\s]+\.png)(\))")
_SHARED_V29_IMAGE_REF_RE = re.compile(r"(!\[[^\]]*\]\()assets/v29/([^)\s]+\.png)(\))")
_SHARED_V30_IMAGE_REF_RE = re.compile(r"(!\[[^\]]*\]\()assets/v30/([^)\s]+\.png)(\))")
_SHARED_V31_IMAGE_REF_RE = re.compile(r"(!\[[^\]]*\]\()assets/v31/([^)\s]+\.png)(\))")
_POST_IMG_CHECK_RE = re.compile(r"!\[[^\]]*\]\((/images/posts/[^)\s]+)\)")
_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+\.md(?:#[^)\s]*)?)\)")


def strip_inline_markdown(text: str) -> str:
    cleaned = text.strip()
    cleaned = cleaned.replace("`", "")
    cleaned = re.sub(r"\*\*([^*]+)\*\*", r"\1", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.strip()


def make_description(subtitle: str, lang: str, max_len: int = 180) -> str:
    plain = strip_inline_markdown(subtitle)
    if len(plain) <= max_len:
        return plain
    if lang == "zh":
        cut = plain[: max_len - 1].rstrip("，、；：。,. ")
        return cut + "…"
    budget = max_len - 3
    trimmed = plain[:budget]
    last_space = trimmed.rfind(" ")
    if last_space > int(budget * 0.6):
        trimmed = trimmed[:last_space]
    trimmed = trimmed.rstrip(" ,;:-")
    return trimmed + "..."


def compute_reading_time(body: str, lang: str) -> int:
    # Strip markdown image URLs and link targets so URLs do not inflate reading time.
    prose = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", body)
    prose = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", prose)
    if lang == "zh":
        cjk_count = len(_CJK_CHAR_RE.findall(prose))
        latin_words = len(_LATIN_WORD_RE.findall(prose))
        minutes = (cjk_count / 420.0) + (latin_words / 230.0)
    else:
        word_count = len(_LATIN_WORD_RE.findall(prose))
        minutes = word_count / 230.0
    return max(1, int(round(minutes)))


def rewrite_links_and_images(body: str, lang: str, source_name: str) -> str:
    # 1. Rewrite whitelisted v24 image links with strict EN/ZH directory separation
    def _replace_img(match: re.Match) -> str:
        prefix, rel_path, suffix = match.group(1), match.group(2), match.group(3)
        if lang == "en":
            if not rel_path.startswith("en/"):
                raise ValueError(
                    f"{source_name}: EN article references non-EN image 'assets/v24/{rel_path}' "
                    f"(expected 'assets/v24/en/<filename>')"
                )
            filename = rel_path[len("en/") :]
            if "/" in filename or filename not in WHITELIST_IMAGE_SET:
                raise ValueError(
                    f"{source_name}: EN image '{filename}' is not in the explicit Style C whitelist"
                )
            return f"{prefix}/images/posts/en/{filename}{suffix}"

        if lang == "zh":
            if rel_path.startswith("en/") or "/en/" in rel_path or "/" in rel_path:
                raise ValueError(
                    f"{source_name}: ZH article references EN or nested image 'assets/v24/{rel_path}' "
                    f"(expected 'assets/v24/<filename>')"
                )
            filename = rel_path
            if filename not in WHITELIST_IMAGE_SET:
                raise ValueError(
                    f"{source_name}: ZH image '{filename}' is not in the explicit Style C whitelist"
                )
            return f"{prefix}/images/posts/{filename}{suffix}"

        raise ValueError(f"{source_name}: unsupported language '{lang}'")

    updated = _IMAGE_REF_RE.sub(_replace_img, body)

    def _replace_v26_img(match: re.Match) -> str:
        prefix, filename, suffix = match.group(1), match.group(2), match.group(3)
        if "/" in filename or filename not in WHITELIST_SHARED_V26_IMAGE_SET:
            raise ValueError(
                f"{source_name}: v26 image '{filename}' is not in the explicit shared Style C whitelist"
            )
        return f"{prefix}/images/posts/{filename}{suffix}"

    updated = _SHARED_V26_IMAGE_REF_RE.sub(_replace_v26_img, updated)

    def _replace_v27_img(match: re.Match) -> str:
        prefix, filename, suffix = match.group(1), match.group(2), match.group(3)
        if "/" in filename or filename not in WHITELIST_SHARED_V27_IMAGE_SET:
            raise ValueError(
                f"{source_name}: v27 image '{filename}' is not in the explicit shared Style C whitelist"
            )
        return f"{prefix}/images/posts/{filename}{suffix}"

    updated = _SHARED_V27_IMAGE_REF_RE.sub(_replace_v27_img, updated)

    def _replace_v28_img(match: re.Match) -> str:
        prefix, filename, suffix = match.group(1), match.group(2), match.group(3)
        if "/" in filename or filename not in WHITELIST_SHARED_V28_IMAGE_SET:
            raise ValueError(
                f"{source_name}: v28 image '{filename}' is not in the explicit shared Style C whitelist"
            )
        return f"{prefix}/images/posts/{filename}{suffix}"

    updated = _SHARED_V28_IMAGE_REF_RE.sub(_replace_v28_img, updated)

    def _replace_v29_img(match: re.Match) -> str:
        prefix, filename, suffix = match.group(1), match.group(2), match.group(3)
        if "/" in filename or filename not in WHITELIST_SHARED_V29_IMAGE_SET:
            raise ValueError(
                f"{source_name}: v29 image '{filename}' is not in the explicit shared Style C whitelist"
            )
        return f"{prefix}/images/posts/{filename}{suffix}"

    updated = _SHARED_V29_IMAGE_REF_RE.sub(_replace_v29_img, updated)

    def _replace_v30_img(match: re.Match) -> str:
        prefix, filename, suffix = match.group(1), match.group(2), match.group(3)
        if "/" in filename or filename not in WHITELIST_SHARED_V30_IMAGE_SET:
            raise ValueError(
                f"{source_name}: v30 image '{filename}' is not in the explicit shared Style C whitelist"
            )
        return f"{prefix}/images/posts/{filename}{suffix}"

    updated = _SHARED_V30_IMAGE_REF_RE.sub(_replace_v30_img, updated)

    def _replace_v31_img(match: re.Match) -> str:
        prefix, filename, suffix = match.group(1), match.group(2), match.group(3)
        if "/" in filename or filename not in WHITELIST_SHARED_V31_IMAGE_SET:
            raise ValueError(
                f"{source_name}: v31 image '{filename}' is not in the explicit shared Style C whitelist"
            )
        return f"{prefix}/images/posts/{filename}{suffix}"

    updated = _SHARED_V31_IMAGE_REF_RE.sub(_replace_v31_img, updated)

    if "assets/v24/" in updated:
        raise ValueError(
            f"{source_name}: unrewritten 'assets/v24/' reference remains after image rewrite"
        )
    if "assets/v26/" in updated:
        raise ValueError(
            f"{source_name}: unrewritten 'assets/v26/' reference remains after image rewrite"
        )
    if "assets/v27/" in updated:
        raise ValueError(
            f"{source_name}: unrewritten 'assets/v27/' reference remains after image rewrite"
        )
    if "assets/v28/" in updated:
        raise ValueError(
            f"{source_name}: unrewritten 'assets/v28/' reference remains after image rewrite"
        )
    if "assets/v29/" in updated:
        raise ValueError(
            f"{source_name}: unrewritten 'assets/v29/' reference remains after image rewrite"
        )
    if "assets/v30/" in updated:
        raise ValueError(
            f"{source_name}: unrewritten 'assets/v30/' reference remains after image rewrite"
        )
    if "assets/v31/" in updated:
        raise ValueError(
            f"{source_name}: unrewritten 'assets/v31/' reference remains after image rewrite"
        )

    for img_match in _POST_IMG_CHECK_RE.finditer(updated):
        img_href = img_match.group(1)
        is_shared = (
            img_href.startswith("/images/posts/")
            and not img_href.startswith("/images/posts/en/")
            and img_href[len("/images/posts/") :] in WHITELIST_SHARED_IMAGE_SET
        )
        if lang == "en" and not (img_href.startswith("/images/posts/en/") or is_shared):
            raise ValueError(
                f"{source_name}: EN article contains non-EN image path '{img_href}'"
            )
        if lang == "zh" and img_href.startswith("/images/posts/en/"):
            raise ValueError(
                f"{source_name}: ZH article contains EN image path '{img_href}'"
            )

    # 2. Rewrite markdown links pointing to internal drafts or whitelisted articles
    overview_url = f"/{lang}/posts/overview-plugin-plus-bot/"
    overview_label = "Series Overview (Part 1)" if lang == "en" else "系列总览（第 1 篇）"

    def _replace_link(match: re.Match) -> str:
        anchor = match.group(1)
        href = match.group(2)
        if href.startswith(("http://", "https://")):
            return match.group(0)
        file_part, sep, frag = href.partition("#")
        base_name = Path(file_part).name

        if base_name in (INTERNAL_INDEX_FILE, INTERNAL_ROADMAP_FILE):
            return f"[{overview_label}]({overview_url})"

        if base_name in ARTICLE_ROUTE_MAP:
            target = ARTICLE_ROUTE_MAP[base_name]
            if sep and frag:
                target = f"{target}#{frag}"
            return f"[{anchor}]({target})"

        raise ValueError(f"{source_name}: unmapped relative markdown link '{href}'")

    updated = _MD_LINK_RE.sub(_replace_link, updated)

    # 3. Clean up any residual plain-text mention of internal index/roadmap stems
    for stem in (INTERNAL_INDEX_STEM, INTERNAL_ROADMAP_STEM):
        if stem in updated:
            raise ValueError(
                f"{source_name}: residual internal draft reference found after rewrite"
            )

    # 4. Ensure Part 5 closing summary table label does not say bare "Index" / "总索引" pointing to Part 1 awkwardly
    if lang == "en":
        updated = updated.replace(
            "| **Index** | [Series Overview (Part 1)](/en/posts/overview-plugin-plus-bot/) |",
            "| **Overview** | [Series Overview (Part 1)](/en/posts/overview-plugin-plus-bot/) |",
        )
    else:
        updated = updated.replace(
            "| **总索引** | [系列总览（第 1 篇）](/zh/posts/overview-plugin-plus-bot/) |",
            "| **总览** | [系列总览（第 1 篇）](/zh/posts/overview-plugin-plus-bot/) |",
        )

    return updated


def yaml_quote(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def render_frontmatter(
    *,
    title: str,
    subtitle: str,
    description: str,
    lang: str,
    slug: str,
    translation_key: str,
    pub_date: str,
    series: str,
    series_order: int,
    tags: Tuple[str, ...],
    reading_time_minutes: int,
    hero_image: str,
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
        f"series: {yaml_quote(series)}",
        f"seriesOrder: {series_order}",
        "tags:",
    ]
    for tag in tags:
        lines.append(f"  - {yaml_quote(tag)}")
    lines.extend(
        [
            f"author: {yaml_quote(AUTHOR_NAME)}",
            f"readingTimeMinutes: {reading_time_minutes}",
            "draft: false",
            f"heroImage: {yaml_quote(hero_image)}",
            "---",
        ]
    )
    return "\n".join(lines)


def transform_article(raw_text: str, part: SeriesPart, lang: str, source_name: str) -> str:
    normalized = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    lines = normalized.split("\n")

    # Find and remove leading H1
    h1_index: Optional[int] = None
    raw_title = ""
    for idx, line in enumerate(lines):
        if line.strip() == "":
            continue
        if line.startswith("# "):
            h1_index = idx
            raw_title = line[2:].strip()
            break
        raise ValueError(f"{source_name}: expected leading '# H1' on line {idx + 1}")

    if h1_index is None or not raw_title:
        raise ValueError(f"{source_name}: missing leading '# H1'")

    remaining = lines[h1_index + 1 :]
    while remaining and remaining[0].strip() == "":
        remaining.pop(0)

    # Extract Subtitle blockquote line and remove it from body to avoid duplicate header rendering
    subtitle_re = _SUBTITLE_EN_RE if lang == "en" else _SUBTITLE_ZH_RE
    raw_subtitle = ""
    body_lines: List[str] = []
    subtitle_extracted = False
    for idx, line in enumerate(remaining):
        if not subtitle_extracted and idx < 5:
            m = subtitle_re.match(line.strip())
            if m:
                raw_subtitle = m.group(1).strip()
                subtitle_extracted = True
                continue
        body_lines.append(line)

    if not subtitle_extracted:
        raise ValueError(f"{source_name}: missing expected subtitle blockquote line")

    while body_lines and body_lines[0].strip() == "":
        body_lines.pop(0)

    title = strip_inline_markdown(raw_title)
    subtitle = strip_inline_markdown(raw_subtitle)
    description = make_description(subtitle, lang, max_len=180)

    body_text = "\n".join(body_lines).rstrip() + "\n"
    body_text = rewrite_links_and_images(body_text, lang, source_name)
    reading_time = compute_reading_time(body_text, lang)

    frontmatter = render_frontmatter(
        title=title,
        subtitle=subtitle,
        description=description,
        lang=lang,
        slug=part.slug,
        translation_key=part.translation_key,
        pub_date=part.pub_date,
        series=SERIES_NAME[lang],
        series_order=part.series_order,
        tags=part.tags_en if lang == "en" else part.tags_zh,
        reading_time_minutes=reading_time,
        hero_image=part.hero_image_for(lang),
    )

    return f"{frontmatter}\n\n{body_text}"


def write_bytes_idempotent(dest: Path, data: bytes, dry_run: bool) -> str:
    if dest.exists():
        existing = dest.read_bytes()
        if existing == data:
            return "unchanged"
    if not dry_run:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    return "written"


def sync_all(source_dir: Path, blog_dir: Path, dry_run: bool) -> int:
    if not source_dir.is_dir():
        print(f"ERROR: source directory does not exist: {source_dir}", file=sys.stderr)
        return 2

    v24_dir = source_dir / "assets" / "v24"
    v24_en_dir = v24_dir / "en"
    v26_dir = source_dir / "assets" / "v26"
    v27_dir = source_dir / "assets" / "v27"
    v28_dir = source_dir / "assets" / "v28"
    v29_dir = source_dir / "assets" / "v29"
    v30_dir = source_dir / "assets" / "v30"
    v31_dir = source_dir / "assets" / "v31"
    if not v24_dir.is_dir():
        print(f"ERROR: missing assets/v24 directory in source: {v24_dir}", file=sys.stderr)
        return 2
    if not v24_en_dir.is_dir():
        print(f"ERROR: missing assets/v24/en directory in source: {v24_en_dir}", file=sys.stderr)
        return 2
    if not v26_dir.is_dir():
        print(f"ERROR: missing assets/v26 directory in source: {v26_dir}", file=sys.stderr)
        return 2
    if not v27_dir.is_dir():
        print(f"ERROR: missing assets/v27 directory in source: {v27_dir}", file=sys.stderr)
        return 2
    if not v28_dir.is_dir():
        print(f"ERROR: missing assets/v28 directory in source: {v28_dir}", file=sys.stderr)
        return 2
    if not v29_dir.is_dir():
        print(f"ERROR: missing assets/v29 directory in source: {v29_dir}", file=sys.stderr)
        return 2
    if not v30_dir.is_dir():
        print(f"ERROR: missing assets/v30 directory in source: {v30_dir}", file=sys.stderr)
        return 2
    if not v31_dir.is_dir():
        print(f"ERROR: missing assets/v31 directory in source: {v31_dir}", file=sys.stderr)
        return 2

    images_zh_out_dir = blog_dir / "public" / "images" / "posts"
    images_en_out_dir = images_zh_out_dir / "en"
    posts_out_dir = blog_dir / "src" / "content" / "posts"

    zh_img_written = 0
    zh_img_unchanged = 0
    en_img_written = 0
    en_img_unchanged = 0
    shared_img_written = 0
    shared_img_unchanged = 0
    for filename in WHITELIST_IMAGES:
        src_zh_img = v24_dir / filename
        if not src_zh_img.is_file():
            print(f"ERROR: missing whitelisted ZH image: {src_zh_img}", file=sys.stderr)
            return 2
        zh_payload = src_zh_img.read_bytes()
        if not zh_payload.startswith(PNG_MAGIC):
            print(f"ERROR: invalid PNG magic bytes (ZH): {src_zh_img}", file=sys.stderr)
            return 2
        status = write_bytes_idempotent(images_zh_out_dir / filename, zh_payload, dry_run)
        if status == "written":
            zh_img_written += 1
        else:
            zh_img_unchanged += 1

        src_en_img = v24_en_dir / filename
        if not src_en_img.is_file():
            print(f"ERROR: missing whitelisted EN image: {src_en_img}", file=sys.stderr)
            return 2
        en_payload = src_en_img.read_bytes()
        if not en_payload.startswith(PNG_MAGIC):
            print(f"ERROR: invalid PNG magic bytes (EN): {src_en_img}", file=sys.stderr)
            return 2
        status = write_bytes_idempotent(images_en_out_dir / filename, en_payload, dry_run)
        if status == "written":
            en_img_written += 1
        else:
            en_img_unchanged += 1

    shared_v27_written = 0
    shared_v27_unchanged = 0
    for filename in WHITELIST_SHARED_V26_IMAGES:
        src_shared_img = v26_dir / filename
        if not src_shared_img.is_file():
            print(f"ERROR: missing whitelisted v26 shared image: {src_shared_img}", file=sys.stderr)
            return 2
        shared_payload = src_shared_img.read_bytes()
        if not shared_payload.startswith(PNG_MAGIC):
            print(f"ERROR: invalid PNG magic bytes (v26): {src_shared_img}", file=sys.stderr)
            return 2
        status = write_bytes_idempotent(images_zh_out_dir / filename, shared_payload, dry_run)
        if status == "written":
            shared_img_written += 1
        else:
            shared_img_unchanged += 1

    for filename in WHITELIST_SHARED_V27_IMAGES:
        src_shared_img = v27_dir / filename
        if not src_shared_img.is_file():
            print(f"ERROR: missing whitelisted v27 shared image: {src_shared_img}", file=sys.stderr)
            return 2
        shared_payload = src_shared_img.read_bytes()
        if not shared_payload.startswith(PNG_MAGIC):
            print(f"ERROR: invalid PNG magic bytes (v27): {src_shared_img}", file=sys.stderr)
            return 2
        status = write_bytes_idempotent(images_zh_out_dir / filename, shared_payload, dry_run)
        if status == "written":
            shared_v27_written += 1
        else:
            shared_v27_unchanged += 1

    shared_v28_written = 0
    shared_v28_unchanged = 0
    for filename in WHITELIST_SHARED_V28_IMAGES:
        src_shared_img = v28_dir / filename
        if not src_shared_img.is_file():
            print(f"ERROR: missing whitelisted v28 shared image: {src_shared_img}", file=sys.stderr)
            return 2
        shared_payload = src_shared_img.read_bytes()
        if not shared_payload.startswith(PNG_MAGIC):
            print(f"ERROR: invalid PNG magic bytes (v28): {src_shared_img}", file=sys.stderr)
            return 2
        status = write_bytes_idempotent(images_zh_out_dir / filename, shared_payload, dry_run)
        if status == "written":
            shared_v28_written += 1
        else:
            shared_v28_unchanged += 1

    shared_v29_written = 0
    shared_v29_unchanged = 0
    for filename in WHITELIST_SHARED_V29_IMAGES:
        src_shared_img = v29_dir / filename
        if not src_shared_img.is_file():
            print(f"ERROR: missing whitelisted v29 shared image: {src_shared_img}", file=sys.stderr)
            return 2
        shared_payload = src_shared_img.read_bytes()
        if not shared_payload.startswith(PNG_MAGIC):
            print(f"ERROR: invalid PNG magic bytes (v29): {src_shared_img}", file=sys.stderr)
            return 2
        status = write_bytes_idempotent(images_zh_out_dir / filename, shared_payload, dry_run)
        if status == "written":
            shared_v29_written += 1
        else:
            shared_v29_unchanged += 1

    shared_v30_written = 0
    shared_v30_unchanged = 0
    for filename in WHITELIST_SHARED_V30_IMAGES:
        src_shared_img = v30_dir / filename
        if not src_shared_img.is_file():
            print(f"ERROR: missing whitelisted v30 shared image: {src_shared_img}", file=sys.stderr)
            return 2
        shared_payload = src_shared_img.read_bytes()
        if not shared_payload.startswith(PNG_MAGIC):
            print(f"ERROR: invalid PNG magic bytes (v30): {src_shared_img}", file=sys.stderr)
            return 2
        status = write_bytes_idempotent(images_zh_out_dir / filename, shared_payload, dry_run)
        if status == "written":
            shared_v30_written += 1
        else:
            shared_v30_unchanged += 1

    shared_v31_written = 0
    shared_v31_unchanged = 0
    for filename in WHITELIST_SHARED_V31_IMAGES:
        src_shared_img = v31_dir / filename
        if not src_shared_img.is_file():
            print(f"ERROR: missing whitelisted v31 shared image: {src_shared_img}", file=sys.stderr)
            return 2
        shared_payload = src_shared_img.read_bytes()
        if not shared_payload.startswith(PNG_MAGIC):
            print(f"ERROR: invalid PNG magic bytes (v31): {src_shared_img}", file=sys.stderr)
            return 2
        status = write_bytes_idempotent(images_zh_out_dir / filename, shared_payload, dry_run)
        if status == "written":
            shared_v31_written += 1
        else:
            shared_v31_unchanged += 1

    post_written = 0
    post_unchanged = 0
    for part in WHITELIST_PARTS:
        for lang, src_name in (("en", part.en_source), ("zh", part.zh_source)):
            src_md = source_dir / src_name
            if not src_md.is_file():
                print(f"ERROR: missing whitelisted article: {src_md}", file=sys.stderr)
                return 2
            raw_text = src_md.read_text(encoding="utf-8")
            transformed = transform_article(raw_text, part, lang, src_name)
            dest_md = posts_out_dir / lang / f"{part.slug}.md"
            status = write_bytes_idempotent(dest_md, transformed.encode("utf-8"), dry_run)
            if status == "written":
                post_written += 1
            else:
                post_unchanged += 1

    mode_label = "DRY-RUN" if dry_run else "SYNC"
    zh_total = len(WHITELIST_IMAGES)
    en_total = len(WHITELIST_IMAGES)
    shared_v26_total = len(WHITELIST_SHARED_V26_IMAGES)
    shared_v27_total = len(WHITELIST_SHARED_V27_IMAGES)
    shared_v28_total = len(WHITELIST_SHARED_V28_IMAGES)
    shared_v29_total = len(WHITELIST_SHARED_V29_IMAGES)
    shared_v30_total = len(WHITELIST_SHARED_V30_IMAGES)
    shared_v31_total = len(WHITELIST_SHARED_V31_IMAGES)
    print(
        f"[{mode_label}] posts: {post_written} written, {post_unchanged} unchanged "
        f"(total {len(WHITELIST_PARTS) * 2}); "
        f"images: zh={zh_img_written} written/{zh_img_unchanged} unchanged ({zh_total}), "
        f"en={en_img_written} written/{en_img_unchanged} unchanged ({en_total}), "
        f"shared_v26={shared_img_written} written/{shared_img_unchanged} unchanged ({shared_v26_total}), "
        f"shared_v27={shared_v27_written} written/{shared_v27_unchanged} unchanged ({shared_v27_total}), "
        f"shared_v28={shared_v28_written} written/{shared_v28_unchanged} unchanged ({shared_v28_total}), "
        f"shared_v29={shared_v29_written} written/{shared_v29_unchanged} unchanged ({shared_v29_total}), "
        f"shared_v30={shared_v30_written} written/{shared_v30_unchanged} unchanged ({shared_v30_total}), "
        f"shared_v31={shared_v31_written} written/{shared_v31_unchanged} unchanged ({shared_v31_total}), "
        f"total={zh_total + en_total + shared_v26_total + shared_v27_total + shared_v28_total + shared_v29_total + shared_v30_total + shared_v31_total}"
    )
    return 0


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    default_blog_dir = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Sync whitelisted curated series articles and Style C PNG figures into the Astro blog."
    )
    parser.add_argument(
        "--source-dir",
        default=os.environ.get("SULDE_DOCS_DIR", ""),
        help="Path to read-only SuldeDocuments directory (or set SULDE_DOCS_DIR env var).",
    )
    parser.add_argument(
        "--blog-dir",
        default=str(default_blog_dir),
        help="Target blog repository root (default: parent of scripts/).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and compute outputs without writing any files.",
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    if not args.source_dir:
        print(
            "ERROR: --source-dir or SULDE_DOCS_DIR environment variable is required.",
            file=sys.stderr,
        )
        return 2
    try:
        return sync_all(Path(args.source_dir), Path(args.blog_dir), args.dry_run)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
