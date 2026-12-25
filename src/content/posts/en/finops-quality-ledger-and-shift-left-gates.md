---
title: "Manual Telemetry Logged 18 EOFs While Raw Transcripts Hid 466: Four-Layer Denoised FinOps Ledgers, a 49 ms Shift-Left Gate, and Event-Bus Circuit Breakers"
subtitle: "Why intuition and hand-logged telemetry systematically distort multi-agent engineering factories, and how I paired a four-layer denoised empirical ledger, a 49 ms zero-Token blue-team pre-audit gate, and a lossless WAL-cursor event-bus circuit breaker to move first-pass yield from 52.8% toward deterministic delivery."
description: "Why intuition and hand-logged telemetry systematically distort multi-agent engineering factories, and how I paired a four-layer denoised empirical ledger, a 49 ms zero-Token..."
lang: "en"
slug: "finops-quality-ledger-and-shift-left-gates"
translationKey: "sulde-series-07"
pubDate: 2026-12-25
series: "3-Plane Multi-Agent Control Plane & Sulde"
seriesOrder: 7
tags:
  - "finops"
  - "quality-ledger"
  - "shift-left"
  - "circuit-breaker"
  - "observability"
author: "EthanReedLabs"
readingTimeMinutes: 18
draft: false
heroImage: "/images/posts/p07-fig1-four-layer-observability-gap-styleC.png"
---

> **Public Abstraction and Empirical Baseline**: Following the full-chain redaction contract across this series, I map my private local control-plane directory to `.harness/` and anonymize individual repositories into functional domain labels (hardware PCB repo, web frontend repo, backend auth repo, public static blog repo, technical assessment repo, control-plane script repo, sidecar plugin repo, and knowledge-base repo). Every number below comes directly from two independent zero-history red-team audited artifacts produced on `2026-12-25` (UTC+8): the single-day and 7-day engineering quality plus FinOps ledger (`36` closed tasks, `152` sessions, `5,061` model calls, and `37` audit reports), and a read-only source-level study of the open-source orchestrator `stablyai/orca` (`70e90fed`) alongside a lossless event-bus circuit-breaker contract. Resident context slimming and interleaved A/B plugin gates are covered in [Part 6 (Three-Layer Microkernel Routing and 7-Round Interleaved Pareto A/B Gates)](/en/posts/microkernel-routing-and-pareto-ab-gate/).

---

## 1. Why Intuition and Hand-Logged Telemetry Systematically Mislead Multi-Agent Factories

Once a multi-agent engineering workflow runs continuously across a dozen active repositories, the most costly failure mode rarely looks like an obvious outage; instead, it appears as an unwarranted sense of operational calm. At the end of `2026-12-25` (measured strictly on the `[00:00:00, +24h)` UTC+8 boundary), my delivery board showed **`36`** closed tasks distributed across **`12`** active workstreams spanning frontend layout redesign, backend session authentication, four-layer hardware PCB engineering, static site publishing, knowledge-base curation, and control-plane hardening. Looking only at the headline independent `Gate 2` final pass rate produced a flattering **`36/36` (`100.0%`)** score. Checking my hand-maintained `.harness/telemetry.tsv` ledger showed only **`18`** logged streaming `unexpected EOF` incidents across the entire day, making the factory look unusually steady.

Reconstructing the full day directly from raw model call transcripts dissolved that illusion immediately. Actual first-pass yield (`FPY`) stood at only **`19/36` (`52.8%`, exact `52.78%`)**, meaning almost half of all completed tasks (`17` tasks) required rework totaling **`21`** retry rounds before passing final audit. Expanding to the 7-day rolling window confirmed that this was no single-day fluke: across `127` closed tasks, `FPY` sat at **`69/127` (`54.3%`)**. The gap on transport anomalies was even starker. Inside **`5,061`** model calls across **`152`** sessions (`150` orchestrator sessions plus `2` CLI sessions), fully denoised structured logging revealed **`466`** genuine independent streaming EOF failures. Hand-logged telemetry at `18` had understated real streaming failures by a factor of **`25.9x`**.

