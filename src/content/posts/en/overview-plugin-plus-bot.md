---
title: "137 Multi-Agent Production Runs: Replacing Monolithic Prompts with a 3-Plane Write-Isolated Control Plane"
subtitle: "From 6.8x to 7.9x prefix-cache fracture billing amplification to an 86.7% drop in streaming disconnects: a seven-month dual-host ledger covering a 74-line control microkernel, zero-token deterministic scripts, and a 1 ms read-only sidecar."
description: "From 6.8x to 7.9x prefix-cache fracture billing amplification to an 86.7% drop in streaming disconnects: a seven-month dual-host ledger covering a 74-line control microkernel..."
lang: "en"
slug: "overview-plugin-plus-bot"
translationKey: "sulde-series-01"
pubDate: 2026-12-20
series: "3-Plane Multi-Agent Control Plane & Sulde"
seriesOrder: 1
tags:
  - "multi-agent"
  - "control-plane"
  - "kv-cache"
  - "architecture"
  - "sulde"
author: "EthanReedLabs"
readingTimeMinutes: 20
draft: false
heroImage: "/images/posts/en/p01-fig1-before-after-3plane-styleC.png"
---

> **Empirical Baseline**: This five-part series documents the production stack I operated over the past `7` months across dual Mac mini (macOS) and Windows hosts: the read-only sidecar plugin **Sulde** (`v0.1.0` to `v0.13.6`, `1,866` commits, `26` tags, spanning Claude Code, Codex, and Antigravity while governing `400` SHA-256-locked engineering specifications) paired with a single-writer control plane (`74`-line `SOUL.md` plus `.harness/`, collecting `N = 137` orchestrated production runs and `397` sub-agent instances across `23` repositories). All canonical measurements live in the [Series Overview (Part 1)](/en/posts/overview-plugin-plus-bot/).

## 1. Three Coupled Failure Modes of Monolithic Sessions and the 3-Plane Write-Isolated Topology

Local single-file completion works fine with a few paragraphs of prompt text, yet running continuously for seven months across `23` repositories, both macOS and Windows kernels, and three distinct agent hosts exposes a sharp architectural wall. Cramming engineering rules, dynamic tool mutations, repository reads and edits, self-review, and periodic polling into one monolithic long-lived session causes cost, connection stability, and output quality to fail simultaneously. My production ledger recorded three tightly coupled failure clusters. First, toggling write tools or switching models mid-session fractured the inference server's Prefix KV Cache (`cr = 0`), multiplying single-turn input billing by `6.8x to 7.9x` and accounting for `46.6%` of historical non-cached input spend. Second, my initial `23`-section, `13,708`-character orchestration template (`Protocol V2.0`), stacked onto long context windows that waited until `508.7K` tokens before triggering passive compaction, drove early multi-repo streaming disconnects to `37.50%` (`12 / 32`), while OS read-only bits threw `WinError 5` on NTFS and stateful plugin write locks deadlocked against native host sandboxes. Third, same-context self-review repeatedly missed subtle regressions, and periodic polling sessions that directly invoked an LLM triggered a thundering herd of `123` queued sessions upon quota reset, burning `84.64M` tokens in `25` minutes.

Every one of those failures traces back to a single conflation: forcing natural-language conversation context to act simultaneously as an immutable KV cache prefix, a mutable cross-repo state ledger, and a concurrency mutex. To break that coupling, I refactored the monolithic prompt into a **3-plane architecture with physically isolated write boundaries**. The **Control Plane** keeps only a resident `74`-line `SOUL.md` microkernel dedicated to task decomposition and final acceptance; it reads no large source trees and edits no business code, routing all mutable ledger state into the single-writer `.harness/` directory, compressing the orchestration protocol by `63.46%` to the `5,009`-character `Protocol V3.0` with per-repo red lines compiled at dispatch, and proactively hot-swapping windows at `180K/260K` token watermarks. The **Execution Plane** dispatches each work unit to a short-lived `< 100K` worker assisted by the in-process, read-only SQLite FTS5 sidecar `Sulde`, which delivers advisory context at `p50 = 1 ms` (`2,709` consecutive calls with zero timeouts) under strict `advisory-v1` zero-veto semantics. The **Verification Plane** runs zero-token `.harness/scripts/gate.py` dual-lock checks before handing the diff to a clean-context `Gate 2` red-team blind review stripped of author rationale. Across `137` production runs, streaming disconnects fell to `5.00%` (an `86.7%` drop per run and a `73.7%` drop per sub-agent instance), and final blind-review pass rate reached `98.54%` (`135 / 137`), intercepting two P1 regressions (`#63` and `#76`) before merge.

