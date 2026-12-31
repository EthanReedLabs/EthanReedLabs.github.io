---
title: "From L3 Engineering Control System to L4 Self-Compiling Engineering OS: A 5.5-Day / 134-Task Empirical Before-and-After Study"
subtitle: "When my multi-agent control plane hit the ceiling of manual L3 rule authoring and post-mortem patching, how I compiled recurring defects into zero-token Recipe CLIs, locked non-regression with bidirectional ratchets and synthetic blind heldouts, and audited 5.5 days / 134 live production tasks to report both a 99.6% streaming EOF collapse and honest misses in FPY volatility and single-dispatch cold recomputations."
description: "When my multi-agent control plane hit the ceiling of manual L3 rule authoring and post-mortem patching, how I compiled recurring defects into zero-token Recipe CLIs, locked..."
lang: "en"
slug: "l3-to-l4-empirical-before-after"
translationKey: "sulde-series-10"
pubDate: 2026-12-31
series: "3-Plane Multi-Agent Control Plane & Sulde"
seriesOrder: 10
tags:
  - "l4-engineering-os"
  - "recipe-compiler"
  - "blind-heldout"
  - "bidirectional-ratchet"
  - "empirical-study"
author: "EthanReedLabs"
readingTimeMinutes: 22
draft: false
heroImage: "/images/posts/p10-fig1-l3-control-to-l4-self-compiling-os-styleC.png"
---

> **Public Abstraction and Empirical Baseline**: Following the redaction contract across this series, I map my private local control-plane directory to `.harness/` and anonymize active business repositories by engineering role as the control-plane repo, the tri-host sidecar plugin repo, the public static blog repo, the six-layer embedded hardware repo, the web portal repo, and the upstream orchestrator repo. Every number and comparison below is computed directly offline with zero mental math from primary archived artifacts: the sealed Before baseline at `2026-12-25 22:23` (UTC+8, telemetry row `#200`) and the subsequent `~5.5` calendar days through `2026-12-31` (`4.99` active telemetry days across rows `#201` through `#334` covering `134` closed tasks, `4.5x` the original `>= 30` sample floor, paired with `5` complete BJT daily quality and FinOps ledgers from `2026-12-26` through `2026-12-30` spanning `124` closed tasks, `460` sessions, `17,708` model calls, and `3,524.59M` gross tokens). The six-boundary comment guard and the five domain-agnostic hard rulers with dual heterogeneous blind audits are documented in [Part 8 (When Shift-Left Guardrails Overfire)](/en/posts/when-shift-left-guardrails-overfire/) and [Part 9 (Zero Domain Intuition Against Fluent AI)](/en/posts/five-rulers-and-dual-blind-audit/) and are intentionally left out of scope here.

---

## 1. Sealing the Before Baseline and Confronting the Structural Ceiling of an L3 Control Plane

By `2026-12-25 22:23` (UTC+8, sealed at telemetry row `#200`), my multi-agent engineering stack already operated as a complete L3 engineering control system. It ran a resident microkernel, a three-tier heterogeneous role matrix, clean-context `Gate 2` independent blind audits, a shift-left `pre-audit` check, and cross-project FinOps ledgers. Laying the sealed Before baseline flat on a table, however, exposed the structural ceiling of L3 immediately. On the `12-25` cutover day, the fleet closed `33` tasks with a first-pass yield (`FPY`) of **`51.5%`** (`17/33`), consuming `4,616` model calls and `831.9M` gross tokens. Although surface KV cache hit rate read `94.89%`, marginal non-cache burn still reached **`52.44M`** (**`1.59M`** per closed task). Beneath the surface, raw structured streaming `EOF` failures hit **`846`** (`466` unique `EOF`s after paired-echo deduplication), while the manual telemetry table recorded only **`18`**, with `503/429` rate-limit errors at just `1`. Widening the lens to the full `#1` through `#200` Before history (`19.08` days, `200` closed tasks), the `181` `role_matrix` tasks carried a **`49.72%`** rework rate (`90/181`, roughly `49.7%`), averaged **`2.65`** worker instances per task (peak `7`), and logged manual `EOF` incidents across **`13.5%`** (`27/200`) of tasks, while the number of compiled `0-Token Recipe CLIs` stood strictly at **`0`**.

Those figures exposed two structural bottlenecks inherent to L3 governance. The first bottleneck is **governance entropy under manual rule patching**: whenever production broke or a blind audit surfaced a recurring failure mode, I translated the post-mortem into another prose instruction or another standalone helper script. Over consecutive delivery waves, synchronized runtime Python code inside the control plane swelled to a pre-slimming peak (`2026-12-29`, telemetry `#305`) of **`37`** files and **`35,494`** lines (including `14` test modules totaling `11,738` lines accidentally mirrored into the live runtime directory), pushing past my `28,200`-line maintainability ceiling while resident prompt headroom shrank to a few hundred bytes across the core instruction files. Every additional prose admonition diluted model attention further while increasing per-turn prefix volume instead of making verification cheaper, faster, or more reproducible across repositories.