Three structural blind spots explain why manual operational logs lose an order of magnitude of truth. First, **the recorder is decoupled from the failing execution loop**: the controller appends a completion row when a task settles, whereas streaming disconnects happen mid-turn inside worker or auditor sessions; whenever an internal retry loop eventually recovers after several crashes, the summary row records zero friction. Second, **high KV cache hit rates mask real marginal token burn**: those `5,061` calls processed **`925.21M`** gross tokens (`46.51M` input, `867.26M` cache read, `11.44M` output) at an overall KV cache hit ratio of **`94.9%`** (exact `94.91%`), which superficially suggests tight spend; yet actual marginal non-cache burn (`input + output`) reached **`57.94M`** tokens (**`1.61M`** per closed task), and high-anomaly sessions (`28` sessions experiencing `>= 3` errors) consumed **`10.77M` (`18.6%`)** of all non-cache spend while direct failed calls alone wasted **`3.50M` (`6.0%`)**. Third, **a `100.0%` final audit pass rate hides high-volume mechanical rework**: behind `36/36` final approvals, top-tier `gemini-4-neon-xhigh` blind audits intercepted **`36`** real P0 and P1 findings (`P0 = 6`, `P1 = 30`), over four-fifths of which were mechanical numeric mismatches, schema boundary bugs, and hygiene slips that local deterministic scripts should have caught in milliseconds.

Taken together, these three distortions expose the central operational bottleneck of a scaled multi-agent factory: **without an automated denoised ledger, I can neither separate productive deep spend from runaway retry burn nor tell whether expensive high-tier red-team reasoning is catching real architectural bugs or acting as a slow linter**. Closing that gap requires three linked mechanisms: a four-layer denoised empirical ledger, a `49 ms` zero-Token shift-left pre-audit gate compiled from clustered audit defects, and a lossless WAL-cursor event-bus circuit breaker that closes orchestrator-level observation blind spots.

---

## 2. Four-Layer Observability Funnel: From `18` to `1,041`, Then `888`, and Finally True `466`

### 2.1 Why Naive Full-Transcript Scanning Distorts Reality in the Opposite Direction

Once I realized how severely `.harness/telemetry.tsv` understated streaming failures, my initial candidate was a lightweight grep counting every line in daily `transcript.jsonl` files that mentioned `"unexpected EOF"` or `"eof"`. Running that naive full-text scan against the exact `2026-12-25` snapshot timestamp (`today-ledger.json`) skewed sharply in the opposite direction. Matching `"unexpected EOF"` hit **`1,041`** lines, comprising `881` structured EOF rows plus **`160`** completely normal non-error discussion prose lines (sessions analyzing EOF mitigations or quoting error strings in markdown drafts, including `38` non-error `PLANNER_RESPONSE` prose lines verified in the independent audit). Loosening the keyword to case-insensitive `"eof"` inflated the hit count past **`2,012`** lines. Manual tables hide real instability, whereas raw keyword greps manufacture phantom outages.

Recovering an auditable ground truth requires stepping through four strictly ordered layers of precision. Layer 1 is the **manual telemetry ledger** (`18` EOFs), which captures only severe stalls escalated back to the coordinator. Layer 2 is **naive full-text keyword scanning** (`1,041` lines matching `"unexpected EOF"`, mixing `160` non-error prose lines, while bare `"eof"` reaches `2,012`), which conflates talking about disconnects with experiencing them. Layer 3 is **structured error extraction**, parsing JSONL strictly inside the UTC+8 day window, discarding all non-error prose fields and **`71`** ordinary `GENERIC(ERROR)` tool failures (such as missing files or nonzero test commands), and keeping only failed `PLANNER_RESPONSE` records (`status == "ERROR"`) plus system `ERROR_MESSAGE` records; this yields **`888`** raw structured error records.