![Before and after architecture contrasting monolithic multi-agent failure modes against the 3-plane write-isolated control plane](/images/posts/en/p01-fig1-before-after-3plane-styleC.png)

The five articles in this series partition the stack into non-overlapping system layers so each mechanism lives in one authoritative place. This opening article establishes the physics of Prefix KV Cache block-chain invalidation, maps the empirical boundaries where natural-language instructions fail, and derives the three-way routing contract between prompts, zero-token scripts, and fresh sessions. Part 2, [From 98.21% Hook Timeouts to 1 ms Read-Only FTS5: Hot-Path Storage and Dual-Kernel Contracts (Sulde v0.1 to v0.12)](/en/posts/sulde-evolution-v01-to-v12/), drops into the hot-path storage layer to explain how `Sulde` cut hook timeouts from `98.21%` to `1 ms` read-only FTS5, resolved Min-Max empty-set false positives, and closed four macOS/Windows kernel divergences. Part 3, [Zero Model Coupling, Sub-2 ms Shadow Telemetry, and 4D Pareto Gates: Steady-State Governance in Sulde v0.13](/en/posts/sulde-evolution-v13-governance/), details zero model coupling, sub-`2.0 ms` shadow injection telemetry, and the four-dimensional Pareto gate that rewards deleting stale rules. Part 4, [A 74-Line Microkernel, Cross-Kernel Dual Locks, and Blind Red-Team Audits: Single-Writer Control Plane Across 23 Repos](/en/posts/bot-soul-microkernel-architecture/), dissects the `74`-line `SOUL.md`, `gate.py` cross-kernel dual-lock protocol, the `Gate 2` information firewall, and cohort attribution across all `137` runs. Part 5, [After 84.64M Tokens in 25 Minutes: Zero-Token Prechecks, Dual-Axis Sentinels, and Watermark Hot-Swap Ops](/en/posts/bot-anti-burn-deterministic-ops/), closes with zero-token prechecks, cross-invocation shared backoff circuit breakers, and four-state drain-and-swap runtime operations.

## 2. Prefix KV Cache Rolling Block-Hash Invalidation Physics and Control-Plane Freeze Boundaries

### 2.1 Predecessor Dependence in Block-Chain Hashing and Quadratic Prefill Amplification

Midway through a multi-repository task, a typical steady-state conversation sits near `120K` tokens arranged strictly from sequence offset zero: `1.5K` tokens of system instructions, `4.5K` tokens of tool definition schemas, `108K` tokens of accumulated interaction history (totaling `114K` cached prefix tokens at a `95%` hit rate), and `6K` tokens of fresh turn input appended at the tail. Modern inference servers reuse materialized GPU VRAM key-value tensors by computing a rolling block-chain hash over fixed-size token blocks starting from byte offset zero. The cache lookup key for block `i` binds three inputs together: the target model identifier, the predecessor digest of block `i - 1`, and the exact bytes of block `i`. Because tool schemas immediately follow the system prompt at an early upstream offset (`t0` near `1.5K`), dynamically exposing or hiding a single write tool or tweaking one parameter description mutates the digest at offset `1.5K`. That mutation propagates sequentially through every subsequent block key, invalidating the downstream `4.5K` of tool schemas plus all `108K` of untouched conversation history (`112.5K` cached suffix tokens). Combined with the `6K` new turn input, `118.5K` tokens drop back to uncached recomputation, collapsing cache hit rate from `95%` to `1.25%`. Switching models in place is even harsher: key-value projections from distinct weight matrices are mathematically incompatible, forcing hit rate directly to zero (`cr = 0`).

