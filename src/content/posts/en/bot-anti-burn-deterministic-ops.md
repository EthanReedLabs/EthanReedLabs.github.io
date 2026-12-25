---
title: "After 84.64M Tokens in 25 Minutes: Zero-Token Prechecks, Dual-Axis Sentinels, and Watermark Hot-Swap Ops"
subtitle: "From a quota-reset thundering herd of 123 queued cron sessions to shared cross-invocation backoff, dual-axis non-cache sentinels, four-state draining hot-swaps, and the five-part empirical ledger"
description: "From a quota-reset thundering herd of 123 queued cron sessions to shared cross-invocation backoff, dual-axis non-cache sentinels, four-state draining hot-swaps, and the..."
lang: "en"
slug: "bot-anti-burn-deterministic-ops"
translationKey: "sulde-series-05"
pubDate: 2026-12-24
series: "3-Plane Multi-Agent Control Plane & Sulde"
seriesOrder: 5
tags:
  - "anti-burn"
  - "deterministic-ops"
  - "backoff"
  - "session-lifecycle"
  - "observability"
author: "EthanReedLabs"
readingTimeMinutes: 19
draft: false
heroImage: "/images/posts/en/p05-fig1-antiburn-defense-pipeline-styleC.png"
---

> **Empirical Baseline**: This closing installment builds directly on [Part 4 (`74`-line `SOUL.md` microkernel, single-writer `.harness/` dual locks, and `Gate 2` blind red-team audits)](/en/posts/bot-soul-microkernel-architecture/), documenting the deterministic anti-burn pipeline and session lifecycle economics that emerged as my multi-repo control plane moved from `Gen 3` to `Gen 4` unattended 24/7 operation. Full cross-part definitions and raw version metrics live in the [Series Overview (Part 1)](/en/posts/overview-plugin-plus-bot/).

---

## 1. Quota-Reset Thundering Herds, Zero-Token `--precheck`, and Shared Cross-Invocation Backoff

### 1.1 Scheduler `catch-up` Backlog Replay: `123` Scheduled Sessions Burning Through `25` Minutes

Once Part 4 locked down single-writer state and blind red-team audits, individual cross-repo deliveries stopped stalling or regressing silently. Moving the control plane into unattended 24/7 operation quickly exposed a completely different cost-amplification loop. In early `Gen 3`, I scheduled periodic health sweeps across twenty-plus repositories to watch build status, dependency drift, and lingering warnings, with host timers launching full agent sessions to execute checks, inspect logs, and decide whether an incident warranted escalation. While upstream quota stayed plentiful, a single sweep burned only tens of thousands of tokens and blended into normal daily spend. When upstream quota eventually hit its ceiling, the scheduler's built-in `catch-up` queue kept accumulating every missed timer tick across the entire cooldown window, silently priming a synchronized replay burst for the exact second quota came back online.

The instant the quota window reset, the scheduler drained its backlog and released **`123`** stalled periodic sessions in one simultaneous burst. All `123` sessions cold-started inside the same second, each loading full system instructions, tool schemas, and verbose build logs before calling inference. That sudden wall of prefill requests slammed the shared quota pool right back into rate limiting, trapping the host in a negative-feedback storm of backoff retries, full-prefix resends, and fresh rejections. Within **`25` minutes**, the replay storm consumed **`84.64M` tokens** even though zero repositories had any real fault during the entire window. Determining whether a repository currently exhibits an anomaly is a deterministic boolean predicate over enumerable local inputs; waking a frontier model before proving an anomaly spends expensive prefill compute on a local branch that should settle on disk in milliseconds.

### 1.2 Stdlib-Only `--precheck`, Rejecting Per-Task Backoff, and Shared Atomic Circuit Breakers

Stopping idle polling burn starts by putting a stdlib-only, zero-token probe (`--precheck`) in front of every periodic job. Host timers execute a zero-dependency local Python script first, checking command exit codes, manifest hashes, and log deltas directly against local disk. Whenever a repository is clean, the probe exits immediately with `exit 1`, consuming **`0` tokens** and spawning **`0` agent sessions**. Only a confirmed structured anomaly returns `exit 0`, forwarding a minimal compressed payload to the execution plane. Across the control plane's `30` automated regression unit tests, **`21` tests** specifically exercise zero-token prechecks across corrupted-state recovery, lock contention, clock boundaries, and zero-side-effect exits, while the remaining `9` verify core gates.