The second bottleneck is the **missing compilation stage and bidirectional lock in the feedback loop**: an L3 system detects defects accurately yet fails to compile high-frequency mechanical failures into parameterized, zero-token, replayable deterministic CLIs. Even when a new check lands manually, L3 lacks a synthetic blind heldout suite to verify zero-drift accuracy across repeated executions, a bidirectional ratchet binding quality floors alongside code-size ceilings so governance itself cannot bloat silently, and a pre-audit zero-mental-math gate that prevents language models from fabricating summary totals or out-of-range line citations. Moving from L3 to an L4 self-compiling engineering OS required wiring one closed loop across five deterministic links: telemetry ledger, pattern mining into `0-Token Recipe CLIs`, synthetic blind heldouts with tournament promotion, bidirectional scalar and complexity ratchets, and a fail-closed `facts.json` gate, followed by an unfiltered empirical evaluation that reports both real wins and real misses.

---

## 2. The L4 Self-Compiling Loop and Two Hardened Standard-Library Slices

### 2.1 Compiling Telemetry Patterns Into Zero-Token Recipe CLIs

The concrete failure scene repeated across repositories around `2026-12-25`: a large share of rework clustered inside three purely mechanical defect families. Bilingual engineering posts and derived files drifted out of SHA-256 and line-count conservation (`spec_drift`); JSON schemas and CLI boundary flags broke on strict boolean or empty-value parsing (`schema_contract`); and authors submitted work for blind audit without running or recording targeted unit-test evidence (`missing_test`). Under L3, each recurrence forced a high-effort `gemini-4-neon-xhigh` auditor to re-read an entire artifact bundle, burn hundreds of thousands of tokens writing a rejection, and dispatch a fresh coding round, only for the same defect class to reappear in another repository the next afternoon. Worse yet, repeating those manual rejections blurred the distinction between mechanical oversight and deep architectural risk, inflating Gate 2 turnaround times across unrelated delivery tracks.

The underlying mechanism turns `.harness/telemetry.tsv` into a compiler frontend. I built a pure standard-library offline miner and recipe compiler (`trace_to_tool.py`) that scans `285` historical telemetry rows (`281` successful rows), canonicalizes repository aliases and workflow classifiers, retains only recurring patterns with frequency `>= 3` (`27` mined candidates), and ranks them deterministically by `roi_score = freq * (1.0 + 0.35 * avg_swarms + 0.5 * retry_rate + 0.25 * eof_rate)`. The top **`3`** cross-repo defect clusters (ranking `#1`, `#2`, and `#5` overall among the `27` mined candidates) compiled cleanly into offline, read-only, zero-token CLI gates: `spec_drift_conservation_gate` (`14` historical occurrences, `3.29` avg swarms, `50.0%` retry rate, `7.14%` EOF rate, `roi_score = 33.87`, `8.22 ms` in-process / `115.1 ms` cold subprocess), `missing_test_evidence_gate` (`11` occurrences, `4.09` avg swarms, `63.64%` retry rate, `27.27%` EOF rate, `roi_score = 31.0`, `20.25 ms` in-process / `139.9 ms` cold subprocess), and `schema_contract_boundary_gate` (`10` occurrences, `3.3` avg swarms, `30.0%` retry rate, `10.0%` EOF rate, `roi_score = 23.3`, `9.90 ms` in-process / `127.3 ms` cold subprocess). Each recipe ships alongside its own pure-ASCII specification file and central `registry.json` manifest so downstream control-plane verifiers can audit version, read-only safety, and zero-token compliance without parsing prose.

Before locking that architecture, I evaluated and eliminated two seemingly cleverer alternatives. The first rejected alternative let an agent synthesize ad-hoc verification scripts on the fly inside each task; its cost was repeated model burn, drifting check semantics from run to run, and unreviewed regex exemptions leaking into mainline whenever an author rushed to clear a deadline. The second rejected alternative permitted compiled recipes to auto-mutate business repositories for one-click remediation; its cost was collapsing a read-only audit boundary into an implicit writer capable of corrupting active worktrees, bypassing human review, or colliding with host sandboxes. Every compiled L4 recipe therefore locks `zero_token: true`, `read_only_safe: true`, pure ASCII schema keys, and fail-closed prechecks covering directory readability and zero residual `.pyc` bytecode, emitting strictly diagnostic pure-ASCII JSON and a non-zero exit code on violation without mutating a single byte inside any target repository.

The `83`-line pure standard-library Python slice below implements the deterministic telemetry pattern miner and pure-ASCII `recipe-spec-v1` compiler. Notice how every identifier and numeric counter rejects non-string types, Python booleans (since `isinstance(True, int)` evaluates true in Python and `str(True)` would otherwise coerce silently), negative values, zero-swarm rows, and non-finite floating-point scores fail-closed, while the schema compiler validates recursive ASCII identifier hygiene across nested caller-supplied `extra_prechecks` and rollback hooks before returning a specification. Its explicit failure boundary is equally clear: it compiles recurring structural gates from historical logs and cannot synthesize novel domain assertions or physical tolerances for open-ended engineering tasks.