Layer 4 supplies the decisive cut: **paired retry-echo deduplication**. Inspecting adjacent JSONL entries revealed that a single streaming disconnect normally writes two consecutive structured records. First comes a `PLANNER_RESPONSE(status == "ERROR")` record carrying the failed turn's real `input_tokens`, `cache_read_tokens`, `output_tokens`, and `stream reading error: unexpected EOF`. Immediately afterward at `step_index == prev_step + 1` arrives a system `ERROR_MESSAGE` echoing `API error (attempt N): ...`. Counting both records mechanically doubles every incident. My initial implementation relied solely on a `<= 180 s` timestamp window, which Round 1 of independent Gate 2 blind audit immediately flagged as a real P1 defect: long streaming turns failing after more than `180 s` slipped past the window and double-counted retries. Upgrading deduplication to match adjacent `step_index == prev_step + 1` first, falling back to a `<= 600 s` window only when `step_index` is absent, while preserving standalone `request failed:` `ERROR_MESSAGE` events without a preceding planner error suppressed **`422`** paired echoes on `2026-12-25` (and `1,106/1,106` across the 7-day rolling window, max observed delta `368.0 s`), leaving **`466`** true independent streaming EOF failures.

| Observability Layer | Source and Filtering Rule | `2026-12-25` Count | Distortion and Root Cause |
| :--- | :--- | :---: | :--- |
| **L1 Manual Telemetry** | Hand-logged completion rows in `.harness/telemetry.tsv` | `18` | **Undercount `25.9x`**; logs only coordinator-visible stalls, misses mid-turn retries |
| **L2 Naive Keyword Grep** | Full-line `"unexpected EOF"` match (bare `"eof"` hits `2,012`) | `1,041` | **Overcount `2.23x`**; mixes `881` structured rows with `160` non-error prose lines (`38` non-error planner prose) |
| **L3 Structured Errors** | Excludes `71` `GENERIC(ERROR)` tool errors and prose; `PLANNER_RESPONSE(ERROR)` + `ERROR_MESSAGE` only | `888` | **Overcount `1.91x`**; double-counts paired retry-echo `ERROR_MESSAGE` rows |
| **L4 Paired-Echo Dedup** | `step_index == prev_step + 1` (`<= 600 s` fallback) strips `422` echoes | **`466`** | **True independent EOF baseline**; `503/429` rate limits = **`0`** (`1` over 7 days) |

### 2.2 Two Counterintuitive FinOps Findings: Transport Disconnects Dwarf Rate Limits, and Three Sessions Drive Half the Failures

The four-layer denoised ledger overturned two assumptions I had carried for months. First, whenever workers stalled or slowed down, I had reflexively suspected upstream quota throttling (HTTP `429` or `503`). The denoised ledger showed an almost binary split: on `2026-12-25`, all **`466`** structured failures were streaming `EOF` disconnects while `503/429` rate-limit errors stood at exactly **`0`**. Extending the view across the full 7-day rolling window (`16,965` calls, `218.12M` non-cache tokens) produced **`1,216`** structured EOF failures against only **`1`** non-EOF error. Piling quota backoff instructions into prompts solved the wrong problem; the real enemy was mid-stream disconnect bursts under long outputs and heavy contexts.

Second, raw token volume proved to be a terrible proxy for waste. Cross-ranking all `152` sessions by non-cache spend against error counts separated heavy productive sessions from runaway loops cleanly. The single highest non-cache session of the day (`b642c2e5`) executed `362` calls and consumed `3.68M` non-cache tokens (`99.30M` gross) with **`0`** structured errors, representing sustained productive output. By contrast, the second-highest session (`6d542422`) burned `2.21M` non-cache tokens (`75.06M` gross) across `233` calls while hitting **`156`** EOF failures alone, accounting for **`33.5%`** of the entire day's anomalies. Combining the top three anomalous sessions (`6d542422` with `156`, `fefc25b5` with `65`, and `30effb8f` with `18`, totaling `239` EOFs) showed that just **`3`** runaway sessions generated **`51.3%`** of all daily failures. Across the whole day, only `38` sessions hit any error at all, yet the `28` high-anomaly sessions (`>= 3` errors) burned **`10.77M`** non-cache tokens (**`18.6%`** of daily non-cache spend). Without anomaly-attributed FinOps accounting, blunt per-session token caps punish healthy deep work while leaving runaway retry loops uncontained.

![Four-layer observability funnel, long-tail anomaly concentration, and orchestrator channel split](/images/posts/p07-fig1-four-layer-observability-gap-styleC.png)