Plugging those token counts into mainstream inference billing equations reproduces the exact invoice spikes observed in production. Let uncached input unit price equal `1.0x`, cached prefix read discount equal `0.1x`, and cache-miss write multiplier equal `1.0x` on implicit-caching endpoints or `1.25x` on explicit `5`-minute TTL write-caching endpoints. With a frozen prefix, the `114K` cached tokens bill at `0.1x` (`11.4K` equivalent tokens), and adding `6K` fresh input yields an effective single-turn bill of `17.4K` (implicit) to `18.9K` (explicit) equivalent tokens. Mutating a single tool schema field at offset `1.5K` preserves hits only on the leading `1.5K` system prompt (`0.15K` equivalent), pushing the remaining `118.5K` into miss billing and driving effective single-turn cost to `118.65K` (implicit) or `148.28K` (explicit), a `6.82x to 7.85x` jump. An in-place model switch forces all `120K` tokens through miss billing at `120.0K` to `150.0K` equivalent tokens, amplifying cost by `6.90x to 7.94x` (summarized as `6.8x to 7.9x`). That single physical mechanism explains why retrospective telemetry from my dual-axis non-cache sentinel traced `46.6%` of all historical non-cached input spend straight back to `cr = 0` cold recomputations.

GPU prefill compute and time-to-first-token (TTFT) suffer an even steeper quadratic penalty. Inside causal self-attention layers governed by a lower-triangular attention mask, a full cold recomputation evaluates `T(T + 1) / 2` token-pair interactions across the entire sequence. Under steady-state prefix reuse with `T_hit` cached tokens and `Delta_T` fresh tokens, incremental prefill evaluates only `Delta_T * T_hit + Delta_T * (Delta_T + 1) / 2` cross-attention pairs. At `T = 120K` and `Delta_T = 6K`, full cold recomputation demands `10.26x` as much self-attention compute as steady state, while position-wise feed-forward network (FFN) layers scale linearly with uncached token count by `120K / 6K = 20.0x`, multiplying total prefill compute by `10x to 20x`. On short follow-up turns (`Delta_T = 2K`), the same invalidation amplifies attention compute by `30.25x` and FFN compute by `60.0x`. TTFT immediately degrades into the ten-second range; when that latency spike collides with a long silent output generation, upstream connections drop rapidly. In an early incident, a single-turn concurrent rewrite of roughly `66KB` of documentation triggered `76` streaming API errors and `9` cold recomputations, consuming `2.78M` non-cached tokens in one run.

![Prefix KV Cache avalanche mental model illustrating why mutating one tool schema field multiplies turn billing nearly eightfold](/images/posts/en/p01-fig2-kv-cache-avalanche-styleC.png)

### 2.2 Measured Costs of Two Eliminated Designs, Hardened Audit Slice, and Freeze Boundaries

Before converging on a frozen control plane, I built and later retired two expensive architectural alternatives. The first was a **dynamic tool-gating plugin** that toggled tool schemas mid-session along a three-step lifecycle: start read-only for exploration, mount write tools for editing, and revert to read-only for verification. Flipping schemas just twice in a single task billed `237.3K to 296.55K` equivalent tokens across two transition turns; subtracting two steady-state baseline turns (`34.8K` implicit or `37.8K` explicit) left `202.5K to 258.75K` of pure waste, discarding `11.6 to 13.7` steady-state turns of budget per task. Worse, stateful write-gating hooks in `Sulde v0.8.0` repeatedly deadlocked against asynchronous native host sandboxes, prompting me to retire dynamic tool toggling in `v0.8.13` and lock in session-wide tool freezing alongside `advisory-v1`. The second discarded design combined **in-place model switching with an inline Markdown status board** redrawn at the bottom of every assistant reply. Switching models mid-window wiped VRAM caches directly, while redrawing status tables burned expensive output tokens and pushed conversation length toward passive compaction faster. Removing the inline board in favor of `0`-token native host views and moving heavy coding plus `Gate 2` blind review into separate short-lived sessions finally stabilized controller hit rate at `95%`.

