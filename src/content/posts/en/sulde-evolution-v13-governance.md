---
title: "Zero Model Coupling, Sub-2 ms Shadow Telemetry, and 4D Pareto Gates: Steady-State Governance in Sulde v0.13"
subtitle: "Statically sealing off model coupling across 400 specifications, 29 skills, and 379 test modules, while holding the steady-state boundary of a single-session plugin through an 8-stack iterative Tarjan SCC ratchet, single-pass envelope stripping, 128-bit random-salt shadow telemetry, and a four-dimensional Pareto gate."
description: "Statically sealing off model coupling across 400 specifications, 29 skills, and 379 test modules, while holding the steady-state boundary of a single-session plugin through an..."
lang: "en"
slug: "sulde-evolution-v13-governance"
translationKey: "sulde-series-03"
pubDate: 2026-12-22
series: "3-Plane Multi-Agent Control Plane & Sulde"
seriesOrder: 3
tags:
  - "sulde"
  - "governance"
  - "shadow-telemetry"
  - "pareto-gate"
  - "security"
author: "EthanReedLabs"
readingTimeMinutes: 20
draft: false
heroImage: "/images/posts/en/p03-fig1-v13-governance-layers-styleC.png"
---

> **Continuing from Part 2**: [From 98.21% Hook Timeouts to 1 ms Read-Only FTS5: Hot-Path Storage and Dual-Kernel Contracts (Sulde v0.1 to v0.12)](/en/posts/sulde-evolution-v01-to-v12/) covered the cross-kernel foundation of the single-session sidecar plugin, in-process `1` ms read-only FTS5 retrieval, and the `advisory-v1` zero-veto protocol. This installment covers the sealing phase of Mainline A (`v0.13.0` to `v0.13.6`), examining how the plugin defends against configuration decay, structural bloat, hot-path envelope noise, indirect prompt injection, and negative rule upgrades. Release-by-release empirical metrics live in the [Series Overview (Part 1)](/en/posts/overview-plugin-plus-bot/).

By the time Sulde reached its `v0.13.6` steady-state seal after seven months of dual-machine, tri-host development, the repository had accumulated **`1,866`** commits and **`26`** Git tags. Controlled assets stood at **`400`** specification documents locked under a SHA-256 manifest (out of `409` Markdown files in the knowledge-base directory, including `9` navigation guides, broken down into `260` anti-patterns, `79` technical references, `47` working models, and `14` platform quick sheets), **`29`** skill specifications (`8` parkable dispatch skills alongside `21` resident cognitive skills), **`21`** living engineering contracts, and **`379`** `test_*.py` regression modules (`410` files total inside the test directory). At that scale, acute crashes cease to be the dominant failure mode; silent evolutionary decay takes over. Cross-host configuration drift, creeping import cycles, always-green test padding, host envelope pollution, external injection payloads, and opportunistic rule bloat erode system guarantees quietly across routine commits. The `v0.13` cycle welded four deterministic governance loops onto the codebase to hold that boundary.

## 1. Defending Against Configuration Decay and Structural Bloat: 100% Zero Model Coupling, an Iterative Tarjan SCC Ratchet, and Anti-Test-Padding

Moving continuously across Claude Code, Codex, and Antigravity exposes a predictable configuration failure: skill templates and helper scripts accumulate hardcoded model identifiers and reasoning-effort keys. The moment any host ships a new model generation or alters its reasoning tiers, hardcoded plugin parameters collide with native host routing and trigger mid-session model switches that wipe out prefix caches (the block-chain hash invalidation mechanics are analyzed in [137 Multi-Agent Production Runs: Replacing Monolithic Prompts with a 3-Plane Write-Isolated Control Plane](/en/posts/overview-plugin-plus-bot/)). I initially evaluated maintaining a cross-host model alias table inside the plugin so templates could reference abstract capability tiers. That design failed under real release velocity: because the three hosts ship on independent cadences, any internal alias map decays into a stale shadow registry that forces plugin hotfixes whenever a single host renames a model. Starting in `v0.13.0`, I abolished internal model routing outright, pinning `model_coupling = "none_external_only"` alongside `execution_authority = "none_advisory_v1"` (zero-veto boundaries detailed in [From 98.21% Hook Timeouts to 1 ms Read-Only FTS5: Hot-Path Storage and Dual-Kernel Contracts (Sulde v0.1 to v0.12)](/en/posts/sulde-evolution-v01-to-v12/)). A static scanner freezes **`10` forbidden model keys (`FORBIDDEN_MODEL_KEYS`)**: `model`, `models`, `model_name`, `auditor_model`, `reviewer_model`, `default_model`, `allowed_models`, `model_allowlist`, `preferred_model`, and `reasoning_effort`. Whenever any controlled configuration dictionary, nested list, or tuple contains one of those keys, recursive validation rejects the change immediately, enforcing **`100%` zero model coupling** across the repository.

