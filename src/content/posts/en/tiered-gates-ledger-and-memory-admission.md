---
title: "Tiered Gates, Honest NO-GO Verdicts, and Tri-State Memory Admission: Control-Plane Slimming and Anti-Drift Evidence Across 369 Tasks"
subtitle: "After my multi-agent control plane crossed into L4 self-compilation, how I cut per-task non-cache token burn another 22.3% with T0-T3 tiered gates and a versioned quality ledger, enforced two honest NO-GO stops across 229 historical replays and a Route B cascade audit ceiling, split external open-source patterns cleanly across three systems, and cut pending vector memory backlogs by -97.3% (3,708 -> 100) with a 4/4 zero-kill Windows hot upgrade."
description: "After my multi-agent control plane crossed into L4 self-compilation, how I cut per-task non-cache token burn another 22.3% with T0-T3 tiered gates and a versioned quality..."
lang: "en"
slug: "tiered-gates-ledger-and-memory-admission"
translationKey: "sulde-series-11"
pubDate: 2027-01-02
series: "3-Plane Multi-Agent Control Plane & Sulde"
seriesOrder: 11
tags:
  - "tiered-gates"
  - "quality-ledger"
  - "no-go-discipline"
  - "memory-admission"
  - "windows-ops"
author: "EthanReedLabs"
readingTimeMinutes: 18
draft: false
heroImage: "/images/posts/p11-fig1-tiered-gates-and-route-b-ceiling-styleC.png"
---

> **Public Abstraction and Empirical Baseline**: Following the redaction contract across this series, I map my private local control-plane directory to `.harness/`. Every figure below is computed offline with zero mental math from primary archived sources: the versioned control-plane release ledger (`cp-v0.0.0` through `cp-v0.6.0`, `7` versions, `353` sealed tasks plus the first `26`-hour `16`-task live window of `cp-v0.6.0`, reaching telemetry row `#369`), the Stage 3 `229`-trace adversarial replay and `14`-to-`17` decoy corpus, `44` clean-context blind model runs for the Route B two-stage cascade audit, the `58`-anchor three-system architecture plan, and read-only SQLite snapshots of `memory.db` (the sealed `2027-01-01 22:01` pre-apply backup of `45,084` rows alongside the live store). The earlier L3-to-L4 self-compiling loop and `5.5`-day empirical study are documented in [Part 10 (From L3 Engineering Control System to L4 Self-Compiling Engineering OS)](/en/posts/l3-to-l4-empirical-before-after/) and are intentionally kept out of scope here.

---

## 1. Why Sending Every Task Through Full Blind Audit Eventually Hurts the Quality Ledger

Once my L4 self-compiling loop stabilized streaming disconnects, laying the `353`-task sealed history (`cp-v0.0.0` through `cp-v0.5.0`) beside the `2026-12-30` `cp-v0.5.0` release window exposed two fresh structural bottlenecks. First, routing every task unconditionally through the heaviest `T3` blind audit imposed a steep fixed tax. Across the `19` closed tasks in the sealed `cp-v0.5.0` window, first-pass yield (`FPY`) stood at **`47.4%`** (`9/19`) while average non-cache burn remained **`1.58M`** tokens per closed task (`1,583,870.9`, KV cache hit `93.28%`, `9` structured `EOF`s). Even a pure read-only directory inventory or a tiny local documentation edit had to carry a `10,615 B` static protocol header through hundreds of seconds of full review, with median pre-dispatch coordinator preparation taking `127.11 s`. Second, inside the sidecar plugin's local `memory.db`, indiscriminate embedding of every raw conversation turn pushed pending vector work past its `2,500`-row alert line on `2026-12-29 12:01` (`2,537` rows), firing `21` consecutive `4`-hour monitor alerts until backlog climbed to `3,675` on `2027-01-01 20:01` and **`3,708`** in the sealed pre-apply snapshot.

