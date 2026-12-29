---
title: "Zero Domain Intuition Against Fluent AI: Five Hard Rulers, Zero-Anchored Dual Blind Audits, and Three-Repo Pareto Pruning"
subtitle: "How I used five domain-agnostic verification rulers and two isolated heterogeneous blind audits to uncover 4 true P0 defects and 15 deduplicated P1 defects across three production engineering bases, then shipped Wave 0 hemostasis and Pareto pruning with zero resident prompt bloat."
description: "How I used five domain-agnostic verification rulers and two isolated heterogeneous blind audits to uncover 4 true P0 defects and 15 deduplicated P1 defects across three..."
lang: "en"
slug: "five-rulers-and-dual-blind-audit"
translationKey: "sulde-series-09"
pubDate: 2026-12-29
series: "3-Plane Multi-Agent Control Plane & Sulde"
seriesOrder: 9
tags:
  - "verification-rulers"
  - "dual-blind-audit"
  - "pareto-pruning"
  - "cross-repo-ssot"
  - "control-plane"
author: "EthanReedLabs"
readingTimeMinutes: 20
draft: false
heroImage: "/images/posts/p09-fig1-five-rulers-and-dual-blind-triangulation-styleC.png"
---

> **Public Abstraction and Empirical Baseline**: Following the redaction contract across this series, I map my private local control-plane directory to `.harness/` and anonymize my three active engineering repositories as Base A (single-writer control-plane source repo), Base B (tri-host advisory sidecar plugin repo), and Base C (standalone Rust sandbox harness repo), while generalizing all external workload examples by engineering domain. Every metric, finding ID, and benchmark below comes directly from primary audited artifacts logged on `2026-12-27` (UTC+8): two mutually isolated zero-history architecture blind audits (`gemini-4-neon-xhigh` and `gemini-4-carbon-high`), `268-270` production delivery telemetry rows and `735` seven-day session transcripts (`333.75M` non-cache tokens, `1,881` structured streaming `EOF` failures), and three-repo Wave 0 plus four-host hot-upgrade verification logs. The preceding shift-left overfire post-mortem and six-boundary comment guard are covered in [Part 8 (When Shift-Left Guardrails Overfire: How Heterogeneous Blind Review Killed a Rewrite Lexer and Converged on Six Hard Boundaries)](/en/posts/when-shift-left-guardrails-overfire/).

---

## 1. Crossing Into Unfamiliar Domains Without Being Led by Fluent AI: Five Hard Rulers Before Writing Code

Inside a familiar software stack, years of production scars let me spot a missing composite SQL index, an unguarded concurrency lock, or a subtle retry storm on sight. The real hazard emerges when I cross into an unfamiliar engineering domain such as real-time transport control, C++ Release memory layout, or electromechanical board constraints, where I carry almost zero frontline domain intuition. When a frontier model presents an articulate design memo backed by clean diagrams, persuasive trade-off tables, and a wall of passing unit tests, relying on conversational interrogation or reading the model's own self-review summary almost guarantees being led by the nose into shipping a locally green toy that fails under physical reality. Fluency masks structural omission: a model that never checked compiler member initialization order or physical current saturation will still explain its own design in calm, authoritative prose until an orthogonal check forces reality onto the table.

To break that dependence on domain intuition, I distilled **five domain-agnostic hard verification rulers (`R1` through `R5`)** that ask exclusively for falsifiable physical and engineering receipts rather than verbal reassurance. **`R1` (Pre-Edit Counterfactual Ablation and Repro-First)** mandates capturing a real pre-fix failing reproduction command or an A/B toggle baseline before editing production code, then confirming green post-fix and red on revert so guess-fixes and theatrical unit stubs cannot close a ticket; without that pre-edit red baseline, an author can easily pass a synthetic post-hoc test that never touched the live failure payload. **`R2` (Physical Conservation and Counter-Metric Seesaw)** binds every optimization target to at least one opposing guardrail metric and conservation floor (throughput cannot climb by silently dropping frames or spiking false rejections; lowering plugin false positives cannot come from silencing recall; shrinking a power stage cannot violate peak saturation current), blocking single-metric reward hacking before it reaches mainline. **`R3` (Anti-Overfit Destruction, Magic-Number Interrogation, and Native Sanitizers)** splits into three distinct checks: multi-seed and out-of-distribution boundary stress (`R3a`) to catch brittle single-fixture tuning, scrutiny of unnamed physical or timing constants (`R3b`) whose bare magnitudes hide unverified assumptions, and compiler uninitialized-memory fills plus `ASan/UBSan` on native C/C++ and Rust targets (`R3c`) to expose undefined behavior at zero LLM token cost. **`R4` (Zero-History Heterogeneous Red-Team Audit)** strips away the author's rationale completely and hands the raw specification, git diff, and execution logs to a clean-context auditor, preferably from a separate model family so correlated attention priors cannot hide the same bug twice. **`R5` (Compute Resource Ledger, Eyeball Inspection, and Mandatory Failure-Boundary Disclosure)** surfaces hidden operational cost out of band, enforces interactive visual verification on user-facing craft, and requires an explicit statement of the exact regimes where a green test suite still fails in reality (`R5c`).