To catch upstream prefix drift deterministically during protocol revisions and offline trace audits, I condensed the rolling block-hash model into an `80`-line pure standard-library Python module. The implementation enforces domain-separated, length-prefixed SHA-256 chaining (`s={len(sb)}:` and `p={len(pb)}:`) so crafted stage names or pipe characters inside payloads can never cause delimiter-concatenation collisions. Input guards explicitly reject Python booleans masquerading as integers (since `bool` subclasses `int`), non-finite floating-point values (`NaN` and `Inf`), out-of-range pricing parameters, and malformed chain tuples before computing the first break stage, implicit or explicit effective billing amplification, causal self-attention prefill amplification, and FFN prefill amplification:

```python
from __future__ import annotations
import hashlib, math
from collections.abc import Sequence
from typing import NamedTuple

class PrefixSegment(NamedTuple):
    stage: str
    payload: str
    tokens: int

def _require_pos_int(val: object, name: str) -> int:
    if isinstance(val, bool) or not isinstance(val, int) or val <= 0:
        raise ValueError(f"{name} must be a positive int")
    return val

def _require_rate(val: object, name: str, lo: float, hi: float) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val):
        raise ValueError(f"{name} must be a finite float")
    if not (lo <= (f := float(val)) <= hi):
        raise ValueError(f"{name} out of range [{lo}, {hi}]")
    return f

def _validate_chain(chain: object, name: str) -> list[tuple[str, str, int]]:
    if not isinstance(chain, Sequence) or isinstance(chain, (str, bytes, bytearray)) or not chain:
        raise ValueError(f"{name} must be a non-empty sequence of 3-tuples")
    out: list[tuple[str, str, int]] = []
    for item in chain:
        if not isinstance(item, tuple) or len(item) != 3:
            raise ValueError(f"{name} entries must be (stage, digest, tokens) 3-tuples")
        stage, digest, tok = item
        if not isinstance(stage, str) or not stage.strip() or not isinstance(digest, str) or not digest.strip():
            raise ValueError(f"{name} stage and digest must be non-empty strings")
        out.append((stage, digest, _require_pos_int(tok, f"{name}.tokens")))
    return out

def build_prefix_chain(model_id: str, segments: Sequence[PrefixSegment]) -> list[tuple[str, str, int]]:
    if not isinstance(model_id, str) or not model_id.strip():
        raise ValueError("model_id must be a non-empty str")
    if not isinstance(segments, Sequence) or isinstance(segments, (str, bytes, bytearray)) or not segments:
        raise ValueError("segments must be a non-empty sequence of PrefixSegment")
    prev = hashlib.sha256(f"model:{model_id.strip()}".encode("utf-8")).hexdigest()
    chain: list[tuple[str, str, int]] = []
    for seg in segments:
        if not isinstance(seg, PrefixSegment):
            raise ValueError("each segment must be a PrefixSegment instance")
        if not isinstance(seg.stage, str) or not seg.stage.strip() or not isinstance(seg.payload, str):
            raise ValueError("stage must be non-empty str and payload must be str")
        tok = _require_pos_int(seg.tokens, f"tokens[{seg.stage}]")
        sb, pb = seg.stage.encode("utf-8"), seg.payload.encode("utf-8")
        h = hashlib.sha256(f"v1|{prev}|tok={tok}|s={len(sb)}:".encode("utf-8"))
        h.update(sb); h.update(f"|p={len(pb)}:".encode("utf-8")); h.update(pb)
        prev = h.hexdigest()
        chain.append((seg.stage, prev, tok))
    return chain

def audit_prefix_transition(
    cached_chain: Sequence[tuple[str, str, int]], turn_chain: Sequence[tuple[str, str, int]],
    steady_hit_tokens: int, read_discount: float = 0.10, write_multiplier: float = 1.0,
) -> dict[str, float | int | str | None]:
    c_list, t_list = _validate_chain(cached_chain, "cached_chain"), _validate_chain(turn_chain, "turn_chain")
    alpha = _require_rate(read_discount, "read_discount", 0.0, 1.0)
    beta = _require_rate(write_multiplier, "write_multiplier", 1.0, 5.0)
    total_tokens, steady_hit = sum(t for _, _, t in t_list), _require_pos_int(steady_hit_tokens, "steady_hit_tokens")
    if steady_hit >= total_tokens:
        raise ValueError("steady_hit_tokens must be < total_tokens")
    hit_tokens, break_stage = 0, None
    for idx, entry in enumerate(t_list):
        if idx < len(c_list) and c_list[idx] == entry: hit_tokens += entry[2]
        else: break_stage = entry[0]; break
    miss_tokens, steady_miss = total_tokens - hit_tokens, total_tokens - steady_hit
    steady_billed, actual_billed = steady_hit * alpha + steady_miss * beta, hit_tokens * alpha + miss_tokens * beta
    steady_attn = steady_miss * steady_hit + (steady_miss * (steady_miss + 1)) // 2
    actual_attn = miss_tokens * hit_tokens + (miss_tokens * (miss_tokens + 1)) // 2
    return {
        "hit_tokens": hit_tokens, "hit_rate": round(hit_tokens / total_tokens, 6), "break_stage": break_stage,
        "steady_billed_tokens": round(steady_billed, 2), "actual_billed_tokens": round(actual_billed, 2),
        "cost_amplification": round(actual_billed / steady_billed, 2),
        "attn_prefill_amplification": round(actual_attn / steady_attn, 2),
        "ffn_prefill_amplification": round(miss_tokens / steady_miss, 2),
    }
```