```python
from __future__ import annotations

import math
from collections.abc import Mapping, Sequence

_ASCII_ID = frozenset("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_")


def _is_ascii_key(key: str) -> bool:
    return bool(key) and (key[0].isalpha() or key[0] == "_") and all(ch in _ASCII_ID for ch in key)


def _bad_ascii_keys(node: object, path: str = "$") -> list[str]:
    if isinstance(node, Mapping):
        bad = [f"{path}.{k!r}" for k in node if not isinstance(k, str) or not _is_ascii_key(k)]
        for k, v in node.items():
            bad.extend(_bad_ascii_keys(v, f"{path}.{k}"))
        return bad
    if isinstance(node, list):
        return [b for i, item in enumerate(node) for b in _bad_ascii_keys(item, f"{path}[{i}]")]
    return []


def mine_recipe_candidates(rows: Sequence[Mapping[str, object]], min_frequency: int = 3, top_k: int = 3) -> list[dict[str, object]]:
    if isinstance(rows, (str, bytes)) or not isinstance(rows, Sequence):
        raise TypeError("rows must be a sequence of mappings")
    if isinstance(min_frequency, bool) or not isinstance(min_frequency, int) or min_frequency < 1:
        raise ValueError("min_frequency must be int >= 1")
    if isinstance(top_k, bool) or not isinstance(top_k, int) or top_k < 1:
        raise ValueError("top_k must be int >= 1")
    buckets: dict[str, dict[str, float]] = {}
    for row in rows:
        if not isinstance(row, Mapping):
            raise TypeError("each row must be a mapping")
        raw_pid, raw_rt = row.get("pattern_id"), row.get("redteam")
        if not isinstance(raw_pid, str) or not _is_ascii_key(raw_pid.strip()):
            raise ValueError(f"invalid pattern_id: {raw_pid!r}")
        if not isinstance(raw_rt, str) or raw_rt.strip().lower() != "pass":
            continue
        retries, eofs, swarms = row.get("retries", 0), row.get("eofs", 0), row.get("swarms", 1)
        for name, val in (("retries", retries), ("eofs", eofs), ("swarms", swarms)):
            if isinstance(val, bool) or not isinstance(val, int) or val < 0:
                raise ValueError(f"{name} must be non-negative int")
        if swarms < 1:
            raise ValueError("swarms must be >= 1")
        acc = buckets.setdefault(raw_pid.strip(), {"freq": 0.0, "rework": 0.0, "eof_hit": 0.0, "swarms": 0.0})
        acc["freq"] += 1.0
        acc["rework"] += 1.0 if retries >= 1 else 0.0
        acc["eof_hit"] += 1.0 if eofs >= 1 else 0.0
        acc["swarms"] += float(swarms)
    ranked: list[dict[str, object]] = []
    for pid, acc in buckets.items():
        freq = int(acc["freq"])
        if freq < min_frequency:
            continue
        retry_rate, eof_rate, avg_swarms = round(acc["rework"] / freq, 4), round(acc["eof_hit"] / freq, 4), round(acc["swarms"] / freq, 2)
        roi_score = round(freq * (1.0 + 0.35 * avg_swarms + 0.5 * retry_rate + 0.25 * eof_rate), 2)
        if not math.isfinite(roi_score):
            raise ValueError("non-finite roi_score")
        ranked.append({"pattern_id": pid, "frequency": freq, "retry_rate": retry_rate, "eof_rate": eof_rate, "avg_swarms": avg_swarms, "roi_score": roi_score})
    ranked.sort(key=lambda x: (-float(x["roi_score"]), -int(x["frequency"]), str(x["pattern_id"])))
    return ranked[:top_k]


def compile_recipe_spec(candidate: Mapping[str, object], defect_category: str, extra_prechecks: Sequence[Mapping[str, object]] = ()) -> dict[str, object]:
    if not isinstance(candidate, Mapping) or isinstance(extra_prechecks, (str, bytes)) or not isinstance(extra_prechecks, Sequence):
        raise TypeError("candidate must be a mapping and extra_prechecks a sequence")
    raw_pid = candidate.get("pattern_id")
    if not isinstance(raw_pid, str) or not isinstance(defect_category, str):
        raise ValueError("pattern_id and defect_category must be str")
    pid, cat = raw_pid.strip(), defect_category.strip()
    if not _is_ascii_key(pid) or not _is_ascii_key(cat):
        raise ValueError("pattern_id and defect_category must be ASCII identifiers")
    if any(not isinstance(c, Mapping) for c in extra_prechecks):
        raise TypeError("each extra_precheck must be a mapping")
    spec: dict[str, object] = {
        "schema_version": "recipe-spec-v1", "pattern_id": pid, "defect_category": cat, "zero_token": True, "read_only_safe": True,
        "idempotent_prechecks": [{"check_id": "zero_pyc_hygiene", "fail_closed": True}, *(dict(c) for c in extra_prechecks)],
        "rollback_hooks": [{"hook_id": "noop_readonly_guard", "read_only_safe": True}],
    }
    if _bad_ascii_keys(spec):
        raise ValueError("non-ASCII schema key detected")
    return spec
```

### 2.2 Bidirectional Ratchets, Synthetic Blind Heldouts, and the Zero-Mental-Math `facts.json` Gate