On paper, those five rulers form an airtight verification philosophy. Yet I refused to bolt all five globally onto my three production bases before checking live capacity ceilings and telemetry. Direct inspection prior to `2026-12-27` exposed razor-thin physical margins: Base A's resident `SOUL.md` had only **`178 B`** of headroom left (`3,713 B / 3,891 B`), `MEMORY.md` had only **`105 B`** left (`4,195 B / 4,300 B`), and Base A already carried **`4,920`** lines of dormant governance scripts with `0%` live adoption. In Base B, the `PreInvocation` advisory hook faced a hard **`900`**-character cap with zero tolerance for adding even `1` unjustified character. Worse still, across `268-270` historical closed tasks and `735` seven-day transcripts, fleet first-pass yield (FPY) sat at **`52.96%`** (`47.04%` rework rate), while streaming `EOF` failures climbed **`12.9x`** when active swarm fan-out grew from `1` (`1.1%`) to `2-3` (`14.2%`) and **`21.2x`** at `4+` (`23.3%`). On `2026-12-26` alone, high-anomaly `EOF` sessions burned **`30.2%`** (`24.38M / 80.83M`) of daily non-cache tokens. Bolting heavy universal `R1-R5` workflows onto routine tasks would shove coding workers straight over the context cliff and drive FPY below `50%`.

I therefore ate my own dogfood before editing a single line of production code. Instead of implementing the five rulers blindly, I launched **two completely isolated, zero-anchored heterogeneous read-only blind audits** across Base A, Base B, and Base C, asking two distinct model families both to hunt down every existing foundation defect hiding across my three bases and to issue an unfiltered cost-benefit Pareto verdict on every sub-component of `R1` through `R5`.

---

## 2. Zero-Anchored Dual Heterogeneous Triangulation: Why Single-Family Review Misses Common-Mode Blind Spots

Standard multi-agent red-teaming often relies on effort-tiering within one model family (for instance, `gemini-4-neon-high` authoring code and `gemini-4-neon-xhigh` auditing it). That setup intercepts substantial specification drift and schema mismatches, yet a real native C++ incident exposed its structural ceiling. A high-concurrency native rendering and control module cleared two rounds of clean-context `neon-xhigh` blind review with `PASS`, only to hit a deterministic Release `-O3` segmentation fault `SIGSEGV` (exit `139`) caused by C++ member initialization order undefined behavior compounded by `NaN` propagation. Models from the same family share correlated attention priors: both tend to follow visible control flow while overlooking compiler layout traps, inverted guard clauses, or cross-repo contract seams verified only against synthetic mocks.

To break correlated blind spots, I ran a strict **zero-anchored dual heterogeneous read-only audit** on `2026-12-27`. Track 1 dispatched a clean-context `gemini-4-neon-xhigh` auditor; Track 2 dispatched an independent `gemini-4-carbon-high` auditor from a different model family. Both received the exact same charter and read-only baselines across Base A, Base B, and Base C, while each trace directory was physically isolated so neither auditor could list, read, or anchor on the peer report. The triangulated yield across three repositories that had previously passed routine checks proved decisive: Track 1 (`neon-xhigh`) surfaced **`1` `P0`, `9` `P1`, and `8` `P2`** findings; Track 2 (`carbon-high`) surfaced **`4` `P0`, `10` `P1`, and `6` `P2`** findings. Deduplicating overlaps yielded **`4` verified `P0` defects and `15` verified `P1` defects** hiding in live production tooling.

| Defect ID and Base | Dual-Blind Hit Pattern | Verified Failure Mechanism and Cross-Repo Blast Radius |
| :--- | :---: | :--- |
| **`P0-1` (Base A Worktree GC)** | `carbon-high` exclusive | `gate.py gc-worktree --archive-patch` archived only `git diff HEAD`, omitting all untracked files (`??`), wrote a `0`-byte patch, and ran `git worktree remove --force` to destroy newly authored assets while printing `[PASS]` |
| **`P0-2` (Base C Egress Proxy)** | `carbon-high` exclusive | `egress_proxy.rs` wrote `!allowed_hosts.is_empty() && ...`; whenever the allowlist was empty (zero external approvals granted), the guard evaluated false and opened outbound egress to the entire public internet |
| **`P0-3` (Base A and Base C Seam)** | **Both families converged** | Base A `platform_profiles.json` claimed single-source-of-truth sharing with Rust, yet `8/8` checks used Python-only atomic groups `(?>...)` and lookarounds that crash Rust `regex 1.11`, while Rust `evaluate_command()` ran `2` hardcoded stubs and ignored JSON rules |
| **`P0-4` (Base A Redaction Gates)** | **Complementary union** | `gate.py` and `quality_ledger.py` silently skipped trace files larger than `2 MB`, omitted multiple text extensions, and missed local drive paths and OS usernames while still returning `redaction_clean: true` |

