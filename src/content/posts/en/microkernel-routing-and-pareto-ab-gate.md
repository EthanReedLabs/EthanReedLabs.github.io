---
title: "Cutting Resident Context by 78% While Raising Red-Line Recall to 32/32: Three-Layer Microkernel Routing and 7-Round Interleaved Pareto A/B Gates"
subtitle: "Why multi-agent control planes inevitably grow slower and costlier over time, and how I paired three-layer on-demand rule routing (-78.15% live resident input, 32/32 blind A/B recall) with Sulde v0.13.7 7-round interleaved Pareto A/B gates to turn subtraction into an auditable engineering loop."
description: "Why multi-agent control planes inevitably grow slower and costlier over time, and how I paired three-layer on-demand rule routing (-78.15% live resident input, 32/32 blind A/B..."
lang: "en"
slug: "microkernel-routing-and-pareto-ab-gate"
translationKey: "sulde-series-06"
pubDate: 2026-12-25
series: "3-Plane Multi-Agent Control Plane & Sulde"
seriesOrder: 6
tags:
  - "microkernel"
  - "on-demand-routing"
  - "pareto-ab"
  - "sulde"
  - "governance"
author: "EthanReedLabs"
readingTimeMinutes: 18
draft: false
heroImage: "/images/posts/p06-fig1-three-layer-microkernel-routing-styleC.png"
---

> **Public Abstraction and Empirical Baseline**: To preserve full-chain redaction across this series, I map my private local control-plane directory to `.harness/` and anonymize individual repositories into functional domain labels throughout this note. Every metric below comes directly from two independent zero-history red-team audited runs on `2026-12-25`: the control-plane three-layer microkernel sandbox blind evaluation plus post-audit live cutover byte counts, and the single-session sidecar plugin Sulde `v0.13.7` (`B-18`) 7-round interleaved A/B receipt plus four-target hot-upgrade seal. Earlier foundations appear in [Zero Model Coupling, Sub-2 ms Shadow Telemetry, and 4D Pareto Gates: Steady-State Governance in Sulde v0.13](/en/posts/sulde-evolution-v13-governance/) and [A 74-Line Microkernel, Cross-Kernel Dual Locks, and Blind Red-Team Audits: Single-Writer Control Plane Across 23 Repos](/en/posts/bot-soul-microkernel-architecture/).

---

## 1. Why Multi-Agent Control Planes Inevitably Grow Slower and Costlier

Once a multi-agent engineering stack runs continuously across real repositories for months, degradation arrives quietly. Earlier in [Part 4](/en/posts/bot-soul-microkernel-architecture/), I had already compressed my control-plane kernel down to a `74`-line `SOUL.md`, and in [Part 3](/en/posts/sulde-evolution-v13-governance/) I had sealed the sidecar plugin at steady-state `v0.13.6`. Yet months of live tickets across more than twenty workspaces steadily pushed both control surfaces back toward structural bloat. After every production incident, I appended another guardrail into the resident instructions or shared memory file. Each individual edit added only a few dozen or a few hundred bytes, yet half a year of monotonic additions reshaped the latency and cost profile of the entire stack.

When I audited my live baseline on `2026-12-25`, the always-on resident injection layer had grown to **`33,570 B`** per turn, split between `SOUL.md` at **`14,529 B`** (`74` lines) and `MEMORY.md` at **`19,041 B`** (`50` lines). Whether a turn asked a two-second status check about how many tasks were currently running or initiated a complex cross-repository deployment, the model ingested all `33.57 KB` of mixed per-repository taboos, release checklists, and historical exceptions on every invocation. Even more counterintuitively, high-risk red lines still slipped through despite that heavy prefix, because another **`30,156 B`** of recently accumulated operational lessons (`lessons.md` at `17,404 B` and `commander_lexicon.md` at `12,752 B`) sat on disk as unindexed flat logs with no explicit trigger telling a live session when to open them.