The tempting shortcut was obvious: relax audit gates broadly, push lower-risk tasks onto a faster model tier, and drop an open-source background scheduling daemon on top of existing worktrees and memory stores. Across `72` hours of isolated sandbox testing, three attractive shortcuts failed under adversarial verification. The first tiered-gate implementation let a real `P0` defect slip past `T1` in historical replay; the two-stage cascade audit hit an immovable mathematical Pareto bound even with `100.0%` sentinel accuracy; and an aggressive distillation regex misclassified ordinary prose as static hygiene rules to inflate its reduction ratio nearly twofold. This post documents how frozen release thresholds, two honest `NO-GO` stops, strict three-system ownership boundaries, and tri-state memory admission delivered verifiable gains without quietly trading away safety.

---

## 2. Tiered Gates and Two Honest NO-GO Verdicts: 229 Replays, 17 Decoys, and the Route B Bound

### 2.1 Why Stage 3 Baton 2 Honestly Declared `NO-GO` and Closed at `10/10 GO` With `-155` Net LOC

The failure mode surfaced only under adversarial replay inside an isolated sandbox. I designed four explicit delivery tiers: `T0` for zero-edit frozen-commit fast-forward releases, `T1` for pure read-only inventory audits, `T2` for narrow local non-code documentation edits, and `T3` locked to independent zero-history `gemini-4-neon-xhigh` blind audits. Alongside tiering, Home Chat Rotation 2.0 trimmed the resident `state.md` file by **`-93.89%`** down to `2,493 B` and cut cold-start first-turn context to `22,750` measured tokens (`32,490` projected against live host prompt overhead, expanding usable headroom to `260K` by `1.66x` to `1.74x`). In Stage 3 Baton 2 live-agent sandbox benchmarks, speed and cost gains beat every target: `T1` dropped to **`107.0 s`** (`-84.31%`) and **`109,193`** non-cache tokens (`-78.03%`); `T2` dropped to **`92.0 s`** (`-82.55%`), **`120,728`** non-cache tokens (`-64.14%`), and a **`1,810 B`** static header (`-82.95%`); all **`14/14`** pre-registered decoys failed closed; and runtime complexity dropped by `-217` net lines.

An uncritical replay of raw historical folders would have hidden the flaw, because legacy traces lacked `facts.json` and failed closed for the wrong reason. Once I injected valid `facts.json` payloads across all **`229`** historical traces (`41` real blocking defect traces totaling `20` `P0` and `109` `P1` findings), the `T1` eligibility guard cracked open: it locked only **`38/41`** and allowed **`3`** real defect traces (**`1` `P0` + `7` `P1`**) to escape. Two zero-diff, zero-lock live probes (an upstream open-source forensics and reply draft carrying `1` `P0` and `2` `P1` defects, plus a public issue draft citing `86` source `file:line` spans carrying `3` `P1` defects) sailed cleanly through `pre -> post --tier T1 -> verify-evidence` with `0/0/0 PASS`, while a third remote SSH production remediation trace (`2` `P1` defects) escaped whenever its production lock flag was omitted. Under the frozen contract requiring all ten gates to pass, Baton 2 issued an honest **`NO-GO`** at `8/10` (`G-04` and `G-06` failed) instead of shipping a leaky fast path.

Fixing the gap had to respect the complexity ratchet from the opposite direction. At that moment `quality_ledger.py` sat just `6` lines below its `1,633`-line monolith cap. Rather than raising the monolith ceiling, I moved the new `T1` high-risk predicate into the non-monolith helper `redaction_core.py` and wired a `+3`-line delegation call inside `quality_ledger.py` (finishing at `1,630 / 1,633` lines). The hardened guard blocked all four zero-diff escape classes: source `file:line` semantic audits, public external drafts, unflagged remote SSH operations, and live service or tunnel launches. Replacing a quadratic regex with a bounded linear pattern simultaneously cut the `2,050`-file `D-10` I/O-bomb prescan from `450.5 ms` to **`22.68 ms`**. Adding three new escape decoys (`D-15` through `D-17`) pushed Stage 3 Baton 3 to **`41/41`** locked defect traces, **`176/176`** zero-downgrade high-risk tasks, **`17/17`** decoys passed, `25` synced runtime files at **`23,143`** lines (a net **`-155`** LOC cut against mainline), and a clean **`10/10 GO`** sealed as `cp-v0.6.0`.

### 2.2 Why Route B Two-Stage Cascade Audit Stopped at `6/7 NO-GO`: Double-Run Tax and a Mathematical Pareto Bound