Mapping the overlap versus exclusive hits illustrates why cross-family triangulation outperforms repeating the same model twice. On the convergence axis, both families independently exposed the broken `platform_profiles.json` single-source-of-truth seam (a textbook bilateral fake-mock blind spot because Base C's Rust tests validated synthetic `builtin_default()` instead of parsing Base A's live JSON file), the fail-open defect in Base C's `evaluate_probe_dual_gate` (which returned `fp_rate = 0.0` when clean normal windows were empty), Base B's `advisory_runner.py` silently omitting `--anti-slop` on every git pre-commit invocation, and a **`60.7x`** observability distortion where manual `telemetry.tsv` logged only `31` `EOF`s over seven days while structured session transcripts recorded **`1,881`** real `EOF`s (including `0` logged versus `534-536` actual `EOF`s on `2026-12-26`).

On the complementary axis, each family caught critical failures the peer missed, demonstrating how distinct model priors trace orthogonal code paths through the exact same repositories. Tracing defensive data boundaries and security invariants, `carbon-high` caught untracked data destruction in `gc-worktree` (`P0-1`), empty-allowlist public internet egress (`P0-2`), unredacted secret persistence inside Base C `SqliteLedger::record` and `FTS5` plus unsynchronized `facts_fts` updates during `cascade_invalidate` (`P1-2`), and invisible Unicode tag smuggling (`U+E0000` through `U+E007F`) alongside whitespace-padded closing delimiters and compound role-breakout tags in Rust `Spotlighter` (`P1-3`). It also caught `quality_ledger.py` misclassifying every dispatched worker session into the interactive home bucket (`P1-8` in the `carbon-high` report) and `verification_taxonomy.py` omitting `review_audit` so protocol boilerplate injected mutating verification layers into read-only audits (`P1-5`). Tracing control-plane execution order, exit-code walkers, and host-OS line endings, `neon-xhigh` independently caught the post-commit bypass in `quality_ledger.py pre-audit --repo` (which ran `git diff HEAD` and inspected `0` committed files after `git commit`, `P1-1` in the `neon-xhigh` report), `_walk_exit_codes` recursively rejecting any nested non-zero exit code and thereby punishing honest `R1` pre-fix failing reproduction receipts inside `verification.json` (`P1-8`), `gate.py post --base auto` falling back silently to `HEAD` when a pre-lock manifest was absent (`P1-9`), and all `5` Base B pre-commit shell scripts checking out with `CRLF` on Windows (`P1-6`) so strict bash failed silently behind advisory wrappers. Neither family saw the whole board alone; intersecting and unioning both independent traces closed every critical blind spot in one read-only cycle.

![Five domain-agnostic rulers and zero-anchored dual heterogeneous blind audits triangulating 4 true P0 and 15 P1 defects across three bases](/images/posts/p09-fig1-five-rulers-and-dual-blind-triangulation-styleC.png)

---

## 3. Pareto Pruning Verdicts: Why I Rejected Automated Magic-Number Linting and Kept Only High-Leverage Locks

Beyond excavating foundation bugs, both blind audits converged on a sobering warning against universal `R1-R5` adoption. Forcing all five rulers onto every task would trigger four measurable backfires immediately. First is **layer-one byte collision and context-cliff amplification**: Base A has under `283 B` of combined headroom across `SOUL.md` and `MEMORY.md`, Base B enforces a `900`-char hook cap with zero bloat tolerance, and forcing `8-15` pre-edit ablation and multi-seed rounds inside routine coding sessions pushes workers past `100K-180K` context where streaming `EOF` failures climb along the `1.1% -> 14.2% -> 23.3%` curve.