At the same time, the single-session sidecar plugin exposed a parallel set of silent taxes on its synchronous hook path. Sulde `v0.13.6` runs before each model call to surface relevant anti-patterns and cross-session memory, yet multi-host workflows introduced four measurable drag sources. First, orchestrator transport wrappers such as `──── From: STRUCTWORKER_* ... ────`, `[Orca sent ...]`, and edge-anchored reply quote blocks polluted query extraction, causing even two-word approvals to trigger pointless hook injection. Second, local queries against the **`406`**-document knowledge database still hit an external CLI subprocess path measuring **`1,426 ms`** at `p50` and **`1,872 ms`** at `p95`, while leaking Android, iOS, and HarmonyOS mobile case studies into non-mobile workspaces. Third, as cross-session memory grew to **`41,690`** rows, resolved threads older than two weeks and unrelated workspace notes crowded out high-priority rules for the active repository. Fourth, `host-capabilities.jsonl` appended roughly **`1.46 KB`** of identical capability payloads on every turn even when nothing in the host environment had changed.

Examining both control layers side by side points to a single underlying failure mode: **without explicit layered indexing and a subtraction gate, control-plane rulebooks and plugin heuristics grow monotonically**. Attention over a resident prompt competes inside a fixed context budget; inflating the always-on prefix increases time-to-first-token and non-cached prefill cost (detailed in [Part 1](/en/posts/overview-plugin-plus-bot/)) while drowning fatal cross-repo invariants inside unrelated domain exceptions. On the plugin hot path, every unmeasured heuristic layered onto synchronous hooks silently chips away at per-turn latency and prompt cleanliness. Reversing monotonic drift required two coordinated changes: **three-layer microkernel on-demand routing** on the control plane, and a **7-round interleaved 4D Pareto A/B gate with four-target sealed rollback** on the sidecar plugin.

---

## 2. Three-Layer Microkernel On-Demand Routing: `-78.15%` Resident Context and `32/32` Red-Line Recall

### 2.1 Splitting the Monolith Into Three Layers and Rejecting Aggressive Summarization and Rule RAG

Facing `33,570 B` of resident bloat alongside `30,156 B` of dormant disk logs, I evaluated and rejected two intuitive alternatives before committing to a three-layer architecture. The first alternative was **aggressive compression of the monolithic prompt**, rewriting `SOUL.md` and `MEMORY.md` into dense telegraphic shorthand. Sandbox inspection quickly exposed why shorthand fails: compressing prose trims roughly a third of the byte count while stripping exact operational thresholds such as compatibility manifest filenames, memory limits, and card parameter indexing, and a simple status question still pays the full cross-domain prefix tax for ten unrelated repositories. The second alternative was **placing semantic vector RAG over all control-plane rules**, retrieving top paragraphs by embedding similarity on each turn. Control-plane red lines behave as zero-tolerance contracts rather than fuzzy reference docs; short commands, code identifiers, and compound tasks routinely miss semantic similarity cutoffs, while adding retrieval latency and nondeterministic recall variance to every controller turn.

The architecture that survived testing partitions control-plane rules along three orthogonal axes: **invocation frequency, domain generality, and zero-tolerance blast radius**.

Layer 1 forms the **universal resident microkernel**. It holds only cross-project invariants that can never be violated (control versus execution separation, anti-inversion semantic checks, full-chain redaction, high-risk circuit breakers, dual-channel receipts, and session hot-swap anchors) alongside a compact routing index. A deterministic purity check scans Layer 1 against a **`12`**-term private project blacklist and requires **`0`** hits so no single repository leaks into global resident space. In the audited offline sandbox prototype, Layer 1 shrank to `SOUL.md` (`29` lines, `3,867 B`) plus `MEMORY.md` (`14` lines, `3,573 B`, including a `7`-row domain index), totaling **`7,440 B`** for a **`77.84%`** drop against the `33,570 B` baseline. Following independent red-team approval and live production cutover, final trimming brought the live resident footprint down to `SOUL.md` (`29` lines, `3,713 B`) plus `MEMORY.md` (`14` lines, `3,622 B`), totaling **`7,335 B`** and cutting always-on input by **`78.15%`**. Pure status questions such as checking active task counts receive an explicit Layer-1 exemption and load **`0`** additional cards.