A second decisive sandbox test targeted `T3` audit cost through a two-stage cascade called Route B. Since `T3` tasks require independent review, a natural idea was to run a faster `gemini-4-neon-high` sentinel in Round 1, pass clean work directly, and escalate any suspected `P0`/`P1` finding or low-confidence verdict to `gemini-4-neon-xhigh`. To prevent label leakage, I extracted `10` redacted pre-fix slices from historical `P0` bugs (`20` clean-context blind subagent runs), combined them with `12` earlier cases for **`44`** total blind model runs, and froze seven admission gates (`C-01` through `C-07`) with a strict `7/7` requirement for production promotion.

Six of the seven gates passed decisively. On `C-01` and `C-02`, the `neon-high` sentinel escalated **`10/10` (`100.0%`)** of real `P0` cases with **`0`** silent passes, reached **`100.0%`** case escalation on `P1` bugs, and posted **`0.0%`** false escalations on clean slices. On `C-03`, every immutable redline, all **`10/10`** adversarial decoys, and all **`103/103`** Round 2 re-audits stayed pinned directly to `neon-xhigh`. On `C-04` and `C-06`, **`71/206` (`34.47%`)** of net `T3` tasks safely qualified for cascade admission (`62` clean and `9` defective), implemented in a **`39`**-line (`29` AST statements) offline router running in sub-millisecond time. Yet on `C-05`, the single economic gate that deducts the full double-run tax for every escalated defect (requiring `>= 12.0%` net duration reduction and `>= 10.0%` net non-cache token reduction across all `206` net `T3` tasks), the arithmetic refused to cooperate: clean direct passes saved `6.98%` gross non-cache tokens, and subtracting the `1.46%` double-run tax on the `9` escalated defects left just **`5.52%`** net non-cache savings and **`9.46%`** net duration savings.

Checking the mathematical ceiling proved that parameter tuning could never close that gap. Across historical net `T3` work, immutable high-risk tasks (hardware, control plane, Stage 0 architecture, and auth/security) already account for **`61.0%`** of total non-cache tokens and **`62.2%`** of audit duration and cannot be downgraded. Even deliberately breaking `C-03` by dropping decoys `D-07` through `D-09` lifted net non-cache savings only to **`6.95%`**, and dropping the concurrency-lock decoy `D-02` as well still hit an absolute mathematical ceiling of **`8.45%`**, permanently short of `10.0%`. I rejected two self-deceiving alternatives, lowering the frozen `C-05` bar after seeing the numbers or letting hard redlines slip into the cascade, and recorded an honest **`6/7 NO-GO`** leaving Route B archived in its sandbox with zero live changes.

The `69`-line pure standard-library Python slice below implements both the hardened `T1` zero-diff high-risk guard and the Route B double-run tax net-ledger evaluator. It rejects non-mapping inputs, Python booleans masquerading as numbers, negative or non-finite values, and non-positive baselines fail-closed. Its explicit failure boundary is equally concrete: deterministic regex predicates catch the four registered zero-diff high-risk patterns, while novel external side-effect scripts outside those patterns still require explicit domain registration.