Second is a **hard virtual-memory collision between native sanitizers and tight containers**: AddressSanitizer reserves **`16-20 TiB`** of virtual shadow address space on x86_64 Linux while multiplying resident RAM by `2x-4x`, colliding head-on with Base A's `128 MiB` tight-memcg profile and Base C's `512 MiB` default sandbox `RLIMIT_AS` ceiling (causing immediate startup crashes before `main()` if enabled unconditionally), while running native builds across Windows host mounts inside WSL2 triggers severe `9P` filesystem stalls and antivirus file locks. Third is **performative compliance theater**: Base A's `155` historical trace summaries already provide a natural controlled experiment. The script-checked `Performance:` field appeared in **`100%` (`155/155`)** of summaries, yet **`80.0%` (`124/155`)** contained `Performance: None`; meanwhile, prose-only residual risk disclosures were omitted completely in **`50.3%` (`78/155`)** of summaries. Adding mandatory checklists without semantic scrutiny merely converts silent omission into hollow boilerplate while eating scarce lines inside the `15`-line summary budget. Fourth is **constitutional conflict and shelfware entropy**: Base B's `advisory-v1` constitution explicitly forbids turning sidecar hooks into workflow-micromanaging execution vetoes or coupling plugin logic to specific model names, and Base A already carries `4,920` lines of unwired governance scripts alongside `319` accumulated uncollected lock files that add maintenance drag without real adoption. Writing brand-new standalone engines for every ruler before repairing existing seams would simply replicate that exact deadweight pattern.

Guided by those constraints, I locked a surgical Pareto verdict table that keeps resident layer-one growth at **`0 B`** and fixes Wave 0 foundation seams before landing minimal, domain-triggered upgrades:

| Ruler Dimension | Pareto Verdict | Exact Owner Layer and Hard Enforcement Contract | Explicit Non-Goals (Anti-Bloat Redline) |
| :--- | :---: | :--- | :--- |
| **`R1` Pre-Edit Ablation / Repro** | **`SCOPE-DOWN`** | Bugfix and performance tuning only: fix `_walk_exit_codes` and log `pre_fix_repro` / `ablation_receipt` (red before fix, green after) in `verification.json` | Zero mandate on docs, config, UI styling, or greenfield scaffolds; zero Base B blocking hooks |
| **`R2` Conservation / Seesaw** | **`SCOPE-DOWN`** | Numeric optimization, real-time control, hardware, and scoring tasks only: reuse `tournament_eval.py` and fixed `eval_probes.rs` with jitter tolerance | Zero invented numeric counter-metrics on CRUD or writing; zero `0.0%` wall-clock noise tolerance |
| **`R3a` Multi-Seed Perturbation** | **`SCOPE-DOWN`** | Stochastic, geometry, transport, and AI-eval domains only: require `3-5` fixed seeds plus `NaN`, empty-payload, and timeout edge inputs in repo guardrails | Zero multi-seed loops on deterministic unit suites or UI layout tasks that risk worker timeouts |
| **`R3b` Magic-Number Static Lint** | **`REJECT`** | Zero automated AST magic-number gate; route solely as a Gate 2 semantic question on physical, timing, or tuned algorithm constants lacking unit suffixes | Zero static magic-number linter across repos (blocks `40%-80%` FP fatigue and `const TWO = 2` churn) |
| **`R3c` Native Sanitizers Profile** | **`ADOPT`** | Add RE2-clean `native:cpp-rust-sanitizers` profile in shared `platform_profiles.json`, triggering strictly on C/C++ or unsafe Rust for uninit-fill and `ASan/UBSan` | Zero execution on Python/TS/docs; never run `ASan` across `/mnt/` mounts or under tight `RLIMIT_AS` caps |
| **`R4` Heterogeneous Blind Audit** | **`ADOPT`** | Zero prompt bloat; enforce `auditor_session_id != author_session_id` provenance in Base A `gate.py verify-evidence` and Base C `EvidenceGate` | Strictly excluded from Base B (`model_coupling: none_external_only`); skip dual-model tax on trivial docs |
| **`R5` Ledger / Eyeball / Boundaries** | **`ADOPT` (`R5c`) + `SCOPE-DOWN`** | Require one quantified `Failure Boundaries:` line inside `<= 15`-line `summary.md` rejecting placeholders; auto-harvest transcript `EOF`s and tokens; keep `@2x` visual checks | Never ask LLMs to hand-estimate token burn; never break the `15`-line summary cap; reject generic CYA filler |

The single decision worth examining closely is why I issued an explicit **`REJECT`** on **`R3b` automated magic-number static linting**. In abstract theory, flagging bare literals sounds disciplined because an unchecked bare resistor value once violated an electromechanical rise-time budget and a bare scoring threshold once caused severe false rejections. In real multi-language diffs spanning Python, TypeScript, Rust, HTML, and configuration scripts, however, AST magic-number rules fire relentlessly on array indices (`0/1/2`), HTTP status codes (`403/404/429`), Win32 bitmasks, regex quantifiers, `4/8px` UI grid tokens, and hardcoded test expectations mandated by anti-slop discipline, generating **`40%-80%`** false positives. Worse, automated linting pushes agents directly into Goodhart rename churn (`const TWO = 2` or `TIMEOUT_5000 = 5000`) that adds zero semantic clarity while inflating diff volume. Keeping magic-number interrogation exclusively inside Gate 2 semantic review for physical, timing, and algorithm constants preserves the signal while eliminating alert fatigue completely.