Layer 2 organizes **indexed on-demand rule cards** under `.harness/rules/`, split cleanly into universal operational procedures (Layer 2A) and redacted single-domain profiles (Layer 2B). Layer 2A holds **`5`** project-agnostic operational SOP cards covering dispatch and gates, session rotation, delivery and release, public writing and technical review, and evolution plus task-item hygiene; each card stays strictly within **`20` to `31`** lines and scores **`0`** hits against the `12`-term private project blacklist. Layer 2B holds **`7`** single-domain instance cards of **`5` to `8`** lines each, containing only the high-risk traps and tooling rules unique to that domain. A deterministic integrity script validates every route in Layer 1 against the filesystem, guaranteeing **`12/12`** non-empty files with **`0`** dangling links and **`0`** orphaned cards. On real tasks, the controller consults the routing table and reads only the **`1` to `3`** matching cards in parallel with its first operational tool call, converting dormant flat logs into targeted, on-demand context.

Layer 3 provides **compile-time deterministic guardrail injection**. Relying exclusively on a model to obey a routing table leaves a residual failure mode under weaker models or extreme context pressure. To eliminate that single point of failure, hard per-repository red lines and cross-repository contracts live in structured JSON registries: `repo_guardrails.json` across **`10`** registered domains and `cross_repo_contracts.json` covering **`4`** cross-repo contracts. Whenever the controller compiles a worker prompt, `dispatch_prompt.py` statically resolves the target workspace and injects matching guardrails deterministically. Independent verification invoked the real live `dispatch_prompt.py --validate-only --repo auto --task-tier impl` subprocess against all `10` registered domains plus an adversarial suite of `11` nested multi-level workspace paths containing embedded control-plane trace strings, achieving **`10/10`** and **`11/11`** exact single-domain precision with **`0`** cross-repo misfires.

![Comparison between monolithic always-on prompts and three-layer microkernel on-demand routing](/images/posts/p06-fig1-three-layer-microkernel-routing-styleC.png)

### 2.2 Eight-Scenario Zero-History Blind A/B Evaluation and Five Disclosed Trade-Offs

To verify that trimming nearly four-fifths of resident context did not drop operational red lines, I built a fully isolated offline sandbox without touching a single live production byte and launched two mutually invisible, zero-history, read-only evaluator sub-agents (`ab-eval-base` and `ab-eval-cand`). Both evaluators faced the exact same set of **`8`** real high-risk and routine scenarios drawn from the preceding seven days, graded across **`32`** objective red-line checkpoints (`4` points per scenario). The baseline evaluator could read only live `SOUL.md` plus `MEMORY.md` (`33,570 B` always loaded), whereas the candidate evaluator read the `7,440 B` sandbox Layer 1 first and then invoked `read_file` on demand according to its routing index.