The `81`-line pure standard-library Python slice below encapsulates the structured denoiser at the core of the four-layer ledger. It rejects invalid negative, `NaN`, `Inf`, or boolean fallback windows, strips `GENERIC(ERROR)` tool failures and non-error `PLANNER_RESPONSE` prose lines, separates transport `eof` failures from quota `rate_limit` events, and suppresses paired adjacent `ERROR_MESSAGE` retry echoes via `step_index == prev_step + 1` (with a bounded `<= 600 s` timestamp fallback when `step_index` is absent) while clearing stale predecessor state on non-echo branches so genuine standalone system errors are always preserved.

```python
from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone

EOF_MARKERS = ("unexpected eof", "stream reading error", "connection_closed", "stream idle timeout")
RATE_MARKERS = ("429", "503", "rate limit", "rate_limited", "resource_exhausted", "overloaded")


def _parse_utc(raw: object) -> datetime | None:
    if not isinstance(raw, str) or not raw.strip():
        return None
    text = raw.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    return dt.astimezone(timezone.utc) if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def extract_structured_error(record: Mapping[str, object]) -> tuple[bool, str | None]:
    etype = str(record.get("type") or "").strip().lower()
    status = str(record.get("status") or "").strip().upper()
    if etype == "generic":
        return False, None
    if etype == "planner_response":
        if status != "ERROR":
            return False, None
    elif etype != "error_message":
        return False, None
    blob = " ".join(
        str(record.get(k) or "")
        for k in ("error", "errorMessage", "apiError", "failureReason", "message")
    ).lower()
    if not blob.strip():
        return False, None
    if any(m in blob for m in RATE_MARKERS):
        return True, "rate_limit"
    if any(m in blob for m in EOF_MARKERS):
        return True, "eof"
    return True, "other"


def dedup_structured_eofs(records: Sequence[Mapping[str, object]], max_fallback_sec: float = 600.0) -> dict[str, int]:
    if isinstance(max_fallback_sec, bool) or not isinstance(max_fallback_sec, (int, float)) or not math.isfinite(max_fallback_sec) or max_fallback_sec < 0:
        raise ValueError("max_fallback_sec must be a finite non-negative number")
    counts = {"real_eof": 0, "rate_limit": 0, "other": 0, "echo_suppressed": 0, "raw_structured": 0}
    last_planner_err: tuple[datetime | None, str, int | None] | None = None
    for rec in records:
        etype = str(rec.get("type") or "").strip().lower()
        is_err, cat = extract_structured_error(rec)
        if etype == "planner_response" and not is_err:
            last_planner_err = None
            continue
        if not is_err or cat is None:
            continue
        counts["raw_structured"] += 1
        dt = _parse_utc(rec.get("created_at") or rec.get("timestamp"))
        step_raw = rec.get("step_index")
        step = step_raw if isinstance(step_raw, int) and not isinstance(step_raw, bool) else None
        if etype == "planner_response":
            counts["real_eof" if cat == "eof" else cat] += 1
            last_planner_err = (dt, cat, step)
            continue
        is_echo = False
        if last_planner_err is not None and last_planner_err[1] == cat:
            prev_dt, _, prev_step = last_planner_err
            if step is not None and prev_step is not None:
                is_echo = step == prev_step + 1
            elif dt is not None and prev_dt is not None:
                is_echo = 0.0 <= (dt - prev_dt).total_seconds() <= max_fallback_sec
        if is_echo:
            counts["echo_suppressed"] += 1
            last_planner_err = None
        else:
            counts["real_eof" if cat == "eof" else cat] += 1
            last_planner_err = None
    return counts
```

---

## 3. From `36` Red-Team Interceptions to a `49 ms` Zero-Token Shift-Left Gate

### 3.1 Clustering `37` Audit Reports Into Seven Enums: Four-Fifths of Rework Never Needed Reasoning Tokens

Once the daily and weekly FinOps numbers were settled, a sharper operational question followed: if all **`36`** tasks closed on `2026-12-25` finished with a `100.0%` Gate 2 pass rate, why did first-pass yield sit at only **`52.8%`** (`19/36`, with `17` tasks requiring `21` rework retries)? I built a pure standard-library scanner in `quality_ledger.py` that parses all **`37`** independent Gate 2 audit reports from that day and classifies every intercepted P0 and P1 defect into seven closed root-cause categories, yielding **`36`** daily interceptions (`P0 = 6`, `P1 = 30`) and **`94`** interceptions across the 7-day rolling window (`P0 = 13`, `P1 = 81`).