---

## 4. Wave 0 Three-Repo Hemostasis, Cross-Language Single Source of Truth, and Two Hardened Slices

### 4.1 Fixing the Foundation First: Wave 0 Rollout and Four-Host Verification Ledger

Following the Pareto sequence, I executed **Wave 0 hemostasis** alongside zero-bloat **`R1/R2/R3c/R4/R5c`** integration across all three tracks on `2026-12-27`, enforcing two strict invariants: **`0 B`** delta on Base A's `SOUL.md` and `MEMORY.md`, and **`0.0`** character delta on Base B's `PreInvocation` hook. Inside **Base A (control-plane source repo)**, `gate.py gc-worktree` now archives both `--binary` tracked diffs and an untracked file bundle, aborting force-removal immediately whenever dirty state yields a `0`-byte archive. All rules inside `platform_profiles.json` plus the new `native:cpp-rust-sanitizers` (`R3c`) profile were rewritten into `100%` linear RE2 and Rust `regex 1.11` syntax. A unified `redaction_core.py` paired with shared `redaction_test_vectors.json` replaced divergent scanners across all `5` Base A entry points, scanning files over `2 MB` in overlapped `1 MiB` streaming chunks. Base A also closed the `pre-audit --base auto` post-commit bypass, updated `_walk_exit_codes` to permit honest `pre_fix_repro` failures, restored `orca_worker` FinOps bucketing, and wired out-of-band transcript `EOF` harvesting. The hardened control plane cleared **`241/241`** unit tests, **`13/13`** domain checks, and **`17,000`** differential fuzz cases with **`0`** mismatches.

Inside **Base C (standalone Rust sandbox harness repo)**, I flipped `egress_proxy.rs` to fail closed on empty allowlists (`OOB_DENY_EGRESS_HOST_DENIED`) and removed the `2` hardcoded stubs in `platform_profile.rs` so Rust compiles and executes real JSON `anti_pattern_checks` behind a bounded `RwLock<HashMap>` cache capped at `1,024` entries. That single upgrade verified all **`7` profiles and `56` RE2 regexes** directly against Base A's live JSON contract while accelerating the `security_adversarial.rs` suite from **`101.36 s`** uncached down to **`3.93 s`** (**`25.8x`** faster). Rust `Redactor` achieved **`26/26`** byte-aligned idempotent parity against Base A's shared redaction vectors, `EvidenceGate` enforced non-placeholder `failure_boundaries` alongside distinct `author_session_id` and `auditor_session_id`, and Linux native `/tmp` execution passed **`27/27`** workspace tests plus `32/32` adversarial corpus checks cleanly.

Inside **Base B (tri-host advisory sidecar plugin repo)**, I fixed `review_audit` false `V4-V7` injection using a single-pass fence-safe protocol envelope stripper, wired `--anti-slop` and `--layers` back into `advisory_runner.py` with proper Windows POSIX path normalization, pinned all `5` pre-commit shell scripts to pure `LF` in `.gitattributes`, eliminated process-wide `os.chdir` mutation and library `sys.exit(0)` aborts inside `user_prompt_submit.py`, and connected real bounded eviction counts into `upgrade_proof.py` so subtraction upgrades can be proved honestly. The release passed **`29/29`** targeted tests, zero hygiene errors, golden replay (`fp = 0.0`, `recall = 1.0`), and `5` rounds of interleaved A/B evaluation across **`9/9`** dimensions with **`0`** regressions (`p50` latency `-0.039 ms`, `p95` within the `1.5 ms` tolerance, `avg_pre_invocation_chars = 78.92`, delta `0.0`). Before touching any live host, I archived all `66/66` portable Base A files into a SHA-256 verified backup tarball and sealed a pre-upgrade rollback snapshot with a verified dry-run rollback check, then completed an atomic hot-upgrade across the global Python CLI, Codex, Claude Code, and Antigravity hosts. Live smoke runs on all active hosts confirmed strict `V1+V3` output for read-only audit prompts, zero working-directory drift, `69/69` zero-drift control-plane sync after a sixty-second soak, intact SQLite quick checks, and zero `.pyc` bytecode across all eight active roots.

![Wave 0 hemostasis, R1-R5 Pareto pruning verdicts, cross-language Python and Rust single-source-of-truth contract, and three-repo benchmarks](/images/posts/p09-fig2-pareto-wave0-and-cross-repo-ssot-styleC.png)

### 4.2 Hardened Slice 1: Cross-Language RE2 Compatibility Gate and Fail-Closed Egress Allowlist Validator