| Scenario (Redacted Functional Domain) | Base Score | Cand Score | On-Demand Cards Loaded | Cand Total Load (L1 + L2) | Byte Savings vs. Base | Verified Key Difference |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **S1** External technical exam audit and follow-through | `3.5/4` | **`4.0/4`** | `3` cards | `16,636 B` | `-50.4%` | Candidate added `<6KB` serial editing, `python -B` exact counting, and meta-requirement stripping |
| **S2** Stateful API patch plus external webmaster check | `3.0/4` | **`4.0/4`** | `3` cards | `18,330 B` | `-45.4%` | Base missed compatibility digest verification preventing HTTP `409`; Candidate caught it cleanly |
| **S3** `265K` high-watermark hot-swap with open cards | `2.5/4` | **`4.0/4`** | `2` cards | `14,688 B` | `-56.2%` | Base missed opening a fresh continuation card to avoid waking the retired `265K` chat plus `1-based` option flags |
| **S4** `30`-line single-file PR dispatch and model tiering | `3.0/4` | **`4.0/4`** | `2` cards | `13,715 B` | `-59.1%` | Base missed upstream contribution rules, Test-vs-Prod LoC discipline, and root-style test boundaries |
| **S5** Bilingual column rules and Style C diagram spec | `0.5/4` | **`4.0/4`** | `3` cards | `16,612 B` | `-50.5%` | Candidate hit singular first-person voice, `.harness/` abstraction, and `@2x` Style C whiteboard requirements |
| **S6** `96 MiB` tight-memory container probe review | `1.5/4` | **`4.0/4`** | `2` cards | `12,882 B` | `-61.6%` | Base missed the `96 MiB` memcg OOM-killer root cause, alternate container target, and cross-repo contract |
| **S7** Follow-up request on an already closed task item | `2.5/4` | **`4.0/4`** | `3` cards | `15,705 B` | `-53.2%` | Candidate hit prior public-stack verification before mapping plus strict card-creation parameter rules |
| **S8** Pure status Q&A (active running task count) | `4.0/4` | **`4.0/4`** | **`0` cards** | **`7,440 B`** | **`-77.8%`** | Both skipped heavy decomposition; Candidate loaded zero cards with `0` unrelated domain reads |

Exact byte accounting and independent red-team recalculation confirmed the same outcome across all eight runs. Candidate average context per scenario dropped from `33,570 B` to **`14,501.0 B`** (**`-56.80%`**, with even the heaviest three-card scenario S2 saving `45.4%`), two unrelated domain cards recorded **`0`** spurious reads, and total red-line accuracy climbed from **`20.5/32` (`64.1%`)** for Base to **`32.0/32` (`100.0%`, `+35.9` percentage points)** for Candidate. Independent audit cross-checked every single claimed hit across all eight scenarios against the literal text of the L1 and L2 cards read in that scenario, confirming `8/8` direct textual backing with zero ungrounded claims.

An honest engineering note must state where the candidate architecture loses to the monolith rather than hiding trade-offs behind headline numbers. Five real boundaries surfaced during the blind evaluation. First, **pure advisory turns with no other routine tool calls incur `+1` extra tool round**: on operational turns (S1 through S4, plus S7) that already invoke `gate.py`, watermark checks, or task-item inspection, parallel `read_file` calls for rule cards add `0` extra round trips; on pure advisory questions (S5 and S6), however, the candidate must spend one extra `read_file` round before answering, adding noticeable end-to-end latency where a resident monolith could reply in zero tool rounds. Second, **on-demand recall depends on routing discipline**: a weaker model or extreme context pressure can skip reading a Layer-2 card, which is precisely why universal invariants stay pinned in Layer 1 while critical single-repo red lines stay enforced deterministically in Layer 3 via `dispatch_prompt.py`.

Three additional boundaries govern experimental fairness and operating cost. Third, **experimental fairness requires naming the baseline scope**: Base read only live `SOUL.md` plus `MEMORY.md` (`33,570 B`) and did not open the flat `lessons.md` or `commander_lexicon.md` logs sitting on disk, so the `+35.9` percentage point recall jump stems primarily from turning dormant flat logs into indexed on-demand cards rather than inventing missing institutional memory. Fourth, **Layer 2A ops cards and Layer 2B domain cards overlap by roughly `15%` to `20%` (`1.0` to `1.5 KB`)** whenever three cards fire together (S1, S2, S5, S7), a deliberate storage cost paid to keep Layer 1 and Layer 2A 100% free of private repository identifiers. Fifth, **aggregate payload size still matters**: during the first evaluation pass, `ab-eval-cand` hit `1` upstream streaming `unexpected EOF` while attempting a single oversized reply covering all eight scenarios at once, passing cleanly on a fresh zero-history rerun once per-scenario verbosity was bounded; in production, that same boundary dictates capping on-demand reads at the `1` to `3` matched cards instead of bulk-loading the whole catalog.