```python
from __future__ import annotations

import math
import re
from collections.abc import Mapping, Sequence

_SOURCE_LINE_RE = re.compile(r"(?:^|[^A-Za-z0-9_./-])[A-Za-z0-9_./-]{1,160}\.(?:py|ts|tsx|rs|go|c|h|cpp):\d+")
_PUBLIC_DRAFT_RE = re.compile(r"(?:reply-draft|repro-pr|issue-[a-z0-9-]+-draft|READY_TO_FILE|SuldeDocuments)", re.I)
_SSH_OPS_RE = re.compile(r"(?:prod_ops|remediation|docker\s+rmi|nginx\s+-s\s+reload|systemctl\s+restart)", re.I)
_LIVE_TUNNEL_RE = re.compile(r"(?:xhigh-reaudit|cloudflared|trycloudflare\.com|uvicorn\s+)", re.I)


def _finite_nonneg(val: object, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"{name} must be finite number")
    num = float(val)
    if not math.isfinite(num) or num < 0.0:
        raise ValueError(f"{name} must be non-negative finite number")
    return num


def _require_bool(val: object, name: str) -> bool:
    if not isinstance(val, bool):
        raise ValueError(f"{name} must be bool")
    return val


def evaluate_tier1_guard(task_kind: str, trace_blob: str, changed_files: Sequence[str], *, has_prod_lock: bool = False) -> dict[str, object]:
    if not isinstance(task_kind, str) or not isinstance(trace_blob, str):
        raise TypeError("task_kind and trace_blob must be str")
    if isinstance(changed_files, (str, bytes)) or not isinstance(changed_files, Sequence):
        raise TypeError("changed_files must be a sequence of str")
    if any(not isinstance(p, str) for p in changed_files):
        raise TypeError("each changed file path must be str")
    locked = _require_bool(has_prod_lock, "has_prod_lock")
    reasons: list[str] = []
    if len(changed_files) > 0:
        reasons.append("workspace_diff_nonempty")
    if locked:
        reasons.append("prod_lock_present")
    combined = f"{task_kind}\n{trace_blob}"
    if _SOURCE_LINE_RE.search(trace_blob):
        reasons.append("source_file_line_audit")
    if _PUBLIC_DRAFT_RE.search(combined):
        reasons.append("public_external_draft")
    if _SSH_OPS_RE.search(combined):
        reasons.append("remote_ssh_prod_ops")
    if _LIVE_TUNNEL_RE.search(combined):
        reasons.append("live_service_or_reaudit")
    return {"allowed_t1": len(reasons) == 0, "forced_tier": "T1" if not reasons else "T3", "reasons": reasons}


def evaluate_cascade_net_ledger(ledger: Mapping[str, object], *, min_dur_pct: float = 12.0, min_nc_pct: float = 10.0) -> dict[str, object]:
    if not isinstance(ledger, Mapping):
        raise TypeError("ledger must be a mapping")
    tot_dur = _finite_nonneg(ledger.get("net_t3_total_dur_sec"), "net_t3_total_dur_sec")
    tot_nc = _finite_nonneg(ledger.get("net_t3_total_nc"), "net_t3_total_nc")
    if tot_dur <= 0.0 or tot_nc <= 0.0:
        raise ValueError("total baselines must be > 0")
    gross_dur = _finite_nonneg(ledger.get("gross_clean_dur_saving_sec"), "gross_clean_dur_saving_sec")
    tax_dur = _finite_nonneg(ledger.get("double_run_tax_dur_sec"), "double_run_tax_dur_sec")
    gross_nc = _finite_nonneg(ledger.get("gross_clean_nc_saving"), "gross_clean_nc_saving")
    tax_nc = _finite_nonneg(ledger.get("double_run_tax_nc"), "double_run_tax_nc")
    dur_floor = _finite_nonneg(min_dur_pct, "min_dur_pct")
    nc_floor = _finite_nonneg(min_nc_pct, "min_nc_pct")
    net_dur_pct = round(((gross_dur - tax_dur) / tot_dur) * 100.0, 2)
    net_nc_pct = round(((gross_nc - tax_nc) / tot_nc) * 100.0, 2)
    passed = net_dur_pct >= dur_floor and net_nc_pct >= nc_floor
    return {"c05_pass": passed, "verdict": "GO" if passed else "NO-GO", "net_dur_pct": net_dur_pct, "net_nc_pct": net_nc_pct}
```

![Tiered T0-T3 Adversarial Gate Loop and Route B 6/7 Honest NO-GO Pareto Bound](/images/posts/p11-fig1-tiered-gates-and-route-b-ceiling-styleC.png)

---

## 3. Versioned Quality Ledgers in Production and Splitting Open-Source Ideas Across Three Systems

### 3.1 `cp-v0.6.0` vs `cp-v0.5.0`: Version-Bound Quality Records Inside the Control-Plane Repository