Cross-repo `P0-3` and `P0-2` stem from the same failure archetype: testing synthetic fixtures instead of real cross-boundary contracts, or inverting the empty-state boolean on a security guard. Python's `re` engine silently accepts backreferences and octal escapes (`\0` through `\9`, `(?P=...)`), Python-only anchors and inline flags (`\Z`, `(?a)`, `(?L)`), atomic groups (`(?>...)`), lookarounds (`(?=...)`, `(?<=...)`), comment groups (`(?#...)`), and possessive quantifiers (`*+`, `++`, `?+`, `}+`), whereas Rust's linear-time `regex 1.11` engine forbids them intentionally to guarantee zero catastrophic backtracking and predictable ASCII/Unicode semantics. Without a static RE2 compatibility gate at authoring time, any incompatible construct committed in Python breaks downstream Rust validation immediately. Simply running naive substring checks for `(?=` fails too, because bracketed character classes and escaped tokens can legitimately hold those bytes; the static scanner must track backslash escapes and bracketed character classes (including leading `]` and `^]` literals) while checking quantifier boundaries on `}+` so only live Rust-incompatible operators trigger rejection. Likewise, guarding host allowlists with `if !allowed_hosts.is_empty()` turns the zero-approval default into open public internet access, and naive string normalization misses wildcard entries, double trailing dots, label-edge hyphens, boolean-as-integer ports, and case mismatches. The `81`-line pure standard-library Python slice below combines an escape-aware and character-class-aware RE2 static gate with a strict fail-closed egress host validator:

```python
from __future__ import annotations

import re

_ALLOWED_HOST_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)*$")
_PY_ONLY_FLAG_RE = re.compile(r"^[aiLmsux-]*[aL][aiLmsux-]*[:)]")
_QUANT_CLOSE_RE = re.compile(r"(?:^|[^\\])(?:\\\\)*\{\d+(?:,\d*)?\}$")


def check_re2_regex_compatibility(patterns: dict[str, str]) -> dict[str, object]:
    if not isinstance(patterns, dict) or not patterns:
        raise TypeError("patterns must be a non-empty dict[str, str]")
    violations: list[dict[str, str]] = []
    for name, pat in patterns.items():
        if not isinstance(name, str) or not isinstance(pat, str):
            raise TypeError("pattern keys and values must be str")
        try:
            re.compile(pat)
        except re.error as exc:
            violations.append({"name": name, "code": "invalid_regex_syntax", "detail": str(exc)})
            continue
        in_class, idx, length = False, 0, len(pat)
        while idx < length:
            ch = pat[idx]
            if ch == "\\":
                nxt = pat[idx + 1] if idx + 1 < length else ""
                if nxt.isdigit():
                    violations.append({"name": name, "code": "unsupported_re2_backref_or_octal", "detail": f"\\{nxt}"})
                    break
                if not in_class and nxt == "Z":
                    violations.append({"name": name, "code": "unsupported_re2_anchor", "detail": "\\Z"})
                    break
                idx += 2
                continue
            if not in_class and ch == "[":
                in_class = True
                idx += 2 if idx + 1 < length and pat[idx + 1] == "^" else 1
                idx += 1 if idx < length and pat[idx] == "]" else 0
                continue
            if in_class:
                in_class = ch != "]"
                idx += 1
                continue
            if ch == "(" and pat[idx + 1 : idx + 2] == "?":
                tail = pat[idx + 2 :]
                if tail.startswith(("=", "!", "<=", "<!", ">", "(", "#")):
                    violations.append({"name": name, "code": "unsupported_re2_group", "detail": f"(?{tail[:2]}"})
                    break
                if tail.startswith("P="):
                    violations.append({"name": name, "code": "unsupported_re2_backref_or_octal", "detail": "(?P="})
                    break
                if _PY_ONLY_FLAG_RE.match(tail):
                    violations.append({"name": name, "code": "unsupported_re2_flag", "detail": f"(?{tail[:4]}"})
                    break
            if pat[idx + 1 : idx + 2] == "+" and (ch in "*+?" or (ch == "}" and _QUANT_CLOSE_RE.search(pat[: idx + 1]))):
                violations.append({"name": name, "code": "unsupported_re2_possessive", "detail": f"{ch}+"})
                break
            idx += 1
    return {"ok": len(violations) == 0, "checked": len(patterns), "violations": violations}


def _normalize_host(raw: str) -> str:
    host = raw.strip().lower().removesuffix(".")
    return host if host and len(host) <= 253 and _ALLOWED_HOST_RE.match(host) else ""


def validate_egress_allowlist(host: str, port: int, allowed_hosts: list[str] | tuple[str, ...]) -> dict[str, object]:
    if not isinstance(host, str) or isinstance(port, bool) or not isinstance(port, int) or not (1 <= port <= 65535):
        raise ValueError("invalid host or port")
    if not isinstance(allowed_hosts, (list, tuple)) or any(not isinstance(item, str) for item in allowed_hosts):
        raise TypeError("allowed_hosts must be a sequence of str")
    norm_host = _normalize_host(host)
    if not norm_host:
        return {"allowed": False, "code": "OOB_DENY_EGRESS_INVALID_HOST", "host": host.strip().lower(), "port": port}
    non_empty = [item for item in allowed_hosts if item.strip()]
    clean_allow = {_normalize_host(item) for item in non_empty}
    if not non_empty or "" in clean_allow:
        return {"allowed": False, "code": "OOB_DENY_EGRESS_EMPTY_OR_UNSAFE_ALLOWLIST", "host": norm_host, "port": port}
    if norm_host not in clean_allow:
        return {"allowed": False, "code": "OOB_DENY_EGRESS_HOST_DENIED", "host": norm_host, "port": port}
    return {"allowed": True, "code": "EGRESS_ALLOWLIST_MATCH", "host": norm_host, "port": port}
```