The second failure scene emerged inside the control plane itself. As new checks and reports accumulated, a read-only audit revealed that synchronized runtime Python code had grown to **`37`** files and **`35,494`** lines, inflated by `14` test modules (`11,738` lines) erroneously mirrored into the live runtime folder. Simultaneously, multiple blind-audit rejections exposed language models fabricating out-of-range line citations, mis-summing arithmetic totals in prose, or leaving unexpanded placeholders in reports. Worse still, during a six-layer hardware Stage 0 review, a static exemption embedded inside a custom verification script masked a copper bridge colliding with a ground pad until Round 2 blind review caught it.

The L4 mechanism binds three interlocking deterministic locks. First comes the **synthetic blind heldout corpus and anti-tamper tournament** (`.harness/heldout/`): I built `22` synthetic blind test cases covering all `3` compiled recipes (`6` positive and negative cases each) plus `comment_guard` (`4` cases), enforcing **`100.0%`** accuracy with **`0.0%`** drift across `3` repeated runs. The tournament evaluator (`tournament_eval.py`) anchors against a trusted baseline SHA and forbids assertion reduction (`forbid_assertion_reduction: true`, climbing from `253` baseline assertions to `260`), promoting `l4-recipes-v1` at **`87.556`** over the **`71.5`** baseline. Second comes the **bidirectional ratchet** (`.harness/ratchet/`): `scalar_baseline.json` locks accuracy floors and latency ceilings (`comment_guard <= 50 ms` measured `29.0 ms`, `pre-audit <= 500 ms` measured `120.0 ms`, and cold subprocess recipe latency `115.1 to 139.9 ms` well inside the `500 ms` cap), while `py_complexity_baseline.json` pushes back from the opposite direction against code bloat. Stripping the `14` misplaced runtime tests and decomposing monoliths cut synchronized runtime Python by **`-12,205`** lines from `37` files / `35,494` lines down to **`25`** files / **`23,289`** lines (latest steady state **`23,298 / 23,350`** cap, `runtime_test_files == 0`), while pinning line and AST statement ceilings on `5` core modules. Third comes the **zero-mental-math `facts.json` gate and frozen release fast path**: `quality_ledger.py pre-audit` validates every file reference, line span, placeholder absence, and boolean `totals_checks` entry in `<TRACE_DIR>/facts.json` before Gate 2 submission, while zero-edit fast-forward merges run `frozen-release-check` in **`57 s`** (`fallback_to_full_gate2 = false`) instead of repeating a full multi-minute blind audit on already sealed commits.

I rejected two seductive shortcuts here. The first was a one-way accuracy scorecard without runtime LOC or assertion-count ceilings, which invites reward hacking by deleting old tests or appending sprawling patches to pass a single new benchmark. The second was allowing static exemption switches inside verification scripts, which already proved lethal during hardware clearance checks when a single bypassed coordinate hid a real copper-to-ground collision. The `83`-line pure standard-library Python slice below implements both the bidirectional ratchet evaluator and the offline fail-closed `facts.json` verifier. In the ratchet evaluator, any accuracy drop below floor, non-zero multi-run drift, negative or over-budget latency, assertion-count regression, misplaced runtime test file, or runtime LOC overflow immediately returns `ok: False` with explicit machine-readable error codes. In the `facts.json` verifier, placeholder tokens are hunted recursively across nested keys and strings, every cited `file:start-end` range is checked against real file line counts, and every `totals_checks` entry must evaluate strictly true with zero contradictory flags. Its explicit failure boundary is that it proves cited line spans exist and declared totals checks evaluate true, yet it cannot verify whether a human chose the right statistical denominator upstream.