Yet `--precheck` alone cannot prevent a second-wave replay storm after an upstream outage or quota reset. During `Gen 4` hardening, I evaluated and rejected conventional per-task independent backoff, where each polling script maintains its own in-memory timer or per-repo state file starting at `300s` and doubling on local failures. Per-task backoff looks tidy when reasoning about a single standalone cron job, yet it fails structurally once more than `20` repositories share one upstream quota pool on the same host. The moment quota exhausts or an upstream gateway flaps, every scheduled check inside that time window fails together and advances its private timer to the exact same `t + 300s` boundary. Five minutes later, all twenty-plus scripts fire in lockstep inside the same second, shoving a barely recovered quota pool straight back into throttling and producing sustained synchronized oscillation.

To break lockstep oscillation physically, I promoted backoff state into a **cross-invocation shared local atomic circuit-breaker file**, locking exponential cooldown to **`[300s, 21600s]`** (starting at `5` minutes, doubling on each consecutive failure, and capping at `6` hours). Every periodic job reads `failures` and `next_allowed_ts` from this single shared state file before touching upstream APIs, and every write passes through a same-directory temporary file with `flush`, `os.fsync`, and `os.replace` so a mid-write termination can never leave truncated JSON on disk. As soon as the first probe hits an upstream failure and commits the elevated cooldown atomically, every other check waking up inside that window short-circuits on a sub-millisecond local timestamp comparison, collapsing a multi-repo thundering herd into a single zero-cost file read.

Two execution-plane loss caps close the remaining burn paths alongside the shared circuit breaker. First, a hard **`Fail-2` two-strike stop-loss** governs every check and streaming channel: two consecutive failures or stream disconnects halt execution immediately, flush diagnostic state to disk, and release the lease lock. Across all `N = 137` production runs recorded in `.harness/telemetry.tsv`, intra-task rework peaked strictly at `2` retries with **`0` breaches** of the `Fail-2` cap. Second, test and build output redirects unconditionally into local log files, and the model inspects at most the trailing **`<= 50` lines** through a bounded tail reader, cutting off the path where multi-thousand-line stack traces flood context windows.

![From an 84.64M retry storm to the Gen 4 four-stage deterministic anti-burn pipeline](/images/posts/en/p05-fig1-antiburn-defense-pipeline-styleC.png)

---

## 2. From Total-Token False Positives to Cache-Equivalent Rate Inflection: Dual-Axis Non-Cache Sentinels

Once cron herds went quiet, monitoring exposed a second measurement distortion. My initial budget alert fired on absolute `total_tokens` along a single axis, and within days it raised **`3` consecutive false alarms**. All three came from healthy large sessions sustaining Prefix KV Cache hit rates above `90%`: raw input volume looked steep, yet the vast majority of those tokens traveled the heavily discounted cached-read path and cost very little. At the same time, mid-sized cold-recompute incidents slid right underneath the ceiling. As verified in [Part 1](/en/posts/overview-plugin-plus-bot/), invalidating a cached prefix (`cr = 0`) multiplies effective per-turn input cost by **`6.8x` to `7.9x`**. Auditing the historical spend ledger confirmed that **`46.6%`** of all non-cache input spend went into `cr = 0` cold recomputations whose gross token totals stayed well below the single-axis alarm limit.

I then tested and discarded a second heuristic: per-turn input jump alerting, which tripped whenever uncached input tokens jumped by a steep multiple between adjacent turns. In live workloads, that rule repeatedly flagged legitimate cold-start tasks. Whenever a fresh-context worker kicks off a deep codebase scan or cross-module refactor, its opening turn inevitably ingests `40K` to `80K` uncached protocol specs and source files before settling into `95%+` cache reuse from turn two onward. A single-turn delta check cannot distinguish a normal first-turn context load from a long-lived session repeatedly fracturing its own prefix and paying cold prefill turn after turn; reliable detection has to evaluate the joint distribution of cumulative non-cache spend and cache hit rate.