| Root-Cause Enum | `2026-12-25` Count (P0 / P1) | 7-Day Rolling Count | Typical Redacted Field Sample | Deterministic Shift-Left Defense |
| :--- | :---: | :---: | :--- | :--- |
| **`spec_drift`** | **`15`** (`4 / 11`) | `31` | Hand-counted line numbers or slice totals, BOM part drift, mismatched metrics | Compute counts, line ranges, and SHA-256 via `python -B` verifiers |
| **`schema_contract`** | **`9`** (`0 / 9`) | `31` | Empty JSON `$ref` keys, short boolean `=false` flag bugs, parser bullet inflation | Lock JSON and CLI boundary edge cases in local fail-closed unit tests |
| **`env_guardrail`** | **`5`** (`1 / 4`) | `10` | `.pyc` residue, CRLF line endings, dropped PCB thermal vias, config drift | Run `pre-audit` in `< 1 s` to block `.pyc`, CRLF, and TODO residue |
| **`redaction_leak`** | **`3`** (`1 / 2`) | `9` | Plaintext private literals in verifiers, raw local paths or hostnames in logs | Scan all trace artifacts (including `.sh`, `.ps1`, `.svg`) pre-audit |
| **`missing_test`** | **`2`** (`0 / 2`) | `3` | Missing revert-red tests for CLI flag edge cases or failure assertions | Require `verification.json` with exit code `0` before Gate 2 |
| **`eof_truncation`** | **`1`** (`0 / 1`) | `2` | Oversized write cut off mid-stream, candidate truncation breaking rank tiers | Serial `< 4.5 KB` chunked edits or parallel sub-agents plus assembly |
| **`visual_slop`** | **`1`** (`0 / 1`) | `8` | Diagram label contradicting prose metrics, mobile horizontal overflow | Headless Playwright `@2x` overflow check plus visual inspection |

The distribution points straight at the real waste. On `2026-12-25`, the top three deterministic categories (**`spec_drift` at `15`, `schema_contract` at `9`, and `env_guardrail` at `5`**) accounted for **`29/36` (`80.6%`)** of all blocking red-team catches. Across the 7-day window, the top four mechanically checkable categories (`schema_contract` `31`, `spec_drift` `31`, `env_guardrail` `10`, and `redaction_leak` `9`) accounted for **`81/94` (`86.2%`)** of all P0 and P1 findings. Spending top-tier reasoning tokens to catch stray `.pyc` files, hand-counted line-number errors, and unredacted trace logs is an inverted division of labor. It drags down first-pass yield while diverting scarce high-tier audit attention away from genuine concurrency races, authorization bypasses, and state-machine defects.

### 3.2 `quality_ledger.py pre-audit`: Compiling High-Frequency Defects Into a `49 ms` Blue-Team Gate

To shift those mechanical catches left before invoking Gate 2, I added a `pre-audit` subcommand to `.harness/scripts/quality_ledger.py` (pure Python 3.13 standard library, `0` third-party dependencies, backed by `30/30` dedicated unit tests and `102/102` passing control-plane regression tests) and pinned a single operational rule in my dispatch card: every blue-team worker must clear `pre-audit` before requesting an independent blind audit. Running `pre-audit` consumes **`0`** tokens and executes in **`49 ms`** in the audited self-check (while full daily and weekly ledger compilation completes in under `0.4 s`). In one pass, it enforces `6` deterministic checks: full-directory redaction scanning across text, logs, scripts (`.sh`, `.ps1`, `.svg`), and TOML, INI, or CFG configs, repository-wide `0 .pyc` and `0 __pycache__` hygiene, strict UTF-8 LF (`0` CRLF) enforcement, the `summary.md` line budget, fail-closed `verification.json` validation (rejecting string exit codes, `null`, boolean masquerading, and failed status flags), and diff `TODO` alerts.