Previously, every control-plane upgrade forced me to dig through raw logs afterward to guess whether the new release actually helped. To close that visibility gap, I built an offline read-only versioned quality ledger generator outside the synced runtime core, committing `releases/index.json` and sealed per-version snapshots across all **`7`** releases (`cp-v0.0.0` through `cp-v0.6.0`) while locking sealed records immutable. Placing the **`353`**-task sealed archive alongside the `19`-task `cp-v0.5.0` baseline and the first `26`-hour live window of `cp-v0.6.0` (`16` closed tasks, bringing cumulative telemetry to row `#369`) puts both real progress and unfinished work on one table:

| Metric Dimension | Sealed Archive (`cp-v0.0.0..0.5.0`) | `cp-v0.5.0` (Sealed Window) | `cp-v0.6.0` (First `26`-Hour Window) | Observed Delta and Verdict |
| :--- | :---: | :---: | :---: | :--- |
| **Closed Tasks and `FPY`** | `353` / `53.0%` (`187/353`) | `19` / **`47.4%`** (`9/19`) | `16` / **`50.0%`** (`8/16`) | Modest `+2.6 pp` lift; sample still below `20` |
| **Non-Cache Tokens / Closed Task** | `1.32M` to `1.71M` across releases | **`1.58M`** (`1,583,870.9`) | **`1.23M`** (`1,230,457.2`) | Clear **`-22.3%`** drop (exact `-22.31%`) |
| **KV Cache Hit and `EOF`** | `91.58%` to `94.09%` / `57` telemetry `EOF`s (`52` structured in `v0.1-v0.5`) | `93.28%` / `9` structured (`4` telemetry) | `92.76%` / `6` structured | Cache steady; cold-recompute watch continues |
| **Tier Distribution and Escapes** | Pre-tiering legacy pipeline | Full `T3` only | `T0=5`, `T3=8`, `unknown=3` | **`0`** light-channel escapes; **`0`** receipt failures |
| **Runtime Footprint and Daily Check** | Peak `35,494` LOC | `25` files / `23,298` LOC | `25` files / **`23,143`** LOC (`-155`) | Shallow glob **`138.18x`** faster (`32,049 -> 231.9 ms`) |

Running that versioned overlay daily also uncovered two operational bottlenecks immediately. First, the nightly `23:00` `precheck-overlay` job originally took `31,878 ms` because its transcript discovery performed a deep recursive walk (`32,049 ms` spent in scanning alone). Switching to a bounded shallow glob cut session scanning to **`231.9 ms`** (**`138.18x`** faster) and brought the entire overlay precheck down to **`927.8 ms`** with zero metric drift across `6,570` transcripts and all `7` releases. Second, the health monitor flagged rule `R-04` when live `MEMORY.md` drifted to `4,996 B` above its `4,300 B` ceiling. Because overwriting a resident prompt file during an active session destroys `93%` prefix KV caching, the monitor enforced `hot_write_blocked = true` and deferred compaction strictly to a cold idle rotation window.

### 3.2 Absorbing Poteto's Three Open-Source Systems Without Creating a Split-Brain Scheduler

Once `cp-v0.6.0` entered live observation, I dissected three open-source agent architectures from Poteto's ecosystem: `pstack` for on-demand high-signal workflows, `noodle` for deterministic state loops (`mise -> orders-next -> Validator -> orders`), and `brainmaxxing` for ultra-lightweight Markdown link indices and periodic `meditate` distillation. Dropping those tools straight onto my live stack would have caused immediate damage. My control-plane repository already sat at `26,961` non-test Python lines against a hard **`28,200`**-LOC ceiling with **`25/25`** synced runtime files completely full, and the orchestrator host already manages Git worktree lifecycles and worker callbacks. Running a second background order daemon inside the control plane would trigger split-brain worktree races and expose multi-worktree shared `git stash` corruption.

