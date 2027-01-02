#!/usr/bin/env python3
"""In-process static server + Playwright visual capture and causal DOM interaction verifier."""

import sys

sys.dont_write_bytecode = True

import argparse
import functools
import http.server
import json
import threading
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

P10_EN_ROUTE = "/en/posts/l3-to-l4-empirical-before-after/"
P10_ZH_ROUTE = "/zh/posts/l3-to-l4-empirical-before-after/"
P11_EN_ROUTE = "/en/posts/tiered-gates-ledger-and-memory-admission/"
P11_ZH_ROUTE = "/zh/posts/tiered-gates-ledger-and-memory-admission/"
P11_REQUIRED_IMAGES: Tuple[str, ...] = (
    "/images/posts/p11-fig1-tiered-gates-and-route-b-ceiling-styleC.png",
    "/images/posts/p11-fig2-three-state-memory-admission-funnel-styleC.png",
)
RSS_404_ENDPOINTS: Tuple[str, ...] = ("/rss.xml", "/en/rss.xml", "/zh/rss.xml")


def is_allowed_request_url(url: str, base_url: str) -> bool:
    return (
        url == base_url
        or url.startswith(f"{base_url}/")
        or url.startswith(f"{base_url}?")
        or url.startswith(f"{base_url}#")
        or url.startswith("data:")
        or url.startswith("blob:")
    )


def check_rss_404(base_url: str) -> List[Dict[str, Any]]:
    results: List[Dict[str, Any]] = []
    for route in RSS_404_ENDPOINTS:
        url = f"{base_url}{route}"
        status: Optional[int] = None
        error_msg: Optional[str] = None
        try:
            with urllib.request.urlopen(url, timeout=5) as resp:
                status = int(resp.status)
        except urllib.error.HTTPError as exc:
            status = int(exc.code)
        except Exception as exc:
            error_msg = str(exc)
        entry: Dict[str, Any] = {
            "route": route,
            "status": status,
            "passed": status == 404,
        }
        if error_msg is not None:
            entry["error"] = error_msg
        results.append(entry)
    return results


class QuietStaticHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return


def start_static_server(
    dist_dir: Path, port: int
) -> Tuple[http.server.ThreadingHTTPServer, threading.Thread, str]:
    handler = functools.partial(QuietStaticHandler, directory=str(dist_dir))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    actual_port = server.server_address[1]
    return server, thread, f"http://127.0.0.1:{actual_port}"


def launch_browser(playwright_obj: Any) -> Any:
    try:
        return playwright_obj.chromium.launch(channel="msedge", headless=True)
    except Exception:
        return playwright_obj.chromium.launch(headless=True)