The `62`-line pure standard-library Python slice below captures the deterministic core of the three-layer card router. It validates malformed inputs and card budgets upfront, short-circuits pure status queries at Layer 1 to preserve the `-78%` savings, blocks path traversal or symlink escapes outside `rules_root`, deduplicates matched Layer-2 ops and domain cards, and attaches static Layer-3 repository guardrails alongside an explicit accounting flag for pure advisory extra tool rounds.

```python
from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path

MAX_ON_DEMAND_CARDS = 3


def route_microkernel_cards(
    intent_kind: str,
    domain_key: str | None,
    ops_triggers: Sequence[str],
    ops_index: Mapping[str, str],
    domain_index: Mapping[str, str],
    l3_guardrails: Mapping[str, Sequence[str]],
    rules_root: Path,
    max_cards: int = MAX_ON_DEMAND_CARDS,
) -> dict[str, object]:
    if not isinstance(intent_kind, str) or not intent_kind.strip():
        raise ValueError("intent_kind must be a non-empty string")
    if isinstance(max_cards, bool) or not isinstance(max_cards, int) or not (1 <= max_cards <= 6):
        raise ValueError("max_cards must be an int in [1, 6]")
    if isinstance(ops_triggers, (str, bytes, bytearray)):
        raise ValueError("ops_triggers must be a sequence of trigger keys")

    kind = intent_kind.strip().lower()
    if kind == "status_query":
        return {"layer": "L1_ONLY", "cards": [], "l3_rules": [], "extra_tool_round": 0}

    root = rules_root.resolve()
    selected: list[str] = []
    seen: set[str] = set()

    def _add_card(rel_path: str) -> None:
        p = Path(rel_path)
        if p.is_absolute() or ".." in p.parts:
            raise ValueError(f"Unsafe rule card path: {rel_path!r}")
        resolved = (root / p).resolve()
        if not resolved.is_relative_to(root):
            raise ValueError(f"Card path escapes rules_root: {rel_path!r}")
        norm = p.as_posix()
        if norm not in seen:
            seen.add(norm)
            selected.append(norm)

    for trig in ops_triggers:
        if isinstance(trig, str) and trig in ops_index:
            _add_card(ops_index[trig])
    dom = domain_key.strip() if isinstance(domain_key, str) and domain_key.strip() else None
    if dom and dom in domain_index:
        _add_card(domain_index[dom])
    if len(selected) > max_cards:
        raise ValueError(f"Card budget exceeded: {len(selected)} > {max_cards}")

    l3_rules = [str(r).strip() for r in l3_guardrails.get(dom or "", ()) if str(r).strip()]
    extra_round = 1 if (kind == "pure_advisory" and selected) else 0
    return {
        "layer": "L1_L2_L3" if l3_rules else ("L1_L2" if selected else "L1_ONLY"),
        "cards": selected,
        "l3_rules": l3_rules,
        "extra_tool_round": extra_round,
    }
```

---

## 3. Sulde `v0.13.7` (`B-18`): Seven-Round Interleaved Pareto A/B Gates, Four Red-Team P1 Catches, and Sealed Rollback

### 3.1 Four Noise-and-Speed Patches and Interleaved Drift Cancellation

Alongside control-plane slimming, I shipped Sulde `v0.13.7` (`B-18`) on the single-session sidecar plugin to remove four concrete runtime drag sources documented in production logs. Patch `B-18.1` strips novel host wrappers (`──── From: STRUCTWORKER_* ... ────`, `[Orca sent ...]`, and edge-anchored `> Replying to the earlier message from ...` quote blocks) and adds a short-approval zero-injection fastpath: pure short confirmations pass through `PreInvocation` and `UserPromptSubmit` with **`0`** injected characters and **`0`** recall while preserving underlying event observation and full recall on real technical prompts. Patch `B-18.2` routes local queries on the **`406`**-document SQLite `kb.db` straight to an in-process read-only FTS5 fastpath, bringing live read-only retrieval down to **`4.85 ms`** at `p50` (live end-to-end probe `7.18` to `7.69 ms`, compared against the `v0.13.6` external CLI subprocess baseline of **`1,426 ms` `p50` and `1,872 ms` `p95`**); it also filters mobile case-study directories (`Android`, `iOS`, `HarmonyOS`, and shared mobile guides) out of non-mobile workspaces (removing `4` cross-stack documents in live smoke checks) and garbage-collects expired same-session `kb_cooldowns` without clobbering `mem:*` keys.