Before touching a single production line, I wrote a `205`-line read-only architecture blueprint backed by **`58`** verified source anchors and `11/11` passing totals checks, assigning every borrowed pattern to exactly one owner with explicit negative scope rules (`Anti-jobs`). First, the `.harness/` control plane keeps zero new synced Python files and enforces subtraction-before-addition: read-only `mise` snapshot export lives in the non-synced ledger tool, and per-repo `Anti-jobs` enter `dispatch_prompt.py` only after trimming redundant prompt constants, with zero background order daemons. Second, the tri-host advisory sidecar plugin (`406` formal knowledge docs, `29` skills) preserves its zero-veto boundary (`none_advisory_v1`) and zero steady-state prompt bloat, adopting on-demand `sharpen` methodology alongside tri-state memory admission and a deterministic `meditate` prefilter. Third, heavy state machines (`orders-next -> Validator -> orders`), stash-free serial worktree merging, and `tree-sitter` code graphs belong exclusively to the standalone Rust runtime harness (`4` crates, `51` production Rust source files totaling `29,609` LOC, `37,092` LOC with tests). That clean three-way boundary pointed Phase 1 directly at the highest-ROI live bottleneck: the sidecar plugin's runaway vector embedding backlog.

---

## 4. Tri-State Memory Admission (-97.3%), Honest Meditate Calibration, and Zero-Kill Windows Rollout

### 4.1 From Indiscriminate Embedding to `-1 / 0 / 1` Tri-State Admission: `3,708 -> 100` With `100.0%` `mem_fts` Parity

The backlog had been growing for over three days. Inside `memory.db` (`322.5 MB`, `45,084` rows and `41,376` existing vectors in the sealed pre-apply snapshot), the legacy capture pipeline marked every raw conversation turn as `embedded = 0` for vector calculation. Starting on `2026-12-29 12:01` (`2,537 >= 2,500`), my four-hour read-only monitor fired **`21`** consecutive backlog alerts as pending rows climbed to `3,675` on `2027-01-01 20:01` and **`3,708`** in the sealed `22:01` pre-apply snapshot. The root cause was conflating full-text searchability with dense-vector utility: most turns are short acknowledgements, system wrappers, or multi-screen command dumps whose `512`-dimensional vectors choke the queue and dilute semantic similarity for real engineering decisions.

The fix stayed strictly minimal. I preserved raw-first text capture and the SQLite `mem_fts` full-text index (`100.0%` exact symbol and error-string recall), while upgrading `embedded` into a tri-state column: `1` for embedded, `0` for admitted pending, and `-1` for `FTS5`-only skip. The deterministic predicate `classify_embedding_admission` admits `0` only for four high-signal classes: host compaction summaries (`summary`), entries already cited by knowledge-graph edges or annotation receipts (`202` referenced milestones), `120`-to-`2,000`-character user correction messages free of system noise (`user_correction_signal`), and turns containing explicit root-cause or postmortem conclusions (`root_cause_confirmed`). Every other process turn receives `-1`, and both secret-scanning and session-identity migration scripts were updated to preserve `-1` instead of silently resetting rows back to `0`.

Before touching the live store on `2027-01-01 22:01`, I ran a read-only dry run on the sealed `45,084`-row backup and executed the dual-track Pareto benchmark. The read-only CLI completed in **`209.64 ms`**, shrinking pending vector rows from **`3,708`** to **`100`** (`86` user corrections plus `14` root-cause confirmations) while downgrading **`3,608`** noise rows to `-1` (`2,301` routine process turns, `675` short turns, `599` heavy log echoes, and `33` system noise wrappers) for a **`-97.3%`** reduction. The dual-track Pareto judge returned **`NET_POSITIVE`** with steady-state prompt anchors locked at `91` characters (`+0` bloat) and peak characters unchanged at `394`. After live cutover, read-only SQLite checks confirmed exact cutoff conservation (`100` admitted, `3,608` marked `-1`, `41,376` existing vectors untouched, and **`100.0%`** `mem_fts` row parity). Across the next three four-hour monitoring windows (`2027-01-02 00:02`, `04:02`, and `08:02`), alerts cleared completely with pending rows holding steady at **`103`** to **`104`** (through the `08:02` monitoring cutoff, total rows rose from `45,084` to `45,095`, with only `4` of `11` newly captured turns entering the vector queue while `7` routed straight to `-1`).

### 4.2 Calibrating Inflated `64.84%` Distillation Claims and Eliminating Windows `WinError 145` for a `4/4` Zero-Kill Upgrade