def inspect_view(
    browser: Any,
    base_url: str,
    route: str,
    viewport: Dict[str, int],
    screenshot_path: Path,
    required_images: Tuple[str, ...] = (),
) -> Dict[str, Any]:
    console_errors: List[str] = []
    page_errors: List[str] = []
    http_errors: List[str] = []
    unauthorized_requests: List[str] = []

    context = browser.new_context(viewport=viewport, device_scale_factor=2)
    page = context.new_page()
    page.on(
        "request",
        lambda req: unauthorized_requests.append(req.url)
        if not is_allowed_request_url(req.url, base_url)
        else None,
    )
    page.on(
        "console",
        lambda msg: console_errors.append(msg.text) if msg.type == "error" else None,
    )
    page.on("pageerror", lambda err: page_errors.append(str(err)))
    page.on(
        "response",
        lambda res: http_errors.append(f"{res.status} {res.url}") if res.status >= 400 else None,
    )

    try:
        url = f"{base_url}{route}"
        page.goto(url, wait_until="networkidle", timeout=30000)
        page.wait_for_load_state("load")

        # Capture crisp @2x viewport screenshot at top of page
        screenshot_path.parent.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(screenshot_path), full_page=False)

        # Scroll down so any loading="lazy" images are fetched and decoded before DOM assertions
        page.evaluate(
            """async () => {
                const imgs = Array.from(document.querySelectorAll('img'));
                for (const img of imgs) {
                    img.scrollIntoView({ behavior: 'instant', block: 'center' });
                    if (!img.complete) {
                        await new Promise((resolve) => {
                            img.addEventListener('load', resolve, { once: true });
                            img.addEventListener('error', resolve, { once: true });
                            setTimeout(resolve, 4000);
                        });
                    }
                }
                window.scrollTo(0, 0);
            }"""
        )

        metrics = page.evaluate(
            """() => {
                const scrollWidth = document.documentElement.scrollWidth;
                const innerWidth = window.innerWidth;
                const imgs = Array.from(document.querySelectorAll('img')).map((img) => ({
                    src: img.getAttribute('src') || '',
                    complete: img.complete,
                    naturalWidth: img.naturalWidth,
                    naturalHeight: img.naturalHeight,
                }));
                const brokenImages = imgs.filter((i) => !i.complete || i.naturalWidth <= 0);
                const checkGithubLink = (selector) => {
                    const el = document.querySelector(selector);
                    if (!el) return { present: false, ok: false };
                    const rect = el.getBoundingClientRect();
                    const svg = el.querySelector('svg[aria-hidden="true"]');
                    const svgRect = svg ? svg.getBoundingClientRect() : null;
                    const relTokens = (el.getAttribute('rel') || '').toLowerCase().split(/\\s+/).filter(Boolean);
                    const target = el.getAttribute('target') || '';
                    const ariaLabel = (el.getAttribute('aria-label') || '').trim();
                    const ok = Boolean(
                        rect.width > 0 &&
                        rect.height > 0 &&
                        svgRect &&
                        svgRect.width >= 12 &&
                        svgRect.height >= 12 &&
                        target === '_blank' &&
                        relTokens.includes('noopener') &&
                        relTokens.includes('noreferrer') &&
                        ariaLabel.length > 0
                    );
                    return {
                        present: true,
                        ok,
                        width: Math.round(rect.width * 100) / 100,
                        height: Math.round(rect.height * 100) / 100,
                        svgWidth: svgRect ? Math.round(svgRect.width * 100) / 100 : 0,
                        svgHeight: svgRect ? Math.round(svgRect.height * 100) / 100 : 0,
                        target,
                        rel: relTokens,
                        ariaLabel,
                    };
                };
                const githubHeader = checkGithubLink('header a[href="https://github.com/EthanReedLabs"]');
                const githubFooter = checkGithubLink('footer a[href="https://github.com/EthanReedLabs"]');
                const rssLinks = Array.from(document.querySelectorAll('a[href*="rss" i]')).map(
                    (a) => a.getAttribute('href') || ''
                );
                const rssHeadLinks = Array.from(
                    document.querySelectorAll('link[type="application/rss+xml"]')
                ).map((l) => l.getAttribute('href') || '');
                const navLinks = Array.from(document.querySelectorAll('header nav.site-nav a')).map(
                    (a) => ({
                        text: (a.textContent || '').trim(),
                        href: a.getAttribute('href') || '',
                    })
                );
                const docLang = document.documentElement.lang || '';
                const isZh = docLang.toLowerCase().startsWith('zh');
                const expectedNavTexts = isZh
                    ? ['\u7cfb\u5217\u4e13\u9898', 'GitHub', 'English']
                    : ['Series', 'GitHub', '\u4e2d\u6587'];
                const headerNavOk =
                    navLinks.length === 3 &&
                    navLinks.every((item, idx) => item.text === expectedNavTexts[idx]);
                return {
                    lang: docLang,
                    scrollWidth,
                    innerWidth,
                    horizontalOverflow: scrollWidth > innerWidth,
                    imageCount: imgs.length,
                    images: imgs,
                    brokenImages,
                    headerNav: navLinks,
                    headerNavOk,
                    githubHeader,
                    githubFooter,
                    rssLinks,
                    rssHeadLinks,
                    rssCount: rssLinks.length + rssHeadLinks.length,
                };
            }"""
        )

        img_by_src = {img["src"]: img for img in metrics.get("images", [])}
        required_image_results = [
            {
                "src": req_src,
                "present": req_src in img_by_src,
                "complete": bool(img_by_src.get(req_src, {}).get("complete")),
                "naturalWidth": int(img_by_src.get(req_src, {}).get("naturalWidth", 0)),
                "naturalHeight": int(img_by_src.get(req_src, {}).get("naturalHeight", 0)),
            }
            for req_src in required_images
        ]
        required_images_ok = all(
            item["present"] and item["complete"] and item["naturalWidth"] > 0
            for item in required_image_results
        )

        passed = (
            len(console_errors) == 0
            and len(page_errors) == 0
            and len(http_errors) == 0
            and len(unauthorized_requests) == 0
            and not metrics["horizontalOverflow"]
            and len(metrics["brokenImages"]) == 0
            and required_images_ok
            and bool(metrics.get("headerNavOk"))
            and bool(metrics.get("githubHeader", {}).get("ok"))
            and bool(metrics.get("githubFooter", {}).get("ok"))
            and metrics.get("rssCount", -1) == 0
        )

        return {
            "route": route,
            "viewport": viewport,
            "screenshot": f"screenshots/{screenshot_path.name}",
            "passed": passed,
            "console_errors": console_errors,
            "page_errors": page_errors,
            "http_errors": http_errors,
            "unauthorized_requests": unauthorized_requests,
            "required_images": required_image_results,
            "metrics": metrics,
        }
    finally:
        context.close()