Honest engineering notes also record where a new defense failed on its own first audit. Round 1 of independent Gate 2 blind audit rejected `quality_ledger.py` on `3` real P1 bugs before Round 2 passed: the first defect extractor counted indented detail sub-bullets under finding headings and inflated a hardware audit report from `4` real items to `39`; the initial EOF deduplicator used a `180 s` ceiling that double-counted retries on long streams; and the first `pre-audit` extension filter missed `.sh` and `.ps1` trace files while failing open on non-integer exit codes. Fixing all three with revert-red regression tests closed every P1 finding, while leaving two documented non-blocking boundaries explicit: Python's `pathlib` returns an empty suffix for extensionless dotfiles (such as literal dotenv files), and prose-only audit headings lacking finding IDs or structured tables are intentionally skipped to avoid reintroducing false positives.

![Quality and FinOps shift-left flywheel: automated ledger, 49 ms zero-Token pre-audit gate, and lossless WAL circuit breaker](/images/posts/p07-fig2-quality-ledger-shift-left-flywheel-styleC.png)

---

## 4. Layer-3 Orchestrator Deep Dive: Why One Runaway Session Can Hit `156` EOFs Unstopped

### 4.1 Three Structural Blind Spots Found in Open-Source Orchestrator Internals

The daily ledger made the concentration undeniable: three runaway sessions generated **`51.3%`** of all daily EOFs, and a single session (`6d542422`) accumulated **`156`** EOF disconnects across `233` calls. An external 5-minute polling watchdog can only stanch bleeding after the fact. I wanted to understand why the orchestrator running directly alongside the worker emitted neither an escalation nor a circuit break across dozens of consecutive streaming failures. Conducting a 100% read-only isolated source audit of the open-source multi-agent orchestrator `stablyai/orca` (main snapshot `70e90fed` on `2026-12-25`) exposed three architectural blind spots common to multi-adapter orchestrators.

The first blind spot is a **split between volatile UI activity channels and the persistent journal**. In `70e90fed`, the streaming retry observer watches `transcript.jsonl`, parses `API error (attempt N)` lines, and pushes live status via ephemeral in-memory `setActivity` updates rather than writing persistent rows to the SQLite journal. Meanwhile, the orchestrator's stall monitor (`ChatWorkerModelWait`) subscribes exclusively to journal publications. As a result, adapters that persist `providerRetrying` journal rows remain visible to the stall watcher, whereas adapters emitting retries only through volatile UI activity become completely silent to orchestration logic.

The second blind spot is **reasoning-chunk clock resets coupled with an upstream tail-read race**. The stall watcher defines tiered inactivity timers (`10` minutes with no running tool, `15` minutes with a quiet tool, `60` minutes for background commands, and a `2`-hour followup), yet it skips `recordActivity` only for explicit `providerRetrying` rows. During real EOF retry loops, the model frequently emits a fresh `reasoning` chunk before crashing again; every reasoning chunk refreshes `activityAt` and resets the `10`-minute silence timer indefinitely. Even subtler, the ACP session slot classifies `agent_thought_chunk` as retry progress, which cancels debounce timers, aborts in-flight transcript tail reads, and fast-forwards `tail.offset` to end-of-file, swallowing the retry event before it can be observed; at the same time, the parser inspects only `SYSTEM/ERROR_MESSAGE` rows and misses `PLANNER_RESPONSE(status == "ERROR")` records.

The third blind spot is **scope mismatch between startup readiness timeouts and post-turn circuit breakers**. Operators often assume passing `--timeout-ms` caps mid-turn execution, yet source inspection proves `--timeout-ms` (`60,000 ms` default) governs only worker startup readiness and initial preamble delivery; once a worker enters `ready`, no per-turn execution ceiling or consecutive-retry breaker exists. Likewise, the existing `circuit_broken` transition (`3` failures) evaluates only after a dispatch or turn actually exits, leaving an open mid-turn EOF storm completely untouched, while existing stall notices intentionally follow a non-destructive observation philosophy that alerts without stopping the worker.