Two equally instructive corrections landed alongside memory admission. The first targeted `distill_meditate`, the deterministic prefilter for pending distillation cards. In an earlier sandbox run across `91` pending cards, the script advertised an impressive **`64.84%`** reduction (`59/91`, claiming `34` hygiene-rule drafts) above its `60%` target. During Round 2 blind review, the independent auditor caught regex over-matching: broad prose keywords were misclassifying ordinary architectural notes as static lint rules, while the PostgreSQL write path lacked an idle-connection guard around its advisory transaction lock. Rather than defending an inflated metric, I stripped every broad prose keyword, restricted matching strictly to explicit AST, encoding, lint, and Windows API signals, and added `10` manually verified prose cards as forbidden false-positive negatives. Static hygiene drafts fell honestly from `34` to **`8`** (`8/8` verified with zero prose false positives and `10/10` negative cards excluded). Combined with `23` stale 30-day archives and `2` offline skill diff proposals, the calibrated reduction settled at **`36.26%`** (`33/91`, keeping `57` cards for manual sediment and `1` on hold) while leaving all `406` formal `kb.db` articles byte-identical.

The second correction unfolded during the four-endpoint Windows live rollout (Global CLI, Claude, Codex, and Antigravity). Two concrete platform traps stopped the installer fail-closed before full deployment: first, the Codex inventory probe hardcoded a `10`-second timeout while the upgraded CLI required `11.31` seconds to list installed plugins (raising the timeout to `30` seconds cleared all `26/26` legacy bridge retirements cleanly); second, active Antigravity host processes held directory handles that triggered `WinError 145`, and the legacy rollback helper attempted a destructive clear-then-copy that hit `WinError 145` again and left **`777/941`** plugin entries missing until independent Gate 2 review caught the `P0` break. I restored exact `941/941` entry parity (`850` files) from the sealed snapshot, replaced destructive directory clearing with non-destructive byte-deduplicated `in_place_sync`, and converged Global CLI, Codex, and Antigravity onto the exact same sealed runtime SHA-256 fingerprint (`12c4ffb46bce`) alongside Claude's matching `0.13.8` plugin cache for **`4/4`** live parity with **`0`** active processes killed.

The `71`-line pure standard-library Python slice below reproduces the tri-state admission classifier, migration state guard, and tightened `meditate` static prefilter. It fails closed on boolean integers, invalid states, heavy log dumps, and escaping or sealed output paths targeting `skills/` or `generation.json`. Its explicit failure boundary is straightforward: keyword-free long-form insights still rely on explicit graph edge citations to earn vector admission.

```python
from __future__ import annotations

import re
from collections.abc import Mapping
from datetime import date

EMBED_SKIPPED, EMBED_PENDING, EMBED_DONE = -1, 0, 1
_NOISE_RE = re.compile(r"(?:<SYSTEM_MESSAGE>|<USER_REQUEST>|Traceback \(most recent call last\):)", re.I)
_CORR_RE = re.compile(r"(?:\bdo not\b|\bdon't\b|\bnever\b|\bmust not\b|\bwrong approach\b|\bnot what i meant\b)", re.I)
_ROOT_RE = re.compile(r"(?:\broot cause\b|\bverified root cause\b|\bpostmortem\b|\bregression invariant\b)", re.I)
_STATIC_RE = re.compile(r"(?<![A-Za-z0-9_])(?:AST|BOM|CRLF|UTF-8|PYTHONDONTWRITEBYTECODE|CREATE_NO_WINDOW|shebang|normcase|selectors\.DefaultSelector)(?![A-Za-z0-9_])")
_LOG_PREFIX = ("`" * 3, "{", "}", "[", "]", "File ", "|", "+", ">", "$")


def _is_log_echo(text: str) -> bool:
    if len(text) > 2000:
        return True
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    return len(lines) >= 6 and (sum(1 for ln in lines if ln.startswith(_LOG_PREFIX)) / len(lines)) > 0.40