Multi-file coordinated edits introduce a subtler class of interface drift: isolated pure-function unit tests remain green while cross-module serialization contracts and host hook schemas silently diverge. Renaming a single field in a hook payload leaves local unit suites passing, yet cross-process integration quietly drops the field to `None` at runtime. To close that visibility gap, I stratified verification into **`V1` through `V7` seven verification layers**, progressing sequentially across pure-function boundary checks (`V1`), module-level invariants (`V2`), on-disk state consistency (`V3`), cross-process UTF-8 serialization fidelity (`V4`), offline golden replay metrics (`V5`), sealed manifest digest validation (`V6`), and live-host end-to-end closed loops (`V7`). Rather than treating those seven layers as a retrospective release checklist, I bound an **`S1/S2/S3` three-stage seam planner** directly into the living engineering contracts. Stage `S1` freezes cross-module payload schemas before code is written, stage `S2` inspects cross-module state transitions and error propagation immediately after implementation, and stage `S3` executes the complete regression chain prior to release tagging, preventing post-hoc checkbox theater.

As production modules and `379` regression test modules expanded, latent cross-module circular imports began surfacing as opaque failures during lazy initialization. Detecting every strongly connected component (SCC) in a directed module dependency graph takes $O(V + E)$ linear time with Tarjan's algorithm, yet the textbook recursive implementation breaks down in production Python tooling. CPython caps recursion depth at `1,000` stack frames by default, and raising `sys.setrecursionlimit` on Windows thread stacks risks corrupting or overflowing the native C call stack before Python can raise `RecursionError`. I replaced implicit call frames with an **8-stack explicit state-frame iterative Tarjan SCC algorithm** backed by eight heap-allocated containers: a node frame stack, an adjacency cursor stack, an SCC candidate stack, an on-stack membership set, a discovery sequence map `index`, a low-link map `lowlink`, a static adjacency table, and a completed component list. On each iteration, the main loop advances the current node's adjacency cursor to push unvisited successors; when simulating a child-frame return, it propagates `min(lowlink[v], lowlink[w])` back to the parent frame. Once every outgoing edge from `v` is exhausted and `lowlink[v] == index[v]`, the algorithm pops the SCC candidate stack down to `v` to close the component, scanning the entire repository's import topology in linear time within bounded heap memory.

Once the strongly connected components are computed, legacy cycle debt forces a governance decision. I rejected both extremes: blocking every release until every historical cycle is refactored to zero stalls urgent fixes, while printing non-blocking warnings guarantees the debt keeps growing. Instead, I implemented a **monotonic ratchet backed by `hygiene-baseline.json`**. An AST walker extracts every static `import` and `from ... import` edge across the codebase, feeds the graph into the 8-stack iterative Tarjan pass to isolate every component containing more than one node, and freezes the existing cycle edges in sorted lexicographical order inside the baseline manifest. On every subsequent commit, a set difference enforces strict one-way convergence: refactoring away an existing cycle automatically lowers the baseline waterline and locks the cleaner state, while introducing even a single new strongly connected edge fails the gate immediately. Cycles may only shrink; they can never expand. This static gate carries one explicit blind spot: because the AST scanner sees only syntactic import statements, it cannot detect runtime import loops assembled via dynamic string concatenation passed to `importlib.import_module`. Those dynamic cycles remain covered by clean-entrypoint end-to-end execution rather than static analysis.

Structural bloat also enters from the test directory when coding agents inflate test volume. A common failure pattern appears during routine edits: changing `20` lines of production logic triggers `300` lines of repetitive, heavily mocked unit tests that replace real dependencies with always-true fakes, masking signature drift and boundary bugs behind a wall of green assertions. To stop test padding without discouraging real coverage, I deployed a unified anti-padding and anti-test-bloat guard across **`Python`, `TS-JS`, and `Go`**. The check measures net production lines added versus net test lines added per commit, enforcing **`test_net_loc <= prod_net_loc * 1.2`** alongside a hard floor ceiling of `max(120, 2x)` so small ten-line bugfixes are never falsely penalized. Ratio bounds alone cannot catch hollow assertions, so the guard pairs line ratios with the empirical **Revert-Must-Fail** invariant: temporarily reverting the production diff and re-running the newly introduced tests must force those tests red. Any newly added test that still passes after the production fix is reverted proves itself to be a tautological mock and gets rejected. When a dedicated task explicitly targets legacy test-debt backfill with zero production changes, the author records an explicit exemption in the change contract to bypass the line-ratio cap cleanly.