The dual-axis sentinel thresholds derive directly from the doubling inflection point of the cache-equivalent unit rate curve. Under standard inference pricing weights (`0.1x` for cached prefix reads, `1.0x` for implicit uncached input, or `1.25x` for explicit `5`-minute cache writes), a session holding a `95%` steady-state hit rate pays an effective rate of only `0.95 * 0.1 + 0.05 * (1.0..1.25) = 0.145x` to `0.158x` per real input token. Once the hit rate drops below **`80%`**, the equivalent unit rate doubles past **`0.28x` to `0.33x`** (`0.80 * 0.1 + 0.20 * (1.0..1.25)`), a profile that in production traces almost always signals an upstream prefix break, a scheduled replay burst, or a cold wake-up of a stale conversation. That inflection fixes two complementary rules: regardless of hit rate, cumulative **`noncache >= 25M`** fires **`HARD_NONCACHE_BURST`** as an absolute backstop against runaway spend; alongside it, **`noncache >= 10M`** paired with **`cache_hit < 80%`** fires **`CACHE_COLLAPSE_BURN`**, stopping mid-sized cache avalanches before they compound.

| Monitoring Scheme | Trigger Criterion | Healthy High-Cache Run (`> 90%` hit) | Legitimate Cold-Start Run (Turn-1 Load) | Mid-Sized `cr = 0` Cold Recompute (`46.6%` of spend) |
| :--- | :--- | :--- | :--- | :--- |
| **Single-Axis Total Tokens (Retired)** | Absolute `total_tokens` cap only | Frequent false alarms (`3` consecutive historical false positives) | Occasional false alarms | Stays below total cap; chronically missed |
| **Per-Turn Input Jump (Rejected)** | Adjacent-turn non-cache jump multiple only | Passes silently | Repeatedly kills valid turn-1 cold scans | Easily masked by fragmented retry bursts |
| **Dual-Axis Non-Cache Sentinel (Active)** | `noncache >= 25M`, or `noncache >= 10M` and `cache_hit < 80%` | Minimal non-cache share; passes silently | Turn-1 load stays far below `10M`; passes silently | Intercepted immediately once hit rate breaks `80%` |

To eliminate third-party package drift and runtime fragility on unattended cron hosts, I consolidated the cross-invocation exponential backoff state machine from Section 1, the dual-axis non-cache sentinel from this section, and the `record_probe_outcome` persistence loop into one stdlib-only Python module. Keeping all three primitives inside a single zero-dependency slice guarantees identical input validation across every entry point and leaves no external dependency chain to break during host upgrades. The **`74`-line** hardened implementation below provides overflow-safe bit-shift backoff across `[300s, 21600s]`, dual-axis threshold classification, same-directory temporary file `fsync` plus `os.replace` atomic writes, and automatic fallback to a clean default state whenever a corrupted JSON file appears on disk:

```python
import json, math, os
from pathlib import Path

def _check_nonneg_int(val: object, name: str) -> int:
    if isinstance(val, bool) or not isinstance(val, int) or val < 0:
        raise ValueError(f"{name} must be a non-negative int")
    return val

def _check_finite_nonneg(val: object, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val) or val < 0:
        raise ValueError(f"{name} must be a finite non-negative float")
    return float(val)

def next_backoff_sec(failures: int, base: int = 300, cap: int = 21600) -> int:
    fails = _check_nonneg_int(failures, "failures")
    b, c = _check_nonneg_int(base, "base"), _check_nonneg_int(cap, "cap")
    if b == 0 or c == 0 or b > c:
        raise ValueError("base and cap must be positive ints with base <= cap")
    return 0 if fails == 0 else min(c, b << min(fails - 1, c.bit_length()))

def check_noncache_sentinel(noncache_tokens: int, cache_hit_rate: float) -> tuple[bool, str]:
    nc = _check_nonneg_int(noncache_tokens, "noncache_tokens")
    rate = _check_finite_nonneg(cache_hit_rate, "cache_hit_rate")
    if rate > 1.0:
        raise ValueError("cache_hit_rate must be in [0.0, 1.0]")
    if nc >= 25_000_000:
        return True, "HARD_NONCACHE_BURST"
    if nc >= 10_000_000 and rate < 0.80:
        return True, "CACHE_COLLAPSE_BURN"
    return False, "OK"

def load_breaker_state(state_path: Path) -> dict[str, float | int]:
    default: dict[str, float | int] = {"failures": 0, "next_allowed_ts": 0.0}
    try:
        data = json.loads(Path(state_path).read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return default
        return {
            "failures": _check_nonneg_int(data["failures"], "failures"),
            "next_allowed_ts": _check_finite_nonneg(data["next_allowed_ts"], "next_allowed_ts"),
        }
    except (OSError, ValueError, KeyError, TypeError):
        return default

def save_breaker_state(state_path: Path, state: dict[str, float | int]) -> None:
    if not isinstance(state, dict) or "failures" not in state or "next_allowed_ts" not in state:
        raise ValueError("state must contain failures and next_allowed_ts")
    clean = {
        "failures": _check_nonneg_int(state["failures"], "failures"),
        "next_allowed_ts": _check_finite_nonneg(state["next_allowed_ts"], "next_allowed_ts"),
    }
    p = Path(state_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.parent / f".{p.name}.{os.getpid()}.tmp"
    try:
        with tmp.open("wb") as fh:
            fh.write((json.dumps(clean, sort_keys=True) + "\n").encode("utf-8"))
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(str(tmp), str(p))
    finally:
        tmp.unlink(missing_ok=True)

def record_probe_outcome(
    state_path: Path, succeeded: bool, now_ts: float, base: int = 300, cap: int = 21600
) -> dict[str, float | int]:
    if not isinstance(succeeded, bool):
        raise ValueError("succeeded must be a bool")
    now, cur = _check_finite_nonneg(now_ts, "now_ts"), load_breaker_state(state_path)
    fails = 0 if succeeded else int(cur["failures"]) + 1
    delay = next_backoff_sec(fails, base=base, cap=cap)
    nxt = {"failures": fails, "next_allowed_ts": 0.0 if succeeded else now + delay}
    save_breaker_state(state_path, nxt)
    return nxt
```

Three unattended edge-case failures dictated the defensive shape of this slice. First, `next_backoff_sec` clamps the bit-shift exponent to `cap.bit_length()`, preventing prolonged multi-day outages with huge consecutive failure counts from allocating massive arbitrary-precision integers prior to the `min()` clamp. Second, `save_breaker_state` validates both schema keys before writing to a PID-scoped temporary file inside the target directory, calling `flush` and `os.fsync` ahead of `os.replace`, and unlinking any leftover temporary file in `finally` so an abrupt process kill can never truncate the live breaker JSON. Third, every public entry point rejects Python `bool` values (which pass `isinstance(val, int)` unless screened explicitly), `NaN`, `Inf`, and negative numbers, while `load_breaker_state` catches `OSError`, `ValueError`, `KeyError`, and `TypeError` to fall back to a clean default state so the precheck lane stays self-healing without manual cleanup.

---

## 3. Session Space Lifecycle and Streaming Boundaries: Four-State Draining Rotation, Issue #78814, and Silent Disconnects

### 3.1 From `508.7K` Passive Compaction and `25`-Character Name Deadlocks to `180K/260K` Four-State Draining

Once background cron burn and alerting blind spots were closed, live `Gen 4` delivery surfaced two session-space and identifier boundary failures. Early coordinator windows were reused until they swelled to **`508.7K` tokens** before passive context compaction finally intervened, by which time per-turn maintenance cost and mid-context attention decay had already degraded judgment. Several long architecture sessions climbing into the **`325K` to `461K`** token range repeatedly stalled inside streaming `EOF` or HTTP `503` retry loops. A separate failure came from silent identifier truncation: one dispatch assigned a **`25`-character** worker name, hitting the host runtime's **`24`-character** internal truncation limit so the registered worker ID and the `SwarmWait` subscription name mismatched permanently and deadlocked. To seal both boundaries, I enforced two hard execution-plane budgets: every single-task worker stays strictly **`< 100K`** tokens (`< 80K` in routine runs), and every worker name stays **`<= 20` characters**.