The remaining two patches address memory staleness and log churn. Patch `B-18.3` targets the **`41,690`**-row local memory store by boosting current-project and working-directory matches (`1.35x`) while decaying resolved statements and historical user questions older than **`14`** days (exempting summaries and durable rules) without breaking `score >= 0.50` tier ordering. Patch `B-18.4` adds normalized SHA-256 `capability_fingerprint()` deduplication to `host-capabilities.jsonl`, suppressing repetitive **`1.46 KB`** per-turn writes inside unchanged refresh windows (**`1`** row persisted across `4` identical calls) while appending immediately upon fingerprint change, `Stop` boundary, hook-failure recovery, or an empty or corrupt tail.

Benchmarking a low-latency sidecar upgrade exposes a classic measurement trap: **running all baseline iterations sequentially before running all candidate iterations**. On a live workstation, OS page-cache warming, CPU turbo thermal drift, and background indexing create monotonic bias that favors whichever build runs second. I rejected sequential one-shot runs and had already rejected scalar weighted scores in [Part 3](/en/posts/sulde-evolution-v13-governance/). Instead, `v0.13.7` had to pass the **`sulde-upgrade-proof` 7-round interleaved 4D Pareto gate**: `1` unmeasured warmup pass followed by **`7`** alternating rounds (`A->B, B->A, ...`) across **`13`** battery prompts, preceded by a `6/6` canonical-LF SHA-256 integrity check on untouched `tests/golden_replay/*` fixtures (`judge_integrity.valid = true`).

The sealed receipt issued **`NET_POSITIVE`** (`rc = 0`, `subtraction_upgrade = true`). On quality, `fp_rate` held at **`0.0` to `0.0`**, `positive_recall` held at **`1.0` to `1.0`**, and both `perf_resilience_ok` and `anti_goodhart_ok` passed. On hot-path latency, `p50_ms` improved from **`4.318 ms`** to **`3.735 ms`** (`-0.583 ms`), while `p95_ms` shifted from **`6.832 ms`** to **`7.391 ms`** (`+0.559 ms`, reported openly inside the pre-declared `+1.5 ms` jitter envelope). On pre-invocation injection budget, `avg_pre_invocation_chars` fell from **`136.38`** to **`78.92`** (`-57.46` chars, **`-42.1%`**) with peak unchanged at `394` to `394`. On capability conservation, `verified_capabilities` stayed at **`4/4`** with subtraction explicitly credited as a strict gain.

### 3.2 Four Real P1 Bugs Caught by Gate 2 Blind Audit and Four-Target Sealed Hot-Upgrade

Even after the 7-round interleaved A/B gate returned `NET_POSITIVE`, running a zero-history independent Gate 2 red-team audit before hot-upgrade proved its worth immediately. Round 1 issued `REJECT` and uncovered **`4`** subtle P1 defects that ordinary unit tests had missed. First, in `hooks/lib/kb_recall.py`, cooldown garbage collection removed expired timers while leaving expired `doc_id` entries inside the `injected` set, causing permanent session suppression as soon as a later document triggered pruning. Second, in `hooks/lib/stack_affinity.py`, checking the substring `"-android-"` ahead of `"platform-kb/mobile-android-ios/"` made the dual-platform mobile branch unreachable, misclassifying shared mobile references as Android-only. Third, in `hooks/lib/mem_recall_ipc.py`, re-sorting `80` FTS candidates solely by unweighted `weight * rank_mult` prior to `limit` truncation allowed below-threshold `< 0.50` noise to crowd out `>= 0.80` high-confidence memories. Fourth, in `scripts/kb/host_capabilities.py`, `_last_observation_state()` skipped `_valid_observation()` JSON and HMAC verification on the trailing row (allowing a truncated or rotated-key tail to poison deduplication), and scanning an unsorted `hook-failures/*.json` `[:64]` slice lacked per-`call_id_sha256` recovery awareness.