Deploying client-side prefix freezing in production requires respecting three physical and operational boundaries where byte invariance alone ceases to help. First, keeping client request bytes identical cannot prevent server-side VRAM eviction once an inference cluster's `5 to 60` minute idle TTL expires; resuming a session after a long break or accidentally clicking a retired sidebar card in the host UI wakes an evicted window and triggers a full cold start (Part 5 dissects the `820K` cold recomputation incident caused by that exact UI slip). Second, a `95%` cache hit rate reduces input token pricing and TTFT while leaving middle-of-context attention dilution completely intact; once a control-plane window crosses the `180K` soft watermark or `260K` hard watermark, I still flush durable task anchors into `.harness/` and proactively hot-swap to a fresh window to zero out accumulated noise. Third, one-off lightweight tasks totaling under `10K` input tokens across `1 to 2` round trips experience an absolute tool-change cost delta of only a few thousand tokens, making single-session direct execution far cleaner than imposing heavy freeze-and-dispatch machinery.

## 3. Hard Ceilings of Natural-Language Instructions: Same-Source Review, Periodic Polling, and Cross-Kernel Mutual Exclusion

### 3.1 Same-Session Self-Review Blind Spots Under Conditional-Generation Path Dependence

Even with a frozen prefix holding a `95%` cache hit rate, asking the same session that just wrote a patch to audit its own work hits a fundamental boundary of autoregressive conditional generation. Every review token is decoded conditionally on the full preceding trajectory, so self-attention weights remain tightly anchored to earlier design assumptions, debugging rationalizations, and partial test summaries already cached in VRAM. Under that conditioning, the decoder systematically explains away edge cases instead of trying to falsify hidden premises. Across my `137` production runs, `45.26%` (`62 / 137`) failed verification on the first attempt and were sent back by deterministic tests or first-round blind review prior to merge. Both P1 regressions captured in the ledger, incident `#63` (a silent template overwrite) and incident `#76` (a missing lazy-import path in the release entry point, both examined in Part 4), sailed right past implementation-session self-checks and green local unit tests before a zero-history independent red-team reviewer caught them.

Before isolating verification into a fresh session, I attempted to patch same-window self-review with adversarial audit templates. After coding finished, I appended multi-point checklists and explicitly instructed the model to adopt a hostile auditor persona and scrutinize every changed line. That patch collapsed immediately in practice: appending role instructions to the tail of a `60K to 100K` author trajectory leaves every earlier justification and green test log intact inside the KV tensors while inflating input length and generation spend. Self-attention kept locking onto the author's prior narrative, reducing most self-audits to polite paraphrasing of earlier claims. Breaking same-source confirmation bias required abandoning in-window prompting entirely and spawning a brand-new, zero-history review session fed strictly the original contract, raw code diff, and raw verification evidence.

### 3.2 Cost and Reliability Mismatch of Running Periodic Boolean Checks on Inference Compute