## 2. Sub-2 ms Runtime Sanitization and Shadow Security Telemetry: Single-Pass Envelope Stripping and 128-Bit Random-Salt Spotlighting

### 2.1 In-Process Knowledge-Base Fast Path, Diagnostic Slimming, and Zero-Backtracking `O(N)` Host Envelope Stripping

With static coupling sealed off, runtime latency tail spikes became the next bottleneck. Memory retrieval had already migrated to in-process read-only SQLite FTS5 (the read-only VFS mechanism that skips write locks is detailed in [From 98.21% Hook Timeouts to 1 ms Read-Only FTS5: Hot-Path Storage and Dual-Kernel Contracts (Sulde v0.1 to v0.12)](/en/posts/sulde-evolution-v01-to-v12/)), yet lookup against the `400`-document specification knowledge base still routed through a legacy subprocess CLI path that accumulated `13` production timeouts. In `v0.13.2`, migrating knowledge-base search onto the same in-process FTS5 fast path delivered **`1,616`** consecutive invocations with **`0` timeouts** and **`p50 = 1 ms`**. During the same release, I stripped down the status self-check command from dumping the full diagnostic object tree to emitting a compact read-only summary, cutting runtime and wire payload from **`4.758 s / 488 KB`** down to **`~1.44 s / ~28.6 KB`** (a **`94.1%`** payload drop). To protect sealed manifest digests even when an external caller forgets the `-B` flag, I dropped **`sulde_no_bytecode.pth`** into the virtual environment's `site-packages` so bytecode generation turns off at interpreter startup. Background offline embedding threads also received a hard default ceiling of **`SULDE_EMBED_THREADS = 2`** to keep background indexing from saturating CPU cores and starving interactive host sessions.

Once subprocess stalls vanished, wrapper envelopes injected by the three hosts took over as the leading source of triage false positives. Claude Code, Codex, and Antigravity prepend scheduling metadata, system notices, and runtime headers (such as `<system-reminder>`, `<task-notification>`, and `<host-envelope>`) ahead of the user's actual prompt. Feeding raw hook text straight into triage classifiers and FTS5 tokenizers leaks envelope vocabulary into retrieval queries and inflates false positives across all seven triage categories. My first attempt tried stripping those envelopes with nested regular expressions using overlapping quantifiers. On thousand-line compiler logs and stack traces, CPython's backtracking NFA regex engine hit unclosed angle tags and deeply nested output, exploring an exponential number of quantifier partition combinations before declaring a mismatch. That catastrophic backtracking (ReDoS) immediately shattered the millisecond hot-path latency envelope.

To eliminate backtracking permanently while preserving user prompt fidelity, I replaced the regex matcher with a **zero-backtracking `O(N)` boundary-anchored single-pass envelope stripper**. The scanner tracks one forward integer cursor starting strictly at offset `0`. On each pass it advances past leading whitespace, checks whether the cursor sits on a whitelisted opening tag, locates the matching closing tag via linear `str.find`, and jumps the cursor past the closing delimiter. The instant it hits an unclosed tag or any non-envelope body text, scanning stops and returns the remaining slice. Because the cursor moves monotonically forward without ever stepping back, even a 100,000-character malformed payload finishes in strict linear time. Anchoring strictly to the leading boundary preserves `100%` of user body text whenever a developer intentionally pastes identical tag strings mid-prompt to reproduce a bug. Deploying the single-pass stripper reduced 7-class triage false positives by **`58.97%` (`23 / 39`)** and cut status-notification recall noise by **`20.18%` (`22 / 109`)**.

![Sulde v0.13 four-layer steady-state engineering governance architecture](/images/posts/en/p03-fig1-v13-governance-layers-styleC.png)

### 2.2 `< 2.0 ms` Bounded Shadow Injection Telemetry, 128-Bit Random-Salt Spotlighting, and Four-Layer Shell Unwrapping