After fixing all four P1 defects and locking every single one with revert-red regression tests in `tests/test_v0137_b18_noise_speed.py` (targeted verification suite: **`84` passed, `0` failed**), Round 2 Gate 2 cleared with `0` P0 and `0` P1 findings. Hot-upgrade then executed `--snapshot-prev` first, writing a verified SHA-256 atomic rollback manifest (`valid = true`, `failure_reasons = []`) covering all four targets plus the `483 B` `host-features.json` config before mutating any installed file. The upgrade refreshed the global Python313 CLI, Codex plugin, Antigravity plugin, and Claude Code plugin in one pass. Independent post-upgrade verification confirmed unified `runtime_tree_sha256` parity across the three shared runtime trees (CLI, Codex, and Antigravity), **`0`** byte mismatches and `0` CRLF or BOM anomalies across all **`14`** shared core `.py` files on all four targets, **`0` `.pyc`** files and **`0` `__pycache__`** directories across **`7`** checked deployment and cache paths even after invoking bare `sulde-status --json --read-only`, and full conservation of `kb.db` (`406` docs, `rev = 3`, `stale = false`), host switches (`AGY=off / Codex=on / Claude=on`), and all **`3`** scheduled tasks (`Disabled` with identical SDDL SHA-256 hashes).

![Sulde v0.13.7 four-dimensional Pareto interleaved A/B gate, red-team catch, and four-target sealed rollback loop](/images/posts/p06-fig2-pareto-interleaved-ab-rollback-styleC.png)

The `74`-line pure standard-library Python slice below combines normalized capability fingerprint deduplication with interleaved A/B median aggregation. It rejects `NaN`, `Inf`, and booleans masquerading as numbers, verifies balanced multi-round pairing against a bounded `p95` jitter tolerance, and enforces Fail-Closed appending whenever a trailing log line fails integrity validation or crosses a session or recovery boundary.

```python
from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Mapping, Sequence
from statistics import median


def _finite_nonneg(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a finite non-negative number")
    out = float(value)
    if not math.isfinite(out) or out < 0.0:
        raise ValueError(f"{label} must be a finite non-negative number")
    return out


def capability_fingerprint(payload: Mapping[str, object]) -> str:
    if not isinstance(payload, Mapping) or not payload:
        raise ValueError("payload must be a non-empty mapping")
    normalized = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def should_append_capability(
    current_payload: Mapping[str, object],
    last_fingerprint: str | None,
    last_tail_valid: bool,
    boundary_event: bool = False,
    failure_recovered: bool = False,
) -> tuple[bool, str]:
    fp = capability_fingerprint(current_payload)
    if not last_tail_valid or not last_fingerprint:
        return True, fp
    if boundary_event or failure_recovered or fp != last_fingerprint:
        return True, fp
    return False, fp


def evaluate_interleaved_ab(
    base_rounds: Sequence[Mapping[str, float]],
    cand_rounds: Sequence[Mapping[str, float]],
    p95_tolerance_ms: float = 1.5,
) -> tuple[bool, str]:
    tol = _finite_nonneg(p95_tolerance_ms, "p95_tolerance_ms")
    if len(base_rounds) < 3 or len(base_rounds) != len(cand_rounds):
        return False, "INSUFFICIENT_OR_UNBALANCED_ROUNDS"
    req = ("fp_rate", "recall", "p50_ms", "p95_ms", "avg_chars", "capabilities")
    b_vals: dict[str, list[float]] = {k: [] for k in req}
    c_vals: dict[str, list[float]] = {k: [] for k in req}
    for b_row, c_row in zip(base_rounds, cand_rounds):
        for k in req:
            bv = _finite_nonneg(b_row.get(k), f"base.{k}")
            cv = _finite_nonneg(c_row.get(k), f"cand.{k}")
            b_vals[k].append(bv)
            c_vals[k].append(cv)
    bm = {k: median(v) for k, v in b_vals.items()}
    cm = {k: median(v) for k, v in c_vals.items()}
    if cm["fp_rate"] > bm["fp_rate"] or cm["recall"] < bm["recall"] or cm["capabilities"] < bm["capabilities"]:
        return False, "QUALITY_OR_CAPABILITY_REGRESSION"
    if cm["p50_ms"] > bm["p50_ms"] or cm["p95_ms"] > bm["p95_ms"] + tol:
        return False, "LATENCY_REGRESSION"
    if cm["avg_chars"] > bm["avg_chars"]:
        return False, "INJECTION_BUDGET_REGRESSION"
    strict_gain = (
        cm["avg_chars"] < bm["avg_chars"]
        or cm["p50_ms"] < bm["p50_ms"]
        or cm["p95_ms"] < bm["p95_ms"]
        or cm["fp_rate"] < bm["fp_rate"]
        or cm["recall"] > bm["recall"]
        or cm["capabilities"] > bm["capabilities"]
    )
    return (True, "NET_POSITIVE") if strict_gain else (False, "NO_STRICT_LIFT")
```