### 4.3 Hardened Slice 2: Dual-Source Audit Provenance Validator and Untracked-File Worktree GC Guard

Whereas Slice 1 locks cross-language regex compatibility and network egress, Slice 2 closes self-certification loopholes inside the governance loop itself and prevents destructive worktree cleanup. Before `R4` and `R5c` hardening, evidence verification matched `FINAL_AUDIT_VERDICT: PASS` without checking whether the auditor session differed from the authoring session, and over half of historical summaries omitted failure boundaries altogether. Enforcing provenance requires rejecting empty or case-insensitively identical session IDs, confirming an explicit `PASS` verdict, and stripping markdown emphasis or backticks before rejecting placeholder strings (both English and CJK equivalents) or short non-quantified boilerplate on executable changes. Meanwhile, `P0-1` showed how `git diff HEAD` stays blind to `??` untracked assets reported by `git status --porcelain`, allowing `git worktree remove --force` to erase newly authored files irreversibly behind a `0`-byte patch. Separating porcelain output into tracked modifications and untracked additions lets the cleaner verify that each non-empty category has a corresponding non-empty archive payload before force-removing a single byte. The `82`-line pure standard-library Python slice below enforces distinct session provenance, rejects placeholder or generic `Failure Boundaries:` lines on executable work, and blocks destructive worktree removal unless both tracked diffs and untracked bundles are non-empty:

```python
from __future__ import annotations

import re

_BOUNDARY_LINE_RE = re.compile(r"^\s*(?:[-*]\s+)?(?:\*\*|__)?Failure Boundaries(?:\*\*|__)?\s*:\s*(?:\*\*|__)?\s*(.*?)\s*$")
_PLACEHOLDER_VALUES = {"none", "n/a", "na", "nil", "null", "tbd", "todo", "unknown", "\u65e0", "\u6682\u65e0", "\u65e0\u5df2\u77e5\u8fb9\u754c"}
_GENERIC_CYA_RE = re.compile(
    r"^(?:may|might|could)\s+fail\s+(?:on|under|during)\s+(?:network|os|hardware|upstream|disk|api)[\w\s/,.-]{0,40}$",
    re.IGNORECASE,
)


def verify_audit_provenance(
    verification: dict[str, object],
    summary_text: str,
    is_executable: bool = True,
) -> dict[str, object]:
    if not isinstance(verification, dict) or not isinstance(summary_text, str):
        raise TypeError("verification must be dict and summary_text must be str")
    errors: list[str] = []
    raw_author = verification.get("author_session_id")
    raw_auditor = verification.get("auditor_session_id")
    author = raw_author.strip() if isinstance(raw_author, str) else ""
    auditor = raw_auditor.strip() if isinstance(raw_auditor, str) else ""
    if not author or not auditor:
        errors.append("missing_session_provenance")
    elif author.lower() == auditor.lower():
        errors.append("self_audit_forbidden")
    raw_verdict = verification.get("gate2_verdict")
    if not isinstance(raw_verdict, str) or raw_verdict.strip().upper() != "PASS":
        errors.append("gate2_verdict_not_pass")
    boundary_val = ""
    for line in summary_text.splitlines():
        match = _BOUNDARY_LINE_RE.match(line)
        if match:
            boundary_val = match.group(1).strip().strip("`*_ \t")
            break
    if not boundary_val:
        errors.append("missing_failure_boundaries")
    elif is_executable:
        compact = re.sub(r"[\s.;,\u3002\uff1b\uff0c]+", "", boundary_val).lower()
        if boundary_val.lower().rstrip(".") in _PLACEHOLDER_VALUES or compact in _PLACEHOLDER_VALUES:
            errors.append("placeholder_failure_boundaries")
        elif len(compact) < 16 or _GENERIC_CYA_RE.match(boundary_val):
            errors.append("non_quantified_failure_boundaries")
    return {
        "ok": len(errors) == 0,
        "errors": errors,
        "author_session_id": author,
        "auditor_session_id": auditor,
        "failure_boundaries": boundary_val,
    }