```python
from __future__ import annotations

import math
import re
from collections.abc import Mapping

_PLACEHOLDER_RE = re.compile(r"\b(?:" + "|".join(("TB" + "D", "TO" + "DO", "FIX" + "ME")) + r")\b", re.IGNORECASE)
_REF_RE = re.compile(r"^(.+?):(\d+)(?:-(\d+))?$")
_BOOL_KEYS = ("ok", "passed", "equal", "match")


def _finite(val: object, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(float(val)):
        raise ValueError(f"{name} must be finite")
    return float(val)


def _nonneg_int(val: object, name: str) -> int:
    if isinstance(val, bool) or not isinstance(val, int) or val < 0:
        raise ValueError(f"{name} must be non-negative int")
    return val


def evaluate_bidirectional_ratchet(baseline: Mapping[str, object], candidate: Mapping[str, object]) -> dict[str, object]:
    errors: list[str] = []
    if _finite(candidate.get("heldout_accuracy_pct"), "heldout_accuracy_pct") < _finite(baseline.get("heldout_accuracy_min_pct"), "heldout_accuracy_min_pct"):
        errors.append("heldout_accuracy_below_floor")
    if _finite(candidate.get("accuracy_drift_pct"), "accuracy_drift_pct") != 0.0:
        errors.append("nonzero_accuracy_drift")
    lat = _finite(candidate.get("avg_recipe_latency_ms"), "avg_recipe_latency_ms")
    if lat < 0.0 or lat > _finite(baseline.get("recipe_latency_budget_ms"), "recipe_latency_budget_ms"):
        errors.append("recipe_latency_budget_exceeded")
    if _nonneg_int(candidate.get("assertions_count"), "candidate.assertions_count") < _nonneg_int(baseline.get("assertions_count"), "baseline.assertions_count"):
        errors.append("assertion_count_reduced")
    if _nonneg_int(candidate.get("runtime_test_files"), "runtime_test_files") != 0:
        errors.append("runtime_test_files_nonzero")
    if _nonneg_int(candidate.get("synced_prod_loc"), "synced_prod_loc") > _nonneg_int(baseline.get("max_synced_prod_loc"), "max_synced_prod_loc"):
        errors.append("synced_prod_loc_exceeded")
    return {"ok": len(errors) == 0, "errors": errors}


def _find_placeholders(node: object, path: str = "$") -> list[str]:
    if isinstance(node, str):
        return [path] if _PLACEHOLDER_RE.search(node) else []
    if isinstance(node, Mapping):
        hits = [f"{path}.{k}" for k in node if isinstance(k, str) and _PLACEHOLDER_RE.search(k)]
        for k, v in node.items():
            hits.extend(_find_placeholders(v, f"{path}.{k}"))
        return hits
    if isinstance(node, list):
        return [h for i, item in enumerate(node) for h in _find_placeholders(item, f"{path}[{i}]")]
    return []


def verify_facts_ledger(payload: Mapping[str, object], file_line_counts: Mapping[str, int]) -> dict[str, object]:
    if not isinstance(payload, Mapping):
        raise TypeError("payload must be a mapping")
    errors: list[str] = [f"placeholder:{p}" for p in _find_placeholders(payload)]
    refs = payload.get("file_refs")
    if not isinstance(refs, list) or not refs:
        errors.append("missing_or_empty_file_refs")
    else:
        for idx, entry in enumerate(refs):
            m = _REF_RE.match(entry.strip()) if isinstance(entry, str) else None
            if not m:
                errors.append(f"invalid_file_ref:{idx}")
                continue
            rel, lo, hi = m.group(1), int(m.group(2)), int(m.group(3) or m.group(2))
            max_ln = file_line_counts.get(rel)
            if not isinstance(max_ln, int) or isinstance(max_ln, bool) or max_ln < 1:
                errors.append(f"missing_file:{rel}")
            elif not (1 <= lo <= hi <= max_ln):
                errors.append(f"line_out_of_range:{rel}:{lo}-{hi}>{max_ln}")
    tc = payload.get("totals_checks")
    if not isinstance(tc, Mapping) or not tc:
        errors.append("missing_or_empty_totals_checks")
    else:
        for k, v in tc.items():
            keys = [bk for bk in _BOOL_KEYS if isinstance(v, Mapping) and bk in v]
            if v is True or (keys and all(v[bk] is True for bk in keys)):
                continue
            errors.append(f"totals_check_failed:{k}")
    return {"ok": len(errors) == 0, "errors": errors}
```

![Closed-loop architecture contrast between L3 Engineering Control System and L4 Self-Compiling Engineering OS](/images/posts/p10-fig1-l3-control-to-l4-self-compiling-os-styleC.png)

---

## 3. The 5.5-Day / 134-Task Empirical Before-and-After Ledger: Where the Real Breakthroughs Landed

Before reading the scorecard, one calendar disclosure belongs up front. My original plan was to wait a full `7` calendar days after sealing the Before baseline before evaluating L4. By the `2026-12-31` cutoff, the actual calendar elapsed span is **`~5.5`** days (from the `2026-12-25 22:23` BJT cutover to `2026-12-31`, spanning `4.99` active telemetry execution days across rows `#201` through `#334` and `5` complete BJT daily quality and FinOps ledgers from `2026-12-26` through `2026-12-30`). Even though the calendar span sits shy of `7` full days, the fleet completed **`134`** real production deliveries across six active business lines (`4.5x` the original `>= 30` statistical floor), providing a dense, realistic live workload rather than a toy benchmark.

| Empirical Dimension | Before Baseline (`12-25` Cutover / `#1..#200`) | Full After Window (`#201..#334` / `12-26..30`) | Post-Stabilization 3 Days (`12-28..30`) | Empirical Verdict |
| :--- | :---: | :---: | :---: | :--- |
| **Sample and Span** | `33` tasks/day / `200` historical (`19.08` d) | `134` tasks (`4.99` active d) / `5`-day ledger `124` | `57` tasks (`8 + 26 + 23`) | `4.5x` sample floor; `~5.5` calendar days |
| **Daily Structured `EOF`** | `466` dedup (`846` raw, `18` manual) | `651` across `5` days (`534 -> 111 -> 0 -> 2 -> 4`) | **`2.0`/day avg** (`6` total) | **Breakthrough**: daily `EOF` down **`99.6%`** |
| **High-Anomaly Sessions and Waste** | `12-25` full-day baseline `28` sessions / `10.77M` (`18.6%`) | `40` sessions / `35.60M` (`12-26` transition peak `19` / `24.38M`, `30.2%`); direct failed `8.476M` | **`0` sessions** / `0.00M` (direct `0.023M`) | **Breakthrough**: high-anomaly burn cleared |
| **`503/429` Rate-Limit Errors** | `1` | **`0`** across `17,708` calls | **`0`** across `5,912` calls | **Zero rate-limit failures** |
| **Mean Swarms per Task** | `2.65` (peak `7`) | **`1.19`** (peak `4`, `-55.1%`) | `1.00 / 1.00 / 1.04` | **Breakthrough**: blast radius cut in half |
| **Manual Telemetry `EOF` Task Rate** | `13.5%` (`27/200`, `42` total) | **`4.48%`** (`6/134`, `11` total) | `2` (`0` on `12-30`) | Task-level stream drops down **`66.8%`** |
| **Non-Cache Burn / Closed Task** | `1.59M` (`52.44M / 33`) | `1.81M` (`223.99M / 124`, pulled up by `12-26`) | **`1.39M`** (`1.24 / 1.38 / 1.45M`) | Steady state **`-12.6%`** vs base, **`-45.1%`** vs peak |
| **First-Pass Yield (`FPY`)** | `51.5%` day / `role_matrix` rework `49.72%` | `5`-day `56.45%` / `role_matrix` rework `45.74%` | `75.0% -> 53.8% -> 47.8%` | **Missed `70%` goal**; hardware tasks pulled `12-30` |
| **Gate 2 `P0` Interceptions** | Caught post-hoc in blind audit | `19` `P0`s in `110` runs (`4 / 14 / 1 / 0 / 0`) | **`0` `P0`s** in `45` runs (`12-29..30`) | **Breakthrough**: severe defects shifted left |
| **L4 Compiled Assets and Footprint** | `0` recipes / pre-slimming peak (`12-29` `#305`) `37` files `35,494` LOC | `3` zero-token recipes / `22/22` heldout `100.0%` | **`25` files `23,298 / 23,350` LOC** | Net **`-12,205`** LOC trimmed; `0` runtime tests |