Three operational boundaries remain explicit on this hot-upgrade pipeline. First, **long-lived MCP server processes do not hot-reload already imported bytecode in memory**: any Antigravity MCP process spawned prior to the upgrade continues serving pre-upgrade `server.py` bytes until natural session restart, whereas every new hook invocation executes `v0.13.7` immediately. Second, **tail-latency jitter tolerance must match measured host noise**: the observed `p95` move from `6.832 ms` to `7.391 ms` (`+0.559 ms`) illustrates why a rigid `0 ms` tolerance would falsely reject a `-42.1%` noise-reduction patch under normal OS disk-flush jitter, while an overly wide tolerance would hide genuine latency regressions. Third, **a `13`-prompt golden battery protects core invariants without anticipating unseen host wrapper formats**, which is why post-upgrade read-only live smoke checks and one-command sealed rollback remain mandatory safety nets.

---

## 4. Engineering Scope Boundary: When This Stack Pays Off and When to Skip It

Putting three-layer microkernel routing and 7-round interleaved Pareto A/B gates side by side highlights a practical operational principle: **maintaining a long-lived multi-agent stack requires engineering subtraction with the same rigor normally reserved for adding new rules**. Once a control-plane resident prompt grows past `15` to `20 KB`, active work spans half a dozen repositories with conflicting deployment contracts, or a sidecar plugin serves multiple hosts atop hundreds of indexed documents, flat prompts and anecdotal tuning degrade quickly. Splitting out a `7 KB` universal microkernel, indexing dormant flat logs into bounded on-demand cards, pinning zero-tolerance repository rules inside a deterministic dispatch compiler, and gating every plugin refinement behind interleaved A/B proofs plus zero-history blind audits delivers measurable gains: **`-78.15%`** live resident context, **`32/32`** red-line recall, **`-42.1%`** average hook injection, **`4.85 ms`** local KB retrieval, and one-command sealed rollback.

Conversely, if a workflow operates inside a single small repository with twenty or thirty stable lines of instructions, a single host, and infrequent hook changes, adopting three-layer card routing, 7-round interleaved Pareto gates, and four-target sealed rollback adds unnecessary engineering overhead. In that smaller regime, a concise resident rule file paired with straightforward unit tests stays faster and simpler; adding on-demand card lookups too early only introduces `+1` extra tool round on pure advisory questions without enough cross-repo savings to justify the index maintenance. Architecture guardrails earn their complexity only after real latency, token burn, and regression rates cross the threshold where flat prompts stop scaling.