For coordinator rotation, I rejected the blunt tactic of hard-resetting a session the moment it crosses a single token ceiling, because abruptly tearing down an active coordinator window orphans in-flight subagents and shreds handoff continuity. Inside `session_watermark.py`, I converged on a **`180K` soft / `260K` hard** four-state draining hot-swap state machine. Below `180K` tokens, the session stays in **`OK`**, holding its prompt prefix frozen to preserve KV cache reuse. Crossing `180K` transitions to **`SOFT_ROTATE`**, stopping new work intake while flushing each repository's baseline commit hash, in-flight anchors, and pending verification items into single-writer `.harness/` files. Reaching `260K` triggers an explicit check on **`active_swarms > 0`**: whenever subagents remain active, the machine enters **`DRAIN_THEN_ROTATE`** rather than killing half-finished work, deferring **`HARD_ROTATE`** until active subagents drain to zero. Because durable state lives strictly in `.harness/`, the replacement window cold-starts from a short anchor prompt with zero state loss.

### 3.2 Issue `#78814` Dangling Card Pointers, `~66KB` Silent Disconnects, and Subtracting Negative-ROI Dashboards

Early hot-swap rollouts exposed an easy-to-miss dangling-pointer trap inside the host sidebar UI. After the coordinator rotated cleanly into a fresh window, unfinished task cards still sitting in the sidebar kept their underlying **`Item.chatId`** handle bound to the retired, oversized session. Clicking one of those stale cards **`2` times** in a row revived the retired conversation whose KV cache had already been evicted from server memory, firing two full-history cold recomputations that burned **`820K` tokens** on the spot. The root cause was a half-completed state transition: rotating the conversation window did not sever external UI pointers referencing the retired handle. That same day, I turned hot-swap rotation into a paired atomic procedure (spawn the replacement card the instant the new window opens, and close and archive the old card immediately) and submitted a minimal reproducer upstream as Issue **`#78814`**.

Another large drain of uncached tokens surfaced inside the execution plane's streaming write path. Hoping to cut round-trip turns, I once asked a worker to rewrite roughly **`~66KB`** across multiple documents inside a single turn. Measured performance moved in the opposite direction: while the model spent an extended silent stretch streaming a monolithic `~66KB` JSON tool-call payload, upstream reverse proxies and the SSE transport saw zero completed structural frames and tripped idle read timeouts, snapping the stream mid-call. Automatic client reconnect rolled back the partial tool invocation and collided repeatedly with server-side cold recomputation, cascading into **`76` API errors**, **`9` cold recomputations**, and **`2.78M` uncached tokens** within one session. From that point on, execution-plane I/O stayed locked to small-chunk discipline: read large files in slices of **`<= 120` lines**, and write files serially in small chunks to one file at a time, keeping every generation window safely inside gateway timeout margins so total completion time actually drops while connections hold steady.

Long-horizon cache economics also require subtracting features whose measured net return is negative. During `Gen 3`, I configured the coordinator to redraw a rich Markdown progress dashboard at the end of every reply so I could scan multi-repo status inline. Two weeks of ledger accounting confirmed that the net return was strictly negative: every reply spent hundreds of high-priced output tokens rendering the table, and every historical snapshot remained cemented inside the conversation prefix thereafter, inflating subsequent input token counts and driving the coordinator into the `180K` rotation threshold far sooner. In `Gen 4`, I **removed the in-chat Markdown status dashboard entirely**, returning live progress visibility to the host client's built-in **`0`-token native views**.