Disaggregating the five-day ledger reveals four unmistakable engineering breakthroughs that survived adversarial scrutiny. Across all `110` scanned blind-audit runs from `2026-12-26` through `2026-12-30`, structured defect clustering logged `19` `P0` and `84` `P1` interceptions (`103` total): `spec_drift` (`47`), `schema_contract` (`21`), `redaction_leak` (`14`), `env_guardrail` (`14`), `visual_slop` (`5`), `missing_test` (`1`), and `domain_physics` (`1`), with `0` `eof_truncation` findings. That empirical distribution confirms why compiling `spec_drift` and `schema_contract` first yielded immediate leverage. The sharpest breakthrough is the **cliff-drop collapse in structured streaming `EOF`s and high-anomaly token waste**. Around the transition boundary, `12-25` (`466` deduped `EOF`s) and `12-26` (`534` `EOF`s, `19` high-anomaly sessions burning `24.38M` non-cache or `30.2%`, and `7.851M` in direct failed-call waste) still reflected pre-stabilization momentum. As single-worker scoping, sliced file edits, and shift-left L4 gates took effect through `12-27` (`111` `EOF`s, `21` high-anomaly sessions burning `11.22M`), structured `EOF` counts across `12-28`, `12-29`, and `12-30` plunged to **`0`**, **`2`**, and **`4`** respectively (a `2.0`/day steady-state average, down **`99.6%`** from `466`). High-anomaly sessions stayed at **`0`** for three consecutive full days (`0 / 0 / 0`), direct failed-call waste collapsed from `7.851M` down to `0.000M`, `0.003M`, and `0.020M`, and `503/429` rate-limit errors stayed strictly at **`0`** across all `17,708` five-day calls.

The second breakthrough is **worker fan-out and blast-radius compression**. Across Before rows `#1..#200`, each task launched an average of `2.65` worker instances (peaking at `7`), compounding concurrent stream pressure, shared-context contention, and long-context drift across active sessions. Across After rows `#201..#334`, disciplined single-worker isolation and explicit baton splitting compressed average swarm size to **`1.19`** instances per task (a **`55.1%`** reduction, peaking at `4`, and settling at `1.00`, `1.00`, and `1.04` across `12-28`, `12-29`, and `12-30`). Smaller single-owner work units cut cross-worker interference directly, and manual telemetry `EOF` task incidence dropped **`66.8%`** from `13.5%` (`27/200`, `42` logged events) down to **`4.48%`** (`6/134`, `11` logged events), reaching `0` on `12-30`.

The third and fourth breakthroughs show up in **marginal non-cache cost, severe-defect convergence, and control-plane self-slimming**. Although turbulent `12-26` (`2.53M`/task across `32` closed tasks) pulled the raw five-day average up to `1.81M` (`223.99M / 124`), separating the post-stabilization three-day steady state (`12-28..30`, `57` closed tasks across `178` sessions and `5,912` calls) brings marginal non-cache burn down to `1.24M`, `1.38M`, and `1.45M` (averaging **`1.39M`** per closed task, **`-12.6%`** below the `1.59M` baseline and **`-45.1%`** below the `12-26` peak). Across `110` scanned independent audit runs over the five-day ledger (`19` `P0` and `84` `P1` total findings), Gate 2 `P0` defects fell from `4` (`12-26`) and `14` (`12-27`) to `1` (`12-28`) and **`0`** across all **`45`** independent audits on `12-29` (`26` runs) and `12-30` (`19` runs). Meanwhile, the bidirectional complexity ratchet forced genuine subtraction: live runtime Python shrank by **`-12,205`** lines (`37` files `35,494` LOC down to `25` files `23,289` LOC; latest steady state `23,298 / 23,350` cap with `0` runtime test files), while `frozen-release-check` cut zero-edit fast-forward release verification down to `57 s`, proving the OS gained determinism while losing weight.