External code comments, retrieved knowledge-base excerpts, and shell tool outputs are untrusted data streams that carry indirect prompt-injection risk. Under the `advisory-v1` protocol, the plugin is forbidden from blocking host execution, and synchronous hook budgets leave zero room for running an auxiliary classifier model inline. In `v0.13.2`, I deployed **observe-only bounded shadow injection telemetry**. Before scanning, the entrypoint hard-truncates command strings at **`MAX_COMMAND_SCAN_CHARS = 16384`** and generic payloads at **`MAX_PAYLOAD_SCAN_CHARS = 32768`** characters. Whenever a suspicious pattern triggers, the scanner appends a structured event to an independent audit log while leaving the hook return payload completely untouched. Regardless of how large a build trace or stack dump grows, hot-path inspection remains strictly **`< 2.0 ms`**, building an empirical attack-surface baseline without violating latency ceilings or zero-veto contracts.

Injecting retrieved external snippets back into model context exposed a second vulnerability during adversarial testing. Early builds wrapped external text in static delimiter tags such as `<context>...</context>`, which broke down immediately under a forged-closing-tag escape chain: an adversary plants a literal `</context>` sequence inside a third-party dependency comment followed by fabricated system instructions. When the model reads that static closing tag, it treats the untrusted data frame as closed and executes the trailing payload with elevated instruction authority. Sulde replaced static tags with **128-bit CSPRNG random-salt isolation (Spotlighting)**. Every invocation requests `128` cryptographic random bits from the operating system (`secrets.token_hex(16)`) to synthesize a single-use boundary tag **`<untrusted_data_<nonce>>`** around untrusted excerpts. Because salts are never reused and guessing across a $2^{128}$ space is infeasible, pre-planted fake closing delimiters buried in third-party comments or cached documents can never align with the active frame.

Command-side shadow telemetry must also defeat multi-layer POSIX shell wrapper evasion, where an invocation chains wrappers such as `FOO=1 env -u BAR nice -n 5 timeout -s KILL 10 time ...` ahead of the real binary. Checking only `argv[0]` misses the actual command hidden underneath, whereas an unbounded stripping loop invites latency abuse or audit bypass through deeply nested wrapper chains. The unwrapper enforces a **`MAX_WRAPPER_DEPTH = 4` Fail-Closed boundary**: it normalizes dual-platform absolute paths to extract the base command name, drops leading `KEY=VAL` environment assignments, skips each wrapper's value-taking flags (such as `env -u BAR` and `timeout -s KILL`) along with the standard double-hyphen end-of-options terminator, and advances past `timeout`'s dedicated duration positional argument so the underlying target binary surfaces cleanly. Any invocation exceeding `4` wrapper layers immediately raises `ValueError("wrapper_depth_exceeded_fail_closed")` and emits a high-severity telemetry record. The `79`-line pure standard-library slice below brings together the 10-key zero-model-coupling guard, the zero-backtracking `O(N)` single-pass envelope stripper, and the four-layer Fail-Closed shell unwrapper:

```python
from collections.abc import Sequence
import re
from typing import Any

FORBIDDEN_MODEL_KEYS = frozenset({
    "model", "models", "model_name", "auditor_model", "reviewer_model",
    "default_model", "allowed_models", "model_allowlist", "preferred_model",
    "reasoning_effort",
})
_ENVELOPE_TAGS = (
    ("<system-reminder>", "</system-reminder>"),
    ("<task-notification>", "</task-notification>"),
    ("<host-envelope>", "</host-envelope>"),
)
_ENV_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
_WRAP_OPTS = {
    "env": {"-u", "--unset", "-C", "--chdir", "-S"}, "nice": {"-n", "--adjustment"},
    "timeout": {"-k", "--kill-after", "-s", "--signal"}, "time": {"-f", "-o"}, "command": set(),
}

def check_zero_model_coupling(obj: Any, path: str = "$") -> list[str]:
    hits: list[str] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(k, str) and k.strip().lower() in FORBIDDEN_MODEL_KEYS:
                hits.append(f"{path}.{k}")
            hits.extend(check_zero_model_coupling(v, f"{path}.{k}"))
    elif isinstance(obj, (list, tuple)):
        for i, item in enumerate(obj):
            hits.extend(check_zero_model_coupling(item, f"{path}[{i}]"))
    return hits

def strip_host_envelope(text: str) -> str:
    if not isinstance(text, str):
        return ""
    pos, n, stripped = 0, len(text), False
    while pos < n:
        ws = pos
        while ws < n and text[ws].isspace():
            ws += 1
        matched = False
        for open_tag, close_tag in _ENVELOPE_TAGS:
            if text.startswith(open_tag, ws):
                end = text.find(close_tag, ws + len(open_tag))
                if end == -1:
                    return text[pos:].lstrip() if stripped else text
                pos = end + len(close_tag)
                stripped, matched = True, True
                break
        if not matched:
            break
    return text[pos:].lstrip() if stripped else text

def unwrap_shell_wrappers(argv: Sequence[str], max_depth: int = 4) -> list[str]:
    if isinstance(max_depth, bool) or not isinstance(max_depth, int) or max_depth < 0:
        raise ValueError("max_depth must be a non-negative int")
    if not isinstance(argv, (list, tuple)) or any(not isinstance(t, str) for t in argv):
        return []
    cur, depth = [t for t in argv if t], 0
    while cur:
        if _ENV_RE.match(cur[0]):
            cur = cur[1:]
            continue
        head = cur[0].replace("\\", "/").rsplit("/", 1)[-1].lower()
        if head not in _WRAP_OPTS:
            break
        depth += 1
        if depth > max_depth:
            raise ValueError("wrapper_depth_exceeded_fail_closed")
        i, val_opts = 1, _WRAP_OPTS[head]
        while i < len(cur) and cur[i].startswith("-"):
            if cur[i] == "--":
                i += 1
                break
            i += 2 if cur[i] in val_opts else 1
        if head == "timeout" and i < len(cur):
            i += 1
        cur = cur[i:]
    return cur
```

In live operation, this sub-2 ms telemetry layer accepts two explicit boundaries. Hard truncation caps deliberately trade tail visibility for a deterministic worst-case latency envelope: an injection payload padded past `32 KB` will not emit a shadow alert entry in the audit log, even though any retrieved excerpt passed back into the model remains wrapped inside random-salt delimiters. Furthermore, 128-bit Spotlighting defeats syntactic delimiter breakout, yet it cannot immunize the underlying model against pure semantic persuasion embedded inside untrusted prose. Shadow telemetry and random-salt framing strengthen observability and data isolation; they never substitute for native host sandboxes or explicit human approval ahead of high-risk operations.

## 3. Resisting Goodhart Gaming and Monotonic Rule Bloat: Anti-Cheat Blind Probes and the Subtraction-Rewarding 4D Pareto Gate

Once the specification corpus reached `400` documents, Goodhart gaming and monotonic rule expansion replaced latency as the main evolutionary threat. Every production incident tempts an author to append another heuristic, inflating recall payloads and dragging up hook latency, while model-assisted evaluation exhibits severe cue-induced sycophancy bias: hinting at a concurrency defect induces fabricated false positives, whereas hinting at a minor style tweak causes reviewers to miss genuine faults. In `v0.13.5`, I hardcoded three anti-cheat guardrails ahead of offline evaluation. First, the harness injects **mutated post-hoc blind probes** into both clean code windows and known-defect samples, enforcing **`probe_recall >= 0.90`** and **`clean_window_fp_rate <= 0.05`** to shut down report-everything or pass-everything gaming. Second, every reported finding must bind to **`0-based` source-range anchors**; unanchored assertions are discarded automatically. Third, the evaluator runs a **blind-first, cue-second** pass to measure bias inflation `cue_inflation`, tripping a hard circuit breaker with **`CUE_CONTAMINATED`** and rejecting the entire batch whenever **`cue_inflation > 0.10`**.

After clearing those front-end integrity checks, any modification touching retrieval scoring, triage classification, or prompt packing must pass the **`34`-case canonical-LF SHA-256 locked** golden replay suite. Enforcing canonical LF line endings under a cryptographic manifest serves two distinct purposes. It prevents an engineer tuning a ranking formula from quietly softening a failing test fixture to force green numbers, and it eliminates newline divergence between macOS and Windows checkouts that would otherwise produce different SHA-256 digests for identical text. The corpus partitions production risk into four defensive groups, turning noise rejection, high-value recall, latency resilience, and anti-gaming integrity into deterministic acceptance floors:

| Replay Group | Samples | Production Invariant Protected | Hard Admission Floor |
| :--- | :---: | :--- | :--- |
| **Noise Negatives** | `12` | Unrelated questions, host status envelopes, and read-only chitchat must be cleanly rejected | `fp_rate <= 0.05` |
| **High-Value Positives** | `15` | Historical root causes, cross-platform kernel differences, and core contracts must match reliably | `positive_recall >= 0.90` |
| **Performance and Resilience** | `4` | Lock-contention degradation, oversized log truncation, and millisecond latency envelopes | `0` timeouts, `0` crashes |
| **Anti-Goodhart Probes** | `3` | Catching opportunistic patches that clear surface metrics while eroding generalization | **`anti_goodhart = 3 / 3`** |

When combining multi-dimensional replay outputs into a merge decision, I first trialed and then discarded a standard **weighted scalar composite score gate** (of the form `Score = w1 * recall - w2 * latency - w3 * chars`). Algebraically, any linear weighting invites local gaming and monotonic rule growth. Whenever linear compensation exists between orthogonal metrics, a bloated patch that packs the pre-invocation prompt right up to the `900`-character ceiling and adds `40 ms` to `p95` latency can still pass the gate on the back of a `0.02` recall bump across a couple of fixtures, steadily burning through hot-path headroom. Worse still, conventional regression gates score deleting a redundant rule while holding all other metrics constant as zero net gain, removing every incentive to prune legacy clauses and locking the rule base into one-way expansion.

To break both failure modes, I rebuilt release admission around a **four-dimensional Pareto non-dominated partial-order gate** where independent dimensions never compensate for one another. Dimension one, `quality_and_anti_goodhart`, locks recall non-decreasing, false positives non-increasing, and all `3` anti-Goodhart probes passing. Dimension two, `latency_p50_p95`, requires neither `p50` nor `p95` latency to regress. Dimension three, `pre_invocation_budget`, caps prompt injection strictly at **`<= 900` characters** and forbids payload expansion. Dimension four, `capability_and_subtraction_lift`, prevents capability regression while **explicitly counting redundant rule deletion (`rules_count` strictly decreasing) as a strict positive gain**: pruning stale clauses without degrading any metric passes as a strict improvement, putting rule subtraction on equal footing with capability additions. Two operational mechanisms reinforce the gate: a **`14`-day low-adoption retirement ratchet** flags any rule injected **`>= 15`** times across a rolling `14`-day window with measured adoption **`< 15%`** for retirement review, and **four-target sealed atomic rollback** binds all three host plugin directories and the local runtime to a shared sealed generation chain so live anomalies roll all four targets back in lockstep.

![Anti-cheat evaluation, 34-case golden replay, and 4D Pareto anti-regression closed loop](/images/posts/en/p03-fig2-pareto-antiregression-loop-styleC.png)

Translating the 4D Pareto gate into Python exposes a subtle numerical trap in the language specification. Under IEEE 754 floating-point rules and Python's comparison semantics, both `float("nan") > 0.05` and `float("nan") < 0.90` evaluate to `False`. Simultaneously, Python's `bool` subclasses `int`, meaning `isinstance(True, int)` returns `True` and coerces `True` silently into `1.0`. A naive implementation written as `if fp_rate > 0.05: reject` allows an upstream division-by-zero `NaN` or a misparsed JSON boolean to glide straight past every rejection branch and register as a clean pass. The `59`-line standard-library gate below closes that hole upfront by running every value through `_finite()` to block `NaN`, `Inf`, and `bool` inputs, rejecting negative metrics and inverted `p50_ms > p95_ms` latency pairs prior to admission, and only then running cue-inflation tripping, hard floor checks, and the subtraction-rewarding 4D Pareto check:

```python
import math
from typing import Mapping

_REQ_KEYS = (
    "recall", "fp_rate", "anti_goodhart", "p50_ms",
    "p95_ms", "pre_inv_chars", "capability", "rules_count",
)
_NON_NEG_KEYS = ("p50_ms", "p95_ms", "capability", "rules_count")

def _finite(v: object) -> float | None:
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    f = float(v)
    return f if math.isfinite(f) else None

def evaluate_pareto_upgrade(
    base: Mapping[str, float],
    cand: Mapping[str, float],
    cue_inflation: float = 0.0,
) -> tuple[bool, str]:
    ci = _finite(cue_inflation)
    if ci is None or ci < 0.0:
        return False, "INVALID_CUE_INFLATION"
    if ci > 0.10:
        return False, "CUE_CONTAMINATED"
    b: dict[str, float] = {}
    c: dict[str, float] = {}
    for k in _REQ_KEYS:
        bv, cv = _finite(base.get(k)), _finite(cand.get(k))
        if bv is None or cv is None:
            return False, f"NON_FINITE_OR_MISSING:{k}"
        if k in _NON_NEG_KEYS and (bv < 0.0 or cv < 0.0):
            return False, f"NEGATIVE_METRIC:{k}"
        b[k], c[k] = bv, cv
    if c["p50_ms"] > c["p95_ms"] or b["p50_ms"] > b["p95_ms"]:
        return False, "INVALID_LATENCY_ORDER"
    if not (0.0 <= c["pre_inv_chars"] <= 900.0):
        return False, "PRE_INVOCATION_BUDGET_EXCEEDED"
    if not (0.0 <= c["fp_rate"] <= 0.05):
        return False, "FP_RATE_ABOVE_CAP"
    if not (0.90 <= c["recall"] <= 1.0):
        return False, "RECALL_BELOW_FLOOR"
    if c["anti_goodhart"] != 3.0:
        return False, "ANTI_GOODHART_FAILED"
    non_regress = (
        c["recall"] >= b["recall"] and c["fp_rate"] <= b["fp_rate"] and c["anti_goodhart"] >= b["anti_goodhart"],
        c["p50_ms"] <= b["p50_ms"] and c["p95_ms"] <= b["p95_ms"],
        c["pre_inv_chars"] <= b["pre_inv_chars"],
        c["capability"] >= b["capability"],
    )
    if not all(non_regress):
        return False, "PARETO_REGRESSION"
    strict_gain = (
        c["recall"] > b["recall"] or c["fp_rate"] < b["fp_rate"] or c["anti_goodhart"] > b["anti_goodhart"],
        c["p50_ms"] < b["p50_ms"] or c["p95_ms"] < b["p95_ms"],
        c["pre_inv_chars"] < b["pre_inv_chars"],
        c["capability"] > b["capability"] or c["rules_count"] < b["rules_count"],
    )
    return (True, "PARETO_ACCEPT") if any(strict_gain) else (False, "NO_STRICT_PARETO_GAIN")
```

This offline anti-regression loop also operates inside clear engineering limits. A `34`-case golden replay suite reliably catches known regressions and metric gaming along core retrieval and triage paths, yet it cannot discover novel production failure modes that have never been captured in the corpus. Keeping the gate relevant requires continuously feeding production counterexamples from the `14`-day adoption tracker and live anomaly logs back into the fixture set. Scope matters equally: for a single small repository governed by a dozen stable guidelines, replicating a canonical-LF SHA-256 golden corpus, four-target sealed rollback, and a 4D Pareto evaluator imposes excessive governance tax where standard unit regression tests already cover the risk surface.

## 4. Sub-Millisecond Tri-Host Dispatch Toggles, the `v0.13.6` Seal Fixes, and Three Structural Ceilings of a Single-Session Plugin

Mounting one shared plugin across three hosts surfaced an immediate dual-track dispatch conflict. Inside Antigravity, the outer `.harness/` control plane already coordinates multi-repo work dispatch; exposing the plugin's `8` dispatch skills simultaneously caused models to oscillate between two competing dispatch protocols. Meanwhile, single-session workflows running inside Codex CLI (aligned to `0.177.4` during the `v0.13.4` cycle) and Claude Code still depended on those dispatch skills. To avoid maintaining three forked source trees and to sidestep third-party `PyYAML` cold-start import latency and cross-environment dependency drift, `v0.13.3` to `v0.13.4` introduced a pure standard-library **`<= 1.0 ms`** three-tier override resolver. Highest precedence belongs to the per-invocation `SULDE_TASK_DISPATCH` environment variable, followed by `features.task_dispatch` inside the project-directory YAML file, falling back to persistent host state in `<SULDE_HOME>/host-features.json`. The project YAML parser enforces a **Fail-Closed minimal subset grammar**: it accepts only deterministic indented key-value pairs and strict boolean literals (`true` and `false`), rejecting YAML anchors (`&` and `*`), multiline folded scalars (`|` and `>`), flow collections, or ambiguous strings instead of guessing, falling straight back to the safe default state.