![180K/260K four-state draining hot-swap, issue #78814 dangling card pointer, and 66KB streaming disconnect mitigation](/images/posts/en/p05-fig2-watermark-rotation-and-card-trap-styleC.png)

Combining the four-state draining watermark evaluator with the `O(1)` bounded log tail reader from Section 1 yields a second self-contained stdlib-only module with zero external dependencies. Placing both runtime guards behind strict argument validation ensures that misconfigured thresholds or hostile file types fail safely inside automated cron and worker loops. The **`57`-line** hardened code slice below screens inverted watermarks and boolean arguments, verifies via `lstat` that the log target is a regular file before opening it (avoiding FIFOs, sockets, or device nodes that could hang a probe indefinitely), seeks backward by at most `max_bytes` from EOF for constant memory footprint, and decodes tails cleanly across multi-byte UTF-8 boundaries:

```python
import os
import stat
from pathlib import Path


def _require_nonneg_int(val: object, name: str) -> int:
    if isinstance(val, bool) or not isinstance(val, int) or val < 0:
        raise ValueError(f"{name} must be a non-negative int")
    return val


def _skip_utf8_continuation(raw: bytes) -> bytes:
    idx = 0
    limit = min(3, len(raw))
    while idx < limit and (raw[idx] & 0xC0) == 0x80:
        idx += 1
    return raw[idx:]


def evaluate_watermark(
    used_tokens: int, active_swarms: int, soft: int = 180_000, hard: int = 260_000
) -> str:
    used = _require_nonneg_int(used_tokens, "used_tokens")
    swarms = _require_nonneg_int(active_swarms, "active_swarms")
    s = _require_nonneg_int(soft, "soft")
    h = _require_nonneg_int(hard, "hard")
    if s == 0 or s >= h:
        raise ValueError("require 0 < soft < hard")
    if used >= h:
        return "DRAIN_THEN_ROTATE" if swarms > 0 else "HARD_ROTATE"
    return "SOFT_ROTATE" if used >= s else "OK"


def read_tail_lines(log_path: Path, max_lines: int = 50, max_bytes: int = 65536) -> list[str]:
    limit = _require_nonneg_int(max_lines, "max_lines")
    budget = _require_nonneg_int(max_bytes, "max_bytes")
    if budget == 0:
        raise ValueError("max_bytes must be > 0")
    if limit == 0:
        return []
    path = Path(log_path)
    try:
        st = path.lstat()
        if not stat.S_ISREG(st.st_mode):
            return []
        with path.open("rb") as fh:
            size = fh.seek(0, os.SEEK_END)
            if size == 0:
                return []
            start = max(0, size - budget)
            fh.seek(start)
            raw = fh.read(budget)
    except OSError:
        return []
    if start > 0:
        raw = raw.split(b"\n", 1)[1] if b"\n" in raw else _skip_utf8_continuation(raw)
    return raw.decode("utf-8", errors="replace").splitlines()[-limit:]
```

In its implementation details, `read_tail_lines` eliminates two common failure modes of naive log tailing. On multi-gigabyte multi-line build logs, seeking backward from EOF by `max_bytes` caps heap usage at a constant `64 KiB` window regardless of total file length; whenever `start > 0` and a newline appears inside the slice, dropping the leading partial segment via `split(b"\n", 1)[1]` guarantees that no half-line garbage or bisected multi-byte character ever enters the model context. On pathological single-line minified or unbuffered outputs containing zero newlines, `_skip_utf8_continuation` steps over at most `3` leading UTF-8 continuation bytes (`10xxxxxx`), aligning cleanly to the next valid code point before decoding so legitimate multi-byte log prefixes do not fracture into replacement glyphs. In parallel, `evaluate_watermark` enforces `0 < soft < hard` and non-negative integer inputs up front, preventing inverted configuration values from silently disabling rotation safeguards.

---

## 4. Seven-Month Empirical Ledger Across All Five Parts, Phased Rollout, and Unattended Ops Boundaries

### 4.1 Seven-Month Production Ledger for Track A and Track B and a Three-Stage Rollout

Looking back across all five parts of this engineering series, every seemingly separate guardrail follows one unified causal chain. [Part 1](/en/posts/overview-plugin-plus-bot/) started from Prefix KV Cache billing mechanics and prefill amplification to establish three-plane write isolation. [Part 2](/en/posts/sulde-evolution-v01-to-v12/) and [Part 3](/en/posts/sulde-evolution-v13-governance/) tracked the sidecar plugin `Sulde` from `v0.1.0` to `v0.13.6`, driving synchronous retrieval latency down to `1 ms` with zero timeouts, reconciling POSIX and NTFS kernel cracks, and sealing steady-state governance through zero model coupling and 4D Pareto gates. [Part 4](/en/posts/bot-soul-microkernel-architecture/) unpacked the `74`-line `SOUL.md` microkernel, single-writer `.harness/` dual locks, and author-stripped `Gate 2` blind audits. This closing installment completes unattended 24/7 operations through zero-token prechecks, dual-axis sentinels, and draining hot-swap rotation. As of `2026-12-23`, seven months of live production ledgers across both active foundations stand as follows:

| Active Foundation | Evolution Span and Asset Scale | Verified Before/After Production Metrics (100% Active Ledger) |
| :--- | :--- | :--- |
| **Track A: Sulde Sidecar Plugin**<br>(Parts 2 and 3) | `v0.1.0` to `v0.13.6`, **`1,866`** commits, **`26`** Git tags; **`400`** SHA-256 locked specs, `29` skills, `379` `test_*.py` suites | Sync memory retrieval timeout rate fell from `98.21%` to **`2,709`** consecutive runs with **`0`** timeouts (`p50 = 1 ms`); KB fast-path hit **`1,616`** consecutive runs with **`0`** timeouts; `30`-minute real adoption rate reached **`61.35%`**; `100%` zero model coupling; envelope stripping cut false positives by `58.97%` |
| **Track B: Cross-Project Control Plane**<br>(Parts 1, 4, and 5) | `Gen 0` to `Gen 4`, **`74`**-line `SOUL.md` + `.harness/`; **`23`** repositories, **`N = 137`** live orchestration runs, **`397`** subagent instances | Stream disconnect rate fell from `37.50%` to `5.00%` (**`-86.7%`** per run, `-73.7%` per instance); `100%` adherence to concurrency `<= 6` and `Fail-2`; final `Gate 2` pass rate **`98.54%`** (`135/137`, blocking `#63` and `#76`); all **`30`** control-plane unit tests (`21` precheck + `9` gate) passing |

Rolling out the entire stack on day one invites unnecessary operational friction; adopting it across three progressive stages ordered by side-effect risk and validated against real telemetry holds up far better. On **Day 1 (zero-invasion stop-bleed baseline)**, lock down individual session habits first: freeze active-session tool schemas and model bindings, place script checks and streaming retries under a `Fail-2` stop-loss, redirect command output to local logs with bounded `<= 50`-line tail reads, and enforce `<= 120`-line read slices alongside serial single-file small-chunk writes on the execution plane. By **Week 1 (multi-repo isolation skeleton)**, trim resident instructions down to a `< 100`-line microkernel (such as the `74`-line `SOUL.md`), centralize ledgers and deterministic gates inside single-writer `.harness/` files, and route pre-merge checks through clean zero-history blind audits. By **Month 1 (zero-token ops and subtraction)**, gate every periodic job behind `--precheck` and `[300s, 21600s]` shared backoff, activate dual-axis sentinels and `180K/260K` draining hot-swaps (paired immediately with fresh card creation and old-card closure), and prune negative-ROI visual ornaments and stale rules using `telemetry.tsv`.

![Three-stage progressive rollout roadmap across the five-part engineering architecture (Day 1, Week 1, Month 1)](/images/posts/en/p05-fig3-five-part-adoption-checklist-styleC.png)

### 4.2 Three Physical Boundaries of Unattended Operations and Series Closing

Deterministic pipelines eliminate known structural waste, yet unattended operations still operate inside three physical boundaries. The first boundary is the **false-negative blind spot of deterministic `--precheck` probes**. Local stdlib scripts inspect only structured indicators already encoded in the probe: process exit codes, manifest hash drift, log error signatures, and numeric threshold crossings. They cannot catch novel silent semantic degradation that never breaks a syntactic invariant, such as an upstream endpoint continuing to return HTTP `200` with schema-valid JSON while quietly truncating semantic fields or steadily losing answer accuracy. Because of that blind spot, `--precheck` serves to block high-frequency empty burn while low-frequency end-to-end canary probes and periodic human sampling remain necessary to catch unmodeled regressions.

The second boundary is the **cooldown delay coupling introduced by a global shared backoff circuit breaker**. Routing twenty-plus repositories through one shared breaker state file stops synchronized quota-reset storms at the source, at the explicit cost of coupling backoff windows across unrelated failure domains. If one noisy external dependency or brief regional network flap pushes the shared cooldown up to several thousand seconds or all the way to the `21,600s` ceiling, an independent genuine failure erupting in a separate repository during that interval must wait out the global timer before its probe escalates. Production setups should partition breaker state files by true failure domain (isolating model probes that share an upstream quota pool from purely local build-health checks) and preserve a manual state-reset command for immediate operator override.

The third boundary is the **static approximation limit of fixed `180K/260K` token watermarks across tasks with differing information densities**. Raw token volume serves only as a coarse proxy for effective attention capacity inside a context window. A `180K`-token session padded with repetitive build logs exerts far less mid-context attention pressure than a `120K`-token session packed with dense cross-module invariant reasoning: high-density reasoning windows often exhibit subtle constraint forgetting well before crossing `180K`, whereas small single-file edits under `10K` tokens gain nothing from the overhead of watermark rotation and card handoff. The dual watermarks function solely as conservative upper bounds that require periodic recalibration against rework rates and disconnect trends in `telemetry.tsv`.

Seven months of live iteration across two machines and three host runtimes ultimately settle into one plain engineering habit: measure real loss in a production ledger before adding any deterministic guardrail, and delete any rule or interface flourish that fails to lower stream disconnects, pre-merge rework, or uncached token spend across continuous runs just as decisively as I removed the in-chat Markdown status dashboard. This completes the five-part engineering series; full version timelines, cross-part metric anchors, and raw empirical references remain consolidated in the unified truth index at [Series Overview (Part 1)](/en/posts/overview-plugin-plus-bot/) for cross-lookup and reproduction.

| Part | Engineering Note Title and Direct Link | Core Deep-Dive Layer |
| :--- | :--- | :--- |
| **Overview** | [Series Overview (Part 1)](/en/posts/overview-plugin-plus-bot/) | Complete `v0.1.0` to `v0.13.6` and `Gen 0` to `Gen 4` empirical truth tables |
| **Part 1** | [137 Multi-Agent Production Runs: Replacing Monolithic Prompts with a 3-Plane Write-Isolated Control Plane](/en/posts/overview-plugin-plus-bot/) | Prefix KV Cache invalidation physics, three-plane write isolation, and three-way routing |
| **Part 2** | [From 98.21% Hook Timeouts to 1 ms Read-Only FTS5: Hot-Path Storage and Dual-Kernel Contracts (Sulde v0.1 to v0.12)](/en/posts/sulde-evolution-v01-to-v12/) | In-process read-only FTS5, Min-Max scale calibration, and four POSIX/NTFS kernel cracks |
| **Part 3** | [Zero Model Coupling, Sub-2 ms Shadow Telemetry, and 4D Pareto Gates: Steady-State Governance in Sulde v0.13](/en/posts/sulde-evolution-v13-governance/) | Zero model coupling, `< 2.0 ms` shadow telemetry, 4D Pareto gates, and `v0.13.6` steady-state freeze |
| **Part 4** | [A 74-Line Microkernel, Cross-Kernel Dual Locks, and Blind Red-Team Audits: Single-Writer Control Plane Across 23 Repos](/en/posts/bot-soul-microkernel-architecture/) | `74`-line `SOUL.md`, `gate.py` cross-kernel dual locks, `Gate 2` blind audits, and `N = 137` attribution |
| **Part 5** | After 84.64M Tokens in 25 Minutes: Zero-Token Prechecks, Dual-Axis Sentinels, and Watermark Hot-Swap Ops (this post) | Zero-token `--precheck`, shared backoff, dual-axis sentinels, four-state hot-swap, and ops boundaries |