![Before baseline (#200) versus After window (5.5 days / 134 tasks) empirical scoreboard showing breakthroughs and honest misses](/images/posts/p10-fig2-before-after-empirical-scoreboard-styleC.png)

---

## 4. Facing the Honest Misses: Four Hard L4 Boundaries That Rules Alone Cannot Cross

Presenting only the `99.6%` `EOF` drop and `45` consecutive `0-P0` audits would turn an empirical log into selective marketing. Examining all `134` live tasks alongside the offline historical replay across `2026-12-29` and `2026-12-30` exposes four unambiguous misses (`BELOW_TARGET` verdicts or structural boundaries) that no amount of prompt engineering or text-level hygiene scripts could paper over.

| Honest Miss / Boundary | Original Target | Verified Live and Replay Outcome | Verified Root Cause |
| :--- | :---: | :---: | :--- |
| **`FPY` Volatility and `12-30` Dip** | Daily `FPY >= 70.0%` | `5`-day avg `56.45%`; full `12-30` fell to **`47.8%`** (`11/23`, `12` reworks incl. `#321`/`#330`); mid-day `39`-task replay (`19` reworks) strict `P0-1` `53.8% -> 61.5%` / `51.3% -> 56.4%` (`BELOW_TARGET`) | `6/19` (`31.6%`) of the mid-day replay reworks were pure ECAD/MCAD/STEP hardware geometry; full `12-29..30` totaled `49` tasks / `24` reworks including `3` honest Gate 2 Round 2 cap `REJECT`s (`#301`, `#321`, `#330`) |
| **Single-Dispatch Cold Recomputations** | `>= 100K` cold cut `-60%`, cache hit `>= 94.5%` | `51` cold events `>= 100K` on `12-29` (`#301` hit `348.9K`); `P0-2` direct code cut `19.6%` (`10/51`), cache hit `92.68% -> 93.20%` (`BELOW_TARGET`) | All `41` (`>= 50K`) / `32` (`>= 100K`) worker cold events occurred inside single-dispatch runs (`multi_dispatch = 0`), outside dispatch-time reach |
| **`3`-Recipe Coverage Ceiling** | Offload most rework via compiled recipes | `3` compiled recipes match `35/285` historical rows (`14 + 10 + 11 = 12.3%` direct pattern share) | Read-only text, schema, and test gates intercept mechanical drift cleanly yet cannot solve open-ended architecture or hardware physics |
| **Manual vs Structured `EOF` Gap** | Manual logging converges after hardening | `12-26..30` logged `9` manual `EOF`s vs `651` structured (`72.3x` gap); steady state `12-28..30` still `2` vs `6` (`3.0x`) | Mid-turn worker stream drops vanish from human closeout notes whenever retries eventually converge |

The first concrete miss is **`FPY` volatility and the full-day `2026-12-30` trough at `47.8%` (`11/23`)**. Across the full After window, `role_matrix` rework improved modestly from `49.72%` (`90/181`) to `45.74%` (`59/129`, a `3.98`-percentage-point gain), and the five-day ledger `FPY` averaged `56.45%` (`70/124`). Daily `FPY`, however, swung sharply across `62.5%` (`12-26`), `54.3%` (`12-27`), `75.0%` (`12-28`), `53.8%` (`12-29`), and full-day `47.8%` (`12-30`), with full `12-29..30` totaling `49` closed tasks and `24` reworks (`12 + 12`, including `3` honest Gate 2 Round 2 cap `REJECT`s: `#301` on `12-29`, plus `#321` and `#330` on `12-30`). To isolate root causes, I ran an offline `P0-1` replay at the mid-day `2026-12-30 19:04:28` BJT cutoff covering the **`39`** tasks closed up to `#324` (`26` on `12-29` plus the first `13` on `12-30`, totaling **`19`** reworks and a `20/39 = 51.3%` baseline, containing `#301` and `#321`, whereas `#330` closed later at `21:55:50` BJT inside the full-day `12-30` ledger). Dissecting those `19` replay reworks exposed why text-level L4 checks hit a hard wall: **`6/19` (`31.6%`)** were pure six-layer hardware physics (PCB copper bridge clearance, STEP model Y-axis orientation, and native KiCad DRC geometry), `4/19` were standard logic or operations edges, and `2/19` were already caught by existing `pre-audit`. Adding the zero-mental-math `facts.json` gate and three-class dispatch guard (`P0-1`) produced only `2/19` strict full rework conversions, lifting strict `FPY` from `53.8%` to `61.5%` (`12-29`) and `51.3%` to `56.4%` (across the `39`-task replay cohort), or `69.2%` at the upper bound counting `5` partial overlaps, earning an honest `BELOW_TARGET` rating against `70.0%`. When workload complexity shifts toward physical hardware engineering, software hygiene scripts cannot substitute for native CAD and EDA verifiers.

The second concrete miss is **high-context (`220K` to `348.9K`) single-dispatch cold recomputation**. Across the `2026-12-29` Orca-only replay slice (`83` sessions, `2,562` calls, `92.68%` baseline cache hit, excluding the `1` `cli_term` session counted in the full daily ledger's `2,586` calls / `92.69%` hit rate so `orca_home` `54 -> 20` aligns cleanly with the daily ledger's `53 + 1` split), transcripts recorded **`51`** cold recomputations (`cr == 0`) at `>= 100K` context (`67` at `>= 50K`), split across `orca_worker` (`32`), `orca_home` (`16`), and `orca_subagent` (`3`), while task `#301` climbed to **`348.9K`** inside a single worker dispatch before hitting Gate 2 Round 2 `REJECT`. Every cold recomputation at `220K+` forces the model runtime to pay fresh full-prefix input cost across hundreds of thousands of tokens in a single call, erasing the savings earned by a `94%+` steady-state KV cache hit rate. Tightening Home hard rotation from `260K` to `220K`, freezing `MEMORY.md` writes so prefix hashes stay stable, and adding a `150K` worker soft-split advisory (`P0-2`) cut only **`19.6%`** (`10/51`) of `>= 100K` cold events and nudged cache hit from `92.68%` to `93.20%`, landing cleanly `BELOW_TARGET` against the `60%` reduction and `94.5%` cache-hit targets. The root cause was structural: every single one of the `41` (`>= 50K`) and `32` (`>= 100K`) worker cold events happened inside a single-dispatch run (`multi_dispatch = 0`), meaning a dispatch-time check cannot intervene mid-turn. Only enforcing mid-turn `150K` checkpoint handoffs reaches the upper-bound simulation of `-74.5%` cold recomputations (`59.7%` on `>= 50K`) and `94.46%` cache hit.

The third and fourth boundaries reinforce the same engineering realism. The `3` compiled zero-token recipes directly match `35` out of `285` historical rows (**`12.3%`** direct pattern share: `14` `spec_drift`, `11` `missing_test`, and `10` `schema_contract`), sealing repetitive conservation, schema, and test-inventory traps cleanly in `8.2 to 20.3 ms` in-process while leaving open-ended architecture trade studies, novel upstream bug triage, and hardware physics entirely to model reasoning and blind review. Meanwhile, manual telemetry continued under-reporting streaming `EOF`s by **`72.3x`** over `12-26..30` (`9` manual vs `651` structured, driven heavily by `0` vs `534` on `12-26` and `7` vs `111` on `12-27`, and still `2` vs `6` or `3.0x` even after stabilization on `12-28..30`), confirming that manual logs never self-correct under operational pressure. Encouragingly, the two observability upgrades (`P1-1` and `P1-2`) met or exceeded every target in replay: `P1-1` separated `34/83` subagent sessions (`9.50M` non-cache burn) out of `orca_home` into `orca_subagent` (shrinking `orca_home` from `54` to `20` sessions) and cut backlog monitor wakeups from `8` to `2` (`-75.0%`) at **`100.0%` (`4/4`)** breakthrough recall across new-P0, `+250` step-spike, `+500` cumulative-spike, and clearance events; `P1-2` eliminated `3 -> 0` hardware-to-`visual_slop` misclassifications (`5` routed cleanly to `domain_physics` with CAD/EDA DRC guidance), merged `4 -> 0` fragmented repository aliases (`100.0%`, collapsing `22 -> 16` raw telemetry repo names), and brought daily-versus-weekly closed-task discrepancy strictly to `0`.

---

## 5. The Real Boundary Between L3 and L4, and Where the Next Iteration Must Go

Completing `5.5` days and `134` production deliveries across six heterogeneous repositories stripped away every romantic myth about self-improving agent platforms. Moving from an L3 engineering control system to an L4 self-compiling engineering OS never meant granting an agent unchecked authority to rewrite its own codebase, nor expecting a handful of scripts to push `FPY` magically to `100%`. What genuinely separates L4 from L3 is four auditable mechanical properties: compiling recurring high-friction defect clusters into millisecond zero-token CLIs so repeated mistakes stop consuming model context, protecting them with synthetic blind heldouts and bidirectional ratchets so the control plane shrinks while getting stricter, shifting numerical and citation verification out of language models into fail-closed `facts.json` gates, and grading every optimization honestly in offline replay so `BELOW_TARGET` misses stay visible instead of getting averaged away behind headline charts.

This active L4 foundation still carries four explicit failure boundaries that define the next engineering roadmap. First, at the execution boundary, `150K` worker splitting remains a soft baton convention until host runtimes expose mid-turn context checkpoints capable of halting a single runaway dispatch before `220K+` cold recomputations strike; until then, preventing `348.9K` spikes depends on upfront task decomposition rather than dispatch-time scripts alone. Second, in physical and hardware engineering domains, text and JSON verifiers cannot replace native KiCad electrical and design rule checks or three-dimensional CAD interference solvers; cutting hardware rework further requires binding domain-native physics verifiers behind the same deterministic evidence contract. Third, on the time horizon, these numbers represent `~5.5` calendar days (`4.99` active telemetry days) and `134` tasks; longitudinal drift, recipe obsolescence, and multi-week stability still require a `30`-day follow-up audit. Fourth, every compiled recipe stays intentionally read-only with zero auto-mutation rights, preserving independent zero-history blind review and human sign-off for every production cutover and cross-repository merge. Respecting those four boundaries keeps a self-compiling OS lighter, sharper, and falsifiable on every release.