Reading repository-local configuration files introduces a cross-repo privilege-escalation surface. An untrusted external repository can plant a POSIX symlink or a Windows NTFS directory junction (`FILE_ATTRIBUTE_REPARSE_POINT = 0x400`, with cross-kernel reparse-point blocking detailed in [From 98.21% Hook Timeouts to 1 ms Read-Only FTS5: Hot-Path Storage and Dual-Kernel Contracts (Sulde v0.1 to v0.12)](/en/posts/sulde-evolution-v01-to-v12/)) masquerading as the project config file or its parent directory to redirect resolution toward sensitive host-level configuration paths, hijacking host switches or coercing the plugin into reading outside controlled directories. Before opening any local file, the resolver validates every path component sequentially via `os.lstat`, rejecting symlinks and checking Windows file attributes to block `0x400` junctions, failing closed on any hit. When dispatch is switched off, the **`8`** dispatch skills park non-destructively without deleting source files or invalidating sealed manifest hashes, while the remaining **`21`** resident cognitive skills stay active. Production settled on **`AGY=off / Codex=on / Claude=on`**, rolled out atomically across the four-target zero-downtime release channel.

Ahead of the `2026-12-21` release, the outer control plane's **`#76` blind audit** (blind-audit firewall architecture covered in [A 74-Line Microkernel, Cross-Kernel Dual Locks, and Blind Red-Team Audits: Single-Writer Control Plane Across 23 Repos](/en/posts/bot-soul-microkernel-architecture/)) intercepted a P1 distribution defect that had slipped past local unit tests, driving the two sealing fixes in **`v0.13.6`**. First, I retired in-process `load_module()` loading in the legacy release entrypoint. That wrapper stripped `scripts/kb` from the module search path; local unit tests hid the bug because earlier test cases had already loaded shared modules into `sys.modules` and `sys.path`. Under a clean standalone invocation, lazy-importing `sulde_paths` immediately threw **`ModuleNotFoundError`**, and the old entrypoint also skipped reading **`deployment-generation.json`** to resolve the sealed `runtime_root`. The replacement entrypoint switches to **`python -B` subprocess forwarding**, isolating interpreter startup and automatically resolving `runtime_root` from `deployment-generation.json` to eliminate both import-path drift and stray bytecode files. Second, on Windows checkouts, Git's default `core.autocrlf` setting rewrote `\n` bytes into `\r\n` inside the `34` golden replay fixtures, breaking LF SHA-256 verification; `v0.13.6` locked `text eol=lf` in **`.gitattributes`** so both operating systems verify identical digests.

![Tri-host differential dispatch toggles and the v0.13.6 steady-state handoff boundary](/images/posts/en/p03-fig3-trihost-dispatch-and-v0136-seal-styleC.png)

Reaching `v0.13.6` marked the deliberate seal of Mainline A because a single-session sidecar plugin runs into three physical ceilings that local patches cannot cross. First is **cross-repo concurrent coordination**: the plugin's lifecycle stays confined inside individual hook calls of one host session, leaving it blind to in-flight work across the remaining `22` repositories and incapable of arbitrating multi-worker concurrency limits, exclusive workspace locks, or cross-repo contract dependencies. Second is **a cross-window context state ledger**: when a long session approaches its context ceiling and must rotate into a fresh window, or transition into unattended scheduled sweeps, a plugin embedded inside the expiring window terminates as soon as that window goes idle and cannot maintain a cross-window single-writer ledger or quota circuit breaker. Third is **an independent blind-audit firewall**: to avoid dual deadlocks with native host sandboxes and preserve prefix caches, `advisory-v1` binds the plugin strictly to non-blocking guidance, meaning hard-blocking contract gates and zero-history adversarial audits stripped of author rationalizations must live outside the plugin.

In terms of engineering trade-offs, a team operating inside one small repository on a single host gains plenty from keeping Sulde's `1 ms` in-process read-only knowledge-base lookup, 10-key zero-model-coupling static check, and baseline regression suite, with zero reason to maintain multi-repo locking machinery or an outer orchestration plane. Once delivery scales to `23` repositories collaborating concurrently, requiring strict execution context isolation and hard merge-time quality barriers, the single-session plugin hands off cleanly to the outer single-writer control plane. The next installment, **[A 74-Line Microkernel, Cross-Kernel Dual Locks, and Blind Red-Team Audits: Single-Writer Control Plane Across 23 Repos](/en/posts/bot-soul-microkernel-architecture/)**, walks through compressing the dispatch protocol by `63.46%` into a `74`-line resident microkernel `SOUL.md`, building `.harness/` cross-kernel dual-lock scripts, and deploying a zero-history `Gate 2` blind-audit firewall.