def run_interactions(browser: Any, base_url: str) -> List[Dict[str, Any]]:
    results: List[Dict[str, Any]] = []
    unauthorized_requests: List[str] = []
    context = browser.new_context(
        viewport={"width": 1440, "height": 900},
        device_scale_factor=2,
    )
    page = context.new_page()
    page.on(
        "request",
        lambda req: unauthorized_requests.append(req.url)
        if not is_allowed_request_url(req.url, base_url)
        else None,
    )

    try:
        # Interaction 1: Home EN -> ZH
        unauthorized_requests.clear()
        i1: Dict[str, Any] = {"name": "home_en_to_zh", "passed": False}
        try:
            page.goto(f"{base_url}/", wait_until="networkidle", timeout=30000)
            page.locator('[data-testid="lang-switch"]').first.click()
            page.wait_for_url("**/zh/", timeout=10000)
            lang_attr = page.evaluate("() => document.documentElement.lang || ''")
            i1["url"] = page.url
            i1["lang"] = lang_attr
            i1["unauthorized_requests"] = list(unauthorized_requests)
            i1["passed"] = (
                page.url.endswith("/zh/")
                and lang_attr.lower().startswith("zh")
                and len(unauthorized_requests) == 0
            )
        except Exception as exc:
            i1["error"] = str(exc)
        results.append(i1)

        # Interaction 2: Part 10 EN -> Part 11 EN next-link navigation
        unauthorized_requests.clear()
        i2: Dict[str, Any] = {"name": "p10_en_to_p11_en_next_link", "passed": False}
        try:
            page.goto(f"{base_url}{P10_EN_ROUTE}", wait_until="networkidle", timeout=30000)
            next_link = page.locator(".series-link-card--next").first
            next_link.scroll_into_view_if_needed()
            next_link.click()
            page.wait_for_url(f"**{P11_EN_ROUTE}", timeout=10000)
            lang_attr = page.evaluate("() => document.documentElement.lang || ''")
            i2["url"] = page.url
            i2["lang"] = lang_attr
            i2["unauthorized_requests"] = list(unauthorized_requests)
            i2["passed"] = (
                page.url.endswith(P11_EN_ROUTE)
                and lang_attr.lower().startswith("en")
                and len(unauthorized_requests) == 0
            )
        except Exception as exc:
            i2["error"] = str(exc)
        results.append(i2)

        # Interaction 3: Part 10 ZH -> Part 11 ZH next-link navigation
        unauthorized_requests.clear()
        i3: Dict[str, Any] = {"name": "p10_zh_to_p11_zh_next_link", "passed": False}
        try:
            page.goto(f"{base_url}{P10_ZH_ROUTE}", wait_until="networkidle", timeout=30000)
            next_link = page.locator(".series-link-card--next").first
            next_link.scroll_into_view_if_needed()
            next_link.click()
            page.wait_for_url(f"**{P11_ZH_ROUTE}", timeout=10000)
            lang_attr = page.evaluate("() => document.documentElement.lang || ''")
            i3["url"] = page.url
            i3["lang"] = lang_attr
            i3["unauthorized_requests"] = list(unauthorized_requests)
            i3["passed"] = (
                page.url.endswith(P11_ZH_ROUTE)
                and lang_attr.lower().startswith("zh")
                and len(unauthorized_requests) == 0
            )
        except Exception as exc:
            i3["error"] = str(exc)
        results.append(i3)

        # Interaction 4: Part 11 EN <-> ZH language switch round-trip
        unauthorized_requests.clear()
        i4: Dict[str, Any] = {"name": "p11_en_zh_roundtrip", "passed": False}
        try:
            page.goto(f"{base_url}{P11_EN_ROUTE}", wait_until="networkidle", timeout=30000)
            page.locator('[data-testid="lang-switch"]').first.click()
            page.wait_for_url(f"**{P11_ZH_ROUTE}", timeout=10000)
            zh_url = page.url
            zh_lang = page.evaluate("() => document.documentElement.lang || ''")

            page.locator('[data-testid="lang-switch"]').first.click()
            page.wait_for_url(f"**{P11_EN_ROUTE}", timeout=10000)
            en_url = page.url
            en_lang = page.evaluate("() => document.documentElement.lang || ''")

            i4["zh_url"] = zh_url
            i4["zh_lang"] = zh_lang
            i4["en_url"] = en_url
            i4["en_lang"] = en_lang
            i4["unauthorized_requests"] = list(unauthorized_requests)
            i4["passed"] = (
                zh_url.endswith(P11_ZH_ROUTE)
                and zh_lang.lower().startswith("zh")
                and en_url.endswith(P11_EN_ROUTE)
                and en_lang.lower().startswith("en")
                and len(unauthorized_requests) == 0
            )
        except Exception as exc:
            i4["error"] = str(exc)
        results.append(i4)

        # Interaction 5: Part 11 Lightbox open + Escape close
        unauthorized_requests.clear()
        i5: Dict[str, Any] = {"name": "p11_lightbox_open_and_esc_close", "passed": False}
        try:
            page.goto(f"{base_url}{P11_EN_ROUTE}", wait_until="networkidle", timeout=30000)
            article_img = page.locator(".prose img, article img").first
            article_img.scroll_into_view_if_needed()
            article_img.click()

            modal = page.locator('[data-testid="lightbox-modal"]')
            modal.wait_for(state="visible", timeout=5000)
            modal_img_ok = page.evaluate(
                """() => {
                    const img = document.querySelector('[data-testid="lightbox-modal"] img');
                    return Boolean(img && img.complete && img.naturalWidth > 0);
                }"""
            )
            page.keyboard.press("Escape")
            modal.wait_for(state="hidden", timeout=5000)
            is_hidden_after_esc = not modal.is_visible()

            i5["modal_img_loaded"] = modal_img_ok
            i5["closed_on_escape"] = is_hidden_after_esc
            i5["unauthorized_requests"] = list(unauthorized_requests)
            i5["passed"] = bool(
                modal_img_ok and is_hidden_after_esc and len(unauthorized_requests) == 0
            )
        except Exception as exc:
            i5["error"] = str(exc)
        results.append(i5)

        # Interaction 6: Part 11 Code copy button triggers data-copied="true"
        unauthorized_requests.clear()
        i6: Dict[str, Any] = {"name": "p11_code_copy_button", "passed": False}
        try:
            copy_btn = page.locator('[data-testid="copy-code-btn"]').first
            copy_btn.scroll_into_view_if_needed()
            copy_btn.click()
            page.wait_for_function(
                """() => {
                    const btn = document.querySelector('[data-testid="copy-code-btn"]');
                    return Boolean(btn && btn.getAttribute('data-copied') === 'true');
                }""",
                timeout=5000,
            )
            copied_attr = copy_btn.get_attribute("data-copied")
            i6["data_copied"] = copied_attr
            i6["unauthorized_requests"] = list(unauthorized_requests)
            i6["passed"] = copied_attr == "true" and len(unauthorized_requests) == 0
        except Exception as exc:
            i6["error"] = str(exc)
        results.append(i6)
    finally:
        context.close()

    return results


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    default_blog_dir = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Verify built Astro dist/ with Playwright screenshots and causal DOM assertions."
    )
    parser.add_argument(
        "--dist-dir",
        default=str(default_blog_dir / "dist"),
        help="Path to built static dist/ directory.",
    )
    parser.add_argument(
        "--screenshot-dir",
        default=str(default_blog_dir / ".harness-traces" / "screenshots"),
        help="Directory to store @2x verification PNG screenshots.",
    )
    parser.add_argument(
        "--report-json",
        default=str(default_blog_dir / ".harness-traces" / "playwright-report.json"),
        help="Path to write structured JSON verification report.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=43291,
        help="Localhost port for in-process static server (default: 43291).",
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    dist_dir = Path(args.dist_dir).resolve()
    screenshot_dir = Path(args.screenshot_dir).resolve()
    report_path = Path(args.report_json).resolve()

    if not dist_dir.is_dir():
        print(f"ERROR: dist directory does not exist: {dist_dir}", file=sys.stderr)
        return 2

    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        print(f"ERROR: playwright.sync_api is required: {exc}", file=sys.stderr)
        return 2

    views_spec = (
        ("/", {"width": 1440, "height": 900}, "home-en-desktop-1440x900-2x.png", ()),
        ("/zh/", {"width": 1440, "height": 900}, "home-zh-desktop-1440x900-2x.png", ()),
        (
            P11_EN_ROUTE,
            {"width": 1440, "height": 900},
            "p11-en-desktop-1440x900-2x.png",
            P11_REQUIRED_IMAGES,
        ),
        (
            P11_EN_ROUTE,
            {"width": 390, "height": 844},
            "p11-en-mobile-390x844-2x.png",
            P11_REQUIRED_IMAGES,
        ),
        (
            P11_ZH_ROUTE,
            {"width": 1440, "height": 900},
            "p11-zh-desktop-1440x900-2x.png",
            P11_REQUIRED_IMAGES,
        ),
        (
            P11_ZH_ROUTE,
            {"width": 390, "height": 844},
            "p11-zh-mobile-390x844-2x.png",
            P11_REQUIRED_IMAGES,
        ),
        (
            "/en/posts/overview-plugin-plus-bot/",
            {"width": 1440, "height": 900},
            "post-en-desktop-1440x900-2x.png",
            (),
        ),
        (
            "/zh/posts/overview-plugin-plus-bot/",
            {"width": 390, "height": 844},
            "post-zh-mobile-390x844-2x.png",
            (),
        ),
    )

    server, thread, base_url = start_static_server(dist_dir, args.port)
    try:
        rss_404_results = check_rss_404(base_url)
        with sync_playwright() as p:
            browser = launch_browser(p)
            try:
                view_results = [
                    inspect_view(
                        browser=browser,
                        base_url=base_url,
                        route=route,
                        viewport=viewport,
                        screenshot_path=screenshot_dir / filename,
                        required_images=required_images,
                    )
                    for route, viewport, filename, required_images in views_spec
                ]
                interaction_results = run_interactions(browser, base_url)
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)

    all_passed = (
        all(v["passed"] for v in view_results)
        and all(i["passed"] for i in interaction_results)
        and all(r["passed"] for r in rss_404_results)
    )
    report = {
        "ok": all_passed,
        "base_url": base_url,
        "views": view_results,
        "interactions": interaction_results,
        "rss_404_checks": rss_404_results,
    }

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    if all_passed:
        print(
            f"[PASS] playwright_verify: {len(view_results)} views + "
            f"{len(interaction_results)} interactions + "
            f"{len(rss_404_results)} RSS-404 checks passed -> {report_path}"
        )
        return 0

    print(f"[FAIL] playwright_verify: checks failed (see {report_path})", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