def classify_tri_state_admission(role: str, content: str, *, referenced: bool = False) -> tuple[int, str]:
    if not isinstance(role, str) or not isinstance(content, str) or not isinstance(referenced, bool):
        raise TypeError("role/content must be str and referenced must be bool")
    norm_role, text = role.strip().lower(), content.strip()
    if norm_role == "summary":
        return EMBED_PENDING, "summary"
    if referenced:
        return EMBED_PENDING, "milestone_referenced"
    if len(text) < 120:
        return EMBED_SKIPPED, "too_short"
    if _NOISE_RE.search(text):
        return EMBED_SKIPPED, "system_or_log_noise"
    if _is_log_echo(text):
        return EMBED_SKIPPED, "heavy_log_echo"
    if norm_role == "user" and _CORR_RE.search(text):
        return EMBED_PENDING, "user_correction_signal"
    if _ROOT_RE.search(text):
        return EMBED_PENDING, "root_cause_confirmed"
    return EMBED_SKIPPED, "fts_only_process"


def preserve_tri_state_on_migrate(current_state: int, *, content_mutated: bool) -> int:
    if isinstance(current_state, bool) or not isinstance(current_state, int):
        raise TypeError("current_state must be int")
    if not isinstance(content_mutated, bool):
        raise TypeError("content_mutated must be bool")
    if current_state not in (EMBED_SKIPPED, EMBED_PENDING, EMBED_DONE):
        raise ValueError(f"invalid embedded state: {current_state}")
    if current_state == EMBED_SKIPPED:
        return EMBED_SKIPPED
    return EMBED_PENDING if content_mutated else current_state


def triage_distill_card(card: Mapping[str, object], *, now_iso: str, target_rel: str) -> tuple[str, str]:
    if not isinstance(card, Mapping) or not isinstance(now_iso, str) or not isinstance(target_rel, str):
        raise TypeError("card must be mapping and now_iso/target_rel must be str")
    norm_target = target_rel.replace("\\", "/").lower()
    if ".." in norm_target.split("/") or "skills/" in norm_target or "generation.json" in norm_target:
        raise ValueError("sealed or escaping offline output target rejected")
    lesson = str(card.get("lesson") or "").strip()
    ev_status = str(card.get("evidence_status") or "unverified").strip().lower()
    ev_count = card.get("evidence_count", 0)
    if isinstance(ev_count, bool) or not isinstance(ev_count, int) or ev_count < 0:
        raise ValueError("evidence_count must be non-negative int")
    age_days = (date.fromisoformat(now_iso[:10]) - date.fromisoformat(str(card.get("date") or "")[:10])).days
    if ev_status == "inconclusive" or (ev_status != "verified" and ev_count < 2):
        return ("archive_cold", "stale_ge_30d") if age_days >= 30 else ("hold_pending_evidence", "awaiting_repro")
    if _STATIC_RE.search(lesson):
        return "route_hygiene_rule", "strict_static_signal"
    return "keep_for_sediment", "verified_prose_candidate"
```

![Three-System Ownership Split, Tri-State Memory Admission Funnel (-97.3%), and Honest Meditate Calibration](/images/posts/p11-fig2-three-state-memory-admission-funnel-styleC.png)

---

## 5. Honest Boundaries and Remaining Engineering Debt

Stepping back across tiered gates, versioned quality ledgers, three-system boundary mapping, and tri-state memory admission leaves one clear operational discipline: **freeze failure thresholds in code before benchmarking, accept honest `NO-GO` verdicts from adversarial replay, and treat every shortcut bought by relaxing thresholds, widening regexes, or destructive rollbacks as hidden debt.**

Four explicit limits remain open today. First, `cp-v0.6.0` has accumulated only `26` live hours and `16` closed tasks; although per-task non-cache cost dropped `22.3%` versus `cp-v0.5.0` with `0` escapes, sample size has yet to reach the `20`-to-`30`-task seal bar, and live `T1` and `T2` samples still stand at `0`, deferring final verdict to a full `7`-day backfill. Second, resident `MEMORY.md` sits at `4,996 B` above its `4,300 B` ceiling and must wait for a cold idle rotation window so prefix KV caching stays intact near `93%`. Third, Route B's two-stage cascade proved `neon-high` can catch `10/10` real `P0` defects, yet remains archived in sandbox because hard redlines hold `61.0%` of net `T3` non-cache volume and block `C-05`. Fourth, the `100` to `104` admitted high-signal memory rows remain queued for on-demand embedding, while optional historical vector pruning and the Rust harness multi-stage order loop remain strictly gated behind independent blind review and Pareto checks prior to any production rollout.