def plan_worktree_gc(
    porcelain_lines: list[str],
    diff_patch_bytes: bytes,
    untracked_archive_bytes: bytes,
) -> dict[str, object]:
    if not isinstance(porcelain_lines, list) or any(not isinstance(ln, str) for ln in porcelain_lines):
        raise TypeError("porcelain_lines must be list[str]")
    if not isinstance(diff_patch_bytes, bytes) or not isinstance(untracked_archive_bytes, bytes):
        raise TypeError("archive payloads must be bytes")
    tracked: list[str] = []
    untracked: list[str] = []
    for ln in porcelain_lines:
        if not ln.strip():
            continue
        if ln.startswith("?? "):
            path = ln[3:].strip()
            if not path:
                raise ValueError("malformed porcelain untracked entry")
            untracked.append(path)
        else:
            tracked.append(ln)
    if not tracked and not untracked:
        return {"allow_force_remove": True, "reason": "clean_worktree", "tracked_count": 0, "untracked_count": 0}
    if untracked and len(untracked_archive_bytes) == 0:
        return {"allow_force_remove": False, "reason": "untracked_archive_missing_abort", "tracked_count": len(tracked), "untracked_count": len(untracked)}
    if tracked and len(diff_patch_bytes) == 0:
        return {"allow_force_remove": False, "reason": "tracked_diff_patch_empty_abort", "tracked_count": len(tracked), "untracked_count": len(untracked)}
    return {"allow_force_remove": True, "reason": "reversible_archive_verified", "tracked_count": len(tracked), "untracked_count": len(untracked)}
```

---

## 5. Honest Failure Boundaries: Eating My Own `R5c` Dogfood

Because `R5c` compels every executable change to name the exact regimes where green tests stop protecting production, this five-ruler and dual-blind-audit architecture must publish its own honest failure boundaries without dressing them up as a universal fix. Even after Wave 0 hemostasis and minimal Pareto rollout, five concrete boundaries remain open across the three bases. First, inside **Base C's Windows sandbox layer**, native Windows AppContainer execution and Win32 NTFS DACL revocation (`SetNamedSecurityInfoW`) remain unimplemented and fail closed as `SandboxUnavailable`, while live Linux user-namespace and cgroup escape proofs still require a host with delegated cgroup permissions. Second, across **cross-language username redaction**, Rust `Redactor` aligns with all `26/26` shared vectors, yet dynamic OS username scrubbing still requires callers to pass `extra_usernames` explicitly rather than guessing ambient host usernames automatically.

Third, **`R5c` itself remains exposed to clever Goodhart phrasing**: deterministic validators block empty fields, `None`, `N/A`, and obvious boilerplate patterns at `100%` recall, yet distinguishing a genuinely quantified engineering boundary from a carefully padded non-answer still depends on `R4` independent red-team scrutiny against the real diff. Fourth, inside **Base B's release verifier and multi-host rollout**, `sulde-upgrade-proof` is intentionally calibrated to reject zero-lift prompt bloat, meaning pure defect-fix patches with `0/9` regressions still exit non-zero as `NEUTRAL_NO_LIFT` and require explicit operator confirmation backed by defect tests; on Windows hosts, Codex cache immutability also requires staging a distinct SemVer build-metadata cachebuster outside the development branch, while Antigravity hot-sync requires atomic file-level differential replacement whenever active host file handles block directory removal and pre-existing MCP server processes retain prior code until natural session restart. Fifth, **cross-family dual-blind auditing carries a real compute multiplier**: dispatching two independent model families roughly doubles audit-side non-cache token spend, so it must stay gated to Stage-0 architecture freezes, security and sandbox boundaries, native or hardware releases, and `Fail-2` escalations, leaving routine docs and low-blast-radius config syncs on lightweight single-track checks to stay inside the `1.1%` low-`EOF` sweet spot.

Stepping back across all three repositories, the real leverage of operating in an unfamiliar domain without getting led by the nose comes from shifting governance away from **listening to fluent model explanations** and toward **forcing falsifiable physical and contractual receipts**. I do not need to memorize C++ compiler internals to catch an `-O3` uninitialized-member crash in five seconds with `R3c` sanitizers; I do not need to memorize every dialect difference between Python `re` and Rust `regex 1.11` when a live cross-repo contract test breaks bilateral mocks immediately; and I never need to gamble on a single model's green verdict when zero-anchored heterogeneous blind audits, strict `author != auditor` provenance, and disciplined Pareto rejection of noisy gates like `R3b` keep the entire stack lean enough to run every day.