Sustained multi-repository operations rely on continuous routine checks that resolve to discrete, deterministic booleans: inspecting background process exit codes, verifying manifest SHA-256 digests, scanning outputs against redaction regexes, counting file lines, or checking whether a work queue is non-empty. A pure standard-library Python script resolves every one of those checks in under a second with zero ambiguity and `0` tokens consumed. Delegating periodic polling to an LLM forces every tick to pay full matrix-multiplication inference and network round-trip latency just to evaluate a trivial boolean branch. Worse, periodic LLM sessions couple catastrophically with upstream quota resets: when rate limits lift, queued polling jobs fire in lockstep as a thundering herd. That exact coupling triggered my worst production burn incident, launching `123` queued sessions concurrently and consuming `84.64M` tokens in `25` minutes (Part 5 details the zero-token prechecks and shared backoff circuit breakers that eliminated this failure mode).

Before pushing every boolean check down to local scripts, I tested a compromise that stretched polling intervals and shrank each polling prompt to a few concise lines. Slowing the schedule and trimming prompt text only diluted steady-state consumption linearly while preserving the core architectural defect. Every cold scheduled wakeup still paid full `cr = 0` uncached input billing, probabilistic output still drifted whenever an upstream error log arrived truncated, and suspended cron jobs still accumulated during quota outages and fired simultaneously the moment capacity returned. Any condition decidable from local filesystem state, process exit codes, or structured ledgers belongs outside the natural-language loop altogether, reserving model inference strictly for genuine anomalies already confirmed by deterministic code.

### 3.3 POSIX/NTFS Lock Semantic Divergence and Asynchronous Host-Sandbox Double Deadlocks

During parallel multi-repository work, prompt-level prohibitions such as "never modify benchmark tests" or "never overwrite the shared progress ledger" carry zero operating-system enforcement. Early on, I tried protecting benchmark files with OS read-only file attributes. That workaround limped along on macOS POSIX because write permission on the parent directory still permits `unlink` and atomic replacement of a read-only file, yet failed immediately on Windows NTFS, where the kernel strictly blocks deletion and rename system calls on read-only attributes, causing `git checkout` and build cleanup steps to crash with `WinError 5` (Access Denied). Dropping down to inter-process file locking exposed a second OS fissure: POSIX advisory locks (`fcntl.flock`) and Win32 mandatory byte-range locks (`msvcrt.locking`) enforce incompatible contracts, while open NTFS directory handles trigger `WinError 32` during live plugin updates (Part 2 documents how I closed these dual-kernel seams, and Part 4 covers the cross-kernel dual-lock protocol).

A subtler concurrency hazard emerged along the boundary between sidecar plugin hooks and native host sandboxes. In `Sulde v0.8.0`, I experimented with adding a stateful cross-process write-approval lock inside synchronous sidecar hooks to hard-block risky mutations. However, Claude Code, Codex, and Antigravity each run their own asynchronous native permission sandboxes and approval state machines. Layering a second stateful write lock inside hook execution created two uncoordinated state machines sharing no unified clock or cancellation channel: when a host asynchronously approved or retried an action, stale plugin lock state rejected it outright, or the hook blocked indefinitely waiting on a signal the host would never emit. That double-deadlock failure drove `v0.8.13` to formalize `advisory-v1` with zero execution veto, returning all write authority exclusively to native host sandboxes and human engineers.

### 3.4 Quantitative Comparison of Three Engineering Tracks Across Five Dimensions

Prefix KV Cache physics and the three natural-language failure ceilings divide multi-agent engineering into three distinct architectural tracks. The first track is the monolithic long-prompt session, which avoids upfront orchestration plumbing yet packs rules, code edits, and self-review into one continuously expanding window. The second track is the heavy intercepting plugin, which injects synchronous cold-start rerankers and stateful write-approval gates directly into host hook paths. The third track is my active 3-plane write-isolated control plane, which physically separates orchestration, execution, and verification along write-permission boundaries. The first two tracks paid severe operational penalties in long-window collapse and synchronous hook deadlocks respectively; grounded in seven months of dual-host measurements, the five-dimension trade-off matrix looks like this:

| Evaluation Dimension | Monolithic Long Prompt (Single Mixed Session) | Heavy Intercepting Plugin (Sync Cold Start + Dynamic Gating) | 3-Plane Write-Isolated Control Plane (Active Architecture) |
| :--- | :--- | :--- | :--- |
| **Sync Interaction Latency** | `0 ms` local hook overhead, yet long-sequence TTFT worsens steadily as context grows | Synchronous cold-start subprocess `> 5,000 ms` (measured timeout rate **`98.21%`**, `110 / 112`) | In-process read-only SQLite FTS5 at **`p50 = 1 ms`**, `2,709` consecutive calls with `0` timeouts |
| **KV Cache Stability** | Static prefix initially, yet passive compaction at overflow (measured `508.7K`) forces full recompute | Dynamic write-tool toggles fracture prefix (`cr = 0`), multiplying single-turn billing by `6.8x to 7.9x` | `74`-line resident microkernel plus frozen tool schemas, `< 100K` workers plus `180K/260K` hot-swap |
| **Multi-Host and Cross-OS** | Copy-pasting text is simple, yet rules drift quickly across repositories and host runtimes | Coupled to a single host's hook API, exposing severe POSIX vs. Win32/NTFS lock semantic splits | Pure Python standard library, zero shell wrappers, `100%` zero model coupling across three hosts and two kernels |
| **Concurrency and Tamper Guard** | Zero kernel mutual exclusion; concurrent sessions reliably overwrite shared progress ledgers | Stateful write-approval locks desynchronize from native host sandboxes and trigger double deadlocks | Single-writer `.harness/` ledger plus hash-based advisories plus kernel-atomic leases (zero `WinError 5`) |
| **Defect Interception** | Same-session self-review stays anchored to prior reasoning and misses subtle regressions | Limited to surface static blocklists; blind to systemic degradation from localized patches | `0`-token deterministic scripts upfront plus clean-context `Gate 2` blind review (`98.54%` final pass rate) |

## 4. Three-Way Routing Contract (Prompt, Zero-Token Script, Clean Session) and System Envelopes

### 4.1 Converging Six Engineering Floors into a Three-Way Daily Routing Contract

Translating KV cache physics and natural-language ceilings into daily operational decisions collapses the six engineering floors cataloged in the [Series Overview (Part 1)](/en/posts/overview-plugin-plus-bot/) into a single three-way routing contract. Before adding any new constraint, guard, or workflow step, I decide within three seconds whether it belongs inside a prompt, inside a local deterministic script, or inside a freshly spawned clean session. Content placed in a **Prompt** directly serves the zero-veto authority and prefix-cache freeze floors, admitting strictly session-immutable semantic contracts: the resident `74`-line `SOUL.md` microkernel in the control plane, per-repository red lines compiled once at dispatch time, and read-only historical advisories injected by `Sulde` within `p50 = 1 ms` under `advisory-v1`. Provided tool schemas stay frozen and model identity never changes mid-window, the active prefix consistently preserves its `95%` cache hit rate and eliminates `6.8x to 7.9x` billing amplification.

Every check or state mutation with crisp input/output boundaries and discrete boolean truth conditions serves the single-writer consistency and deterministic offloading floors and goes directly into **`0`-token local deterministic scripts**. That boundary owns all single-writer ledger persistence inside `.harness/`, hash-based tamper advisories that replace brittle OS read-only bits, kernel-atomic leases that prevent multi-session state clobbering, redaction regex scanners, routine health prechecks, and context-window watermark monitors. Writing every script in pure standard-library Python with zero shell wrappers and zero bytecode pollution collapses checks that previously relied on LLM guesswork or token-burning cron loops down to sub-second execution at `0` tokens, while absorbing every path, encoding, and lock semantic mismatch across two OS kernels and three host runtimes in one deterministic code layer.

Any step demanding an independent reasoning stance, high-risk code modification, or recovery from long-window degradation serves the short-lived isolation circuit-breaker and blind-review reversible-rollback floors and mandates **spawning a fresh clean session**. The execution plane dispatches each subtask to an isolated `< 100K` short-lived worker bounded by at most `6` concurrent workers per terminal, `<= 120`-line chunked reads on large files, small sequential disk writes per file, and a `Fail-2` circuit breaker that halts immediately after two consecutive identical errors. Once the control plane reaches its `180K/260K` watermark, it flushes task anchors to `.harness/` and swaps into a brand-new window to zero out accumulated prefix noise. Prior to merging into main, a zero-history `Gate 2` red-team session audits the patch without author conversation history or oral rationale, while rule and skill changes pass quantitative replay gates backed by byte-level rollback. The figure below condenses this three-way routing discipline into a single-page operational cheat sheet:

![Three-way architectural routing cheat sheet showing when a requirement belongs in a prompt, a zero-token script, or a fresh clean session](/images/posts/en/p01-fig3-decision-cheatsheet-styleC.png)

### 4.2 Four System-Level Applicability and Non-Applicability Envelopes

Every engineering control plane operates inside a concrete physical envelope, and stretching it past those boundaries introduces subtle failure modes of its own. The first boundary is the **single-host local filesystem envelope**. Mutual exclusion under `.harness/` relies completely on local exclusive atomic file creation guaranteed by a single macOS APFS or Windows NTFS kernel (Part 4, [A 74-Line Microkernel, Cross-Kernel Dual Locks, and Blind Red-Team Audits: Single-Writer Control Plane Across 23 Repos](/en/posts/bot-soul-microkernel-architecture/), details the full dual-lock protocol). Once a workspace moves onto a network-mounted share such as NFS or SMB, client-side attribute caching and remote procedure call (RPC) retries weaken exclusive creation atomicity, leaving local directory locks unable to arbitrate concurrent writes from two separate physical machines targeting the same repository. Accordingly, synchronization between my Mac mini and Windows machines remains strictly governed by explicit Git commits and clean branch boundaries; local lock directories never serve as cross-host distributed locks.

The second boundary is the **theoretical post-sleep write window of wall-clock leases without monotonic fencing tokens**. Single-host leases determine liveness using a wall-clock expiration interval (defaulting to `7,200 s`) rather than requesting monotonically increasing fencing tokens from an external consensus service. If a lease-holding worker enters OS sleep, lid-close suspension, or process freeze long enough to exceed the TTL, a takeover worker can legitimately replace the expired lock and resume writing. Should the frozen original process wake afterward and fire a destructive mutation against an external stateful API that checks no monotonic version guard, a narrow stale-write race remains theoretically possible. Any integration calling irreversible external write endpoints must enforce client-generated idempotency keys or server-side optimistic concurrency checks on the downstream service itself.

The third boundary is the **common-mode blind spot shared by models within the same family when facing undocumented hardware or protocol errata**. Zero-history `Gate 2` blind review cleanly severs same-session context path dependence and caught both `#63` and `#76` even after local unit tests passed green. Yet isolating conversation history eliminates only trajectory bias; it leaves intact shared pretraining blind spots across instances of the same model family. When a change touches undocumented silicon or driver errata, closed-source binary wire edge cases, or tail latency and lock contention that manifest only under real concurrent load, both the author instance and the blind reviewer can overlook the exact same defect simultaneously. Independent blind review raises the floor on logical completeness while real-hardware integration suites and production-like load runs remain mandatory for physical correctness.

The fourth boundary is the **minimal-sufficiency exemption for small, side-effect-free tasks**. A `74`-line microkernel, `.harness/` compilation, short-lived worker dispatch, and blind red-team review trade fixed orchestration overhead for long-horizon reliability across `23` repositories. Whenever a task amounts to writing a thirty-to-fifty-line local utility script with zero external side effects, conducting a single read-only diagnostic check, or prototyping an early interface layout, forcing full task decomposition and lock acquisition costs more latency and complexity than the work itself; running directly inside one lightweight session is the right engineering call. With prefix-cache physics, natural-language limits, and these four system envelopes established, Part 2, [From 98.21% Hook Timeouts to 1 ms Read-Only FTS5: Hot-Path Storage and Dual-Kernel Contracts (Sulde v0.1 to v0.12)](/en/posts/sulde-evolution-v01-to-v12/), descends into the execution-plane sidecar `Sulde` (`v0.1` to `v0.12`), unpacking OS kernel and SQLite VFS mechanics that pushed synchronous hooks from a `98.21%` timeout rate down to `1 ms` read-only retrieval while fixing Min-Max false-positive distortion, `WinError 193` silent empty logs, and four cross-kernel seams.