Based on this source evidence, I split upstream contribution feasibility into two honest verdicts. Submitting an immediate auto-kill breaker PR is a clear **`NO-GO`**: active maintainer stacks (`#75861` touching `14` files for configurable inactivity reminders and `#77411` spanning `145` files for fallback-agent handoff) already occupy the exact hot files, and automatic process killing conflicts with the project's non-destructive notice philosophy. Submitting a narrow provider-neutral signal-bridge PR once those stacks settle is **`CONDITIONAL-GO`** (roughly `149` production lines and `60` test lines, `Test/Prod` around `0.40`, scoped strictly to bridging retry activity, parsing `PLANNER_RESPONSE(ERROR)`, deduplicating `liveRetryShown`, and preventing `reasoning` chunks from resetting stall clocks while leaving stop or fallback decisions to the coordinator).

### 4.2 Event-Bus Native Circuit-Breaker Contract (v0.1) for a Custom Orchestrator

Regardless of upstream timelines, those three source findings define a clean **Event-Bus Circuit-Breaker Contract (v0.1)** ready for a standalone orchestrator (such as a Rust plus Tauri harness). First, **separate the lossless control plane from best-effort UI broadcasts**: every adapter normalizes raw stream events into a fenced `EventEnvelope` appended sequentially to a SQLite WAL event log, and the circuit supervisor replays strictly from `last_applied_event_id` rather than consuming a lossy broadcast channel that can drop frames under backpressure. Each event carries both an in-process `monotonic_ms` clock for elapsed arithmetic and a UTC `wall_clock_ms` timestamp for crash-restart recovery, with restored lease TTLs clamped against NTP wall-clock rollback.

Second, **enforce a strict progress dichotomy and decouple quota throttling from transport disconnects**. Only `SubstantiveProgress` events (committed assistant text deltas, tool starts, outputs, completions, or turn completion) reset `consecutive_retries` and silence timers; `NonProgressSignal` events such as `ReasoningChunk` or process heartbeats prove liveness yet never reset stall counters. HTTP `429` throttling never increments the transport EOF counter; instead, it activates a bounded `QuotaCooldown` wait mask capped at **`30` minutes (`1,800,000 ms`)** cumulative across renewals so repeated quota renewals can never freeze a dispatch forever.

Third, **combine a five-state FSM with pre-kill atomic re-checks and process-isolation guards**. Every dispatch begins in a `180`-second `Warmup` grace window (persisting `warmup_expires_at_wall_ms` with an explicit expiry re-evaluation timer so a dispatch that exhausts `5` EOFs inside warmup trips promptly upon expiry). Past warmup, `>= 3` consecutive transport retries enter `StalledWarning` to wake the coordinator immediately; `>= 5` consecutive retries, or `>= 3` retries with `20` minutes of no substantive progress, or `>= 2` retries with `15` minutes of accumulated storm duration trip `CircuitTripped`. Before terminating, the supervisor performs an atomic SQLite re-check for late `worker_done` or fresh progress to eliminate TOCTOU races, and enforces process isolation strictly: `DedicatedProcess` workers permit OS process-group termination, whereas `SharedServerPool` workers forbid OS-level kills and execute session-level cancellation plus dispatch fencing so healthy sibling workers stay untouched.

The `76`-line pure standard-library Python slice below implements the core state transitions of Event-Bus Circuit-Breaker Contract v0.1. It fences stale or out-of-order `(turn_id, epoch)` events, locks `CircuitTripped` as terminal within the same epoch, separates substantive progress from reasoning or heartbeat signals (evaluating trip thresholds even as non-progress signals advance `no_progress_ms`), routes `429` throttling into a bounded `30`-minute quota budget without polluting transport EOF counts, re-evaluates accumulated retries on warmup expiry, and selects OS process-group termination versus session-only cancellation strictly by isolation mode.

```python
from __future__ import annotations

from dataclasses import dataclass

WARMUP_MS = 180_000
MAX_QUOTA_WAIT_MS = 1_800_000


@dataclass
class BreakerState:
    turn_id: str
    epoch: int
    process_isolation: str = "dedicated_process"
    state: str = "Warmup"
    warmup_expires_at_ms: int = WARMUP_MS
    consecutive_retries: int = 0
    storm_episode: int = 0
    storm_accumulated_ms: int = 0
    no_progress_ms: int = 0
    quota_accumulated_ms: int = 0


def apply_bus_event(
    st: BreakerState,
    event_kind: str,
    turn_id: str,
    epoch: int,
    now_ms: int,
    elapsed_ms: int = 0,
    error_class: str = "stream_eof",
) -> dict[str, object]:
    if turn_id != st.turn_id or epoch != st.epoch:
        return {"accepted": False, "state": st.state, "action": "drop_fenced"}
    if st.state == "CircuitTripped":
        return {"accepted": False, "state": st.state, "action": "already_tripped"}
    if isinstance(elapsed_ms, bool) or elapsed_ms < 0:
        raise ValueError("elapsed_ms must be a non-negative int")
    if event_kind == "substantive_progress":
        if st.consecutive_retries > 0:
            st.storm_episode += 1
        st.consecutive_retries = 0
        st.storm_accumulated_ms = 0
        st.no_progress_ms = 0
        if now_ms >= st.warmup_expires_at_ms:
            st.state = "Healthy"
        return {"accepted": True, "state": st.state, "action": "reset_progress"}
    if event_kind == "non_progress_signal":
        st.no_progress_ms += elapsed_ms
    elif event_kind == "provider_retry":
        if error_class == "rate_limit_429":
            st.quota_accumulated_ms += elapsed_ms
            if st.quota_accumulated_ms > MAX_QUOTA_WAIT_MS:
                return {"accepted": True, "state": st.state, "action": "quota_ceiling_fallback"}
            return {"accepted": True, "state": st.state, "action": "quota_cooldown_only"}
        st.consecutive_retries += 1
        st.no_progress_ms += elapsed_ms
        st.storm_accumulated_ms += elapsed_ms
    elif event_kind != "warmup_expired":
        raise ValueError(f"Unsupported event_kind: {event_kind!r}")
    if now_ms < st.warmup_expires_at_ms:
        act = "warn_only" if st.consecutive_retries >= 3 else "observe_warmup"
        return {"accepted": True, "state": "Warmup", "action": act}
    trip = (
        st.consecutive_retries >= 5
        or (st.consecutive_retries >= 3 and st.no_progress_ms >= 1_200_000)
        or (st.consecutive_retries >= 2 and st.storm_accumulated_ms >= 900_000)
    )
    if trip:
        st.state = "CircuitTripped"
        stop_op = "kill_process_group" if st.process_isolation == "dedicated_process" else "cancel_session_only"
        return {"accepted": True, "state": st.state, "action": stop_op}
    if st.consecutive_retries >= 3:
        st.state = "StalledWarning"
        return {"accepted": True, "state": st.state, "action": "notify_coordinator"}
    st.state = "DegradedRetrying" if st.consecutive_retries > 0 else "Healthy"
    return {"accepted": True, "state": st.state, "action": "keep_clocks" if event_kind == "non_progress_signal" else "continue"}
```

---

## 5. Engineering Scope Boundary: When to Build All Three Layers and When a Simple Table Suffices

Viewing the four-layer denoised ledger, the `49 ms` zero-Token pre-audit gate, and the lossless WAL-cursor circuit breaker along one axis leads to a straightforward conclusion: **quality governance and FinOps governance inside a multi-agent factory are two views of the exact same ledger**. Once daily volume crosses several thousand model calls, work spans eight or more active repositories, and high-tier independent audits gate every release, manual logging and final pass rates reliably manufacture false confidence. Only by placing real `52.8%` first-pass yield, `57.94M` non-cache spend, `18.6%` high-anomaly burn, and the `18 -> 1,041 -> 888 -> 466` observability gap on the table can I direct effort where leverage is highest: eliminating four-fifths of mechanical rework with a `49 ms` local pre-audit gate so top-tier red-team reasoning focuses on genuine architecture and concurrency defects, while containing the tiny minority of runaway sessions responsible for half of all streaming disconnects at the orchestrator layer.

Conversely, if an AI-assisted workflow covers a single repository for one engineer at a few dozen prompts per day without parallel worker dispatches or independent blind audits, building a four-layer transcript denoiser, a seven-category defect clusterer, and a WAL-cursor circuit breaker adds needless maintenance overhead. In that lighter regime, a clean pre-commit hook paired with an ordinary test suite already catches almost every slip. Operational guardrails should grow strictly behind measured ledger pain: measure the real distortion first, then compile the smallest deterministic barrier that closes it.
