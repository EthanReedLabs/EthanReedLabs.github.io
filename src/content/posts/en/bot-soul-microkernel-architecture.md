---
title: "A 74-Line Microkernel, Cross-Kernel Dual Locks, and Blind Red-Team Audits: Single-Writer Control Plane Across 23 Repos"
subtitle: "From 13,708-character templates and 37.50% streaming disconnects to a .harness/ single-writer control plane, cross-kernel two-stage reaping dual locks, and 98.54% final blind audits."
description: "From 13,708-character templates and 37.50% streaming disconnects to a .harness/ single-writer control plane, cross-kernel two-stage reaping dual locks, and 98.54% final blind..."
lang: "en"
slug: "bot-soul-microkernel-architecture"
translationKey: "sulde-series-04"
pubDate: 2026-12-23
series: "3-Plane Multi-Agent Control Plane & Sulde"
seriesOrder: 4
tags:
  - "microkernel"
  - "control-plane"
  - "file-locking"
  - "blind-audit"
  - "telemetry"
author: "EthanReedLabs"
readingTimeMinutes: 22
draft: false
heroImage: "/images/posts/en/p04-fig1-soul-microkernel-role-matrix-styleC.png"
---

> **Empirical Baseline**: Building on the steady-state Sulde (`v0.13.6`) sidecar in [From 98.21% Hook Timeouts to 1 ms Read-Only FTS5: Hot-Path Storage and Dual-Kernel Contracts (Sulde v0.1 to v0.12)](/en/posts/sulde-evolution-v01-to-v12/) and [Zero Model Coupling, Sub-2 ms Shadow Telemetry, and 4D Pareto Gates: Steady-State Governance in Sulde v0.13](/en/posts/sulde-evolution-v13-governance/), this article dissects the cross-project single-writer control plane (`Gen 0` to `Gen 2`, plus `Gen 4` dual locks and dispatch compilation), introduced at overview level in [137 Multi-Agent Production Runs: Replacing Monolithic Prompts with a 3-Plane Write-Isolated Control Plane](/en/posts/overview-plugin-plus-bot/). All metrics come from `.harness/telemetry.tsv` (`2026-12-06T12:36:22Z` to `2026-12-23T12:39:43Z`, `10` active delivery days, `23` redacted repositories and workspaces, **`N = 137`** production orchestrations, **`397`** sub-agent instances). Master index: [Series Overview (Part 1)](/en/posts/overview-plugin-plus-bot/).

## 1. The `74`-Line `SOUL.md` Microkernel and `.harness/` Single-Writer Compilation Pipeline

### 1.1 Gen 0 Orchestrator-Plus-Coder Breakdown and the `74`-Line `SOUL.md` Budget

Inside a single repository, letting one session both decompose requirements and edit source files barely holds together under light load. Once parallel delivery scaled across `23` redacted repositories, that Gen 0 orchestrator-plus-coder topology broke down simultaneously across attention and context capacity. My primary controller tried to split incoming tickets while reading source trees and executing test suites directly; build logs rapidly flooded the context window, and acceptance criteria tucked into the trailing half of compound requests vanished silently. I tested two intermediate compromises before cutting the cord. First, I kept appending per-repository taboos and release checklists into the resident system prompt, which bloated the static prefix and diluted the attention weight of core safety invariants. Second, I allowed the controller to switch roles temporarily and write code directly, which triggered a dual-track collision against plugin dispatch skills until Sulde `v0.13.3` parked `8` dispatch skills on Antigravity and retained only `21` cognitive skills to sever the conflict completely.

Stopping the bleeding required compressing the resident controller into a **`74`-line `SOUL.md` microkernel** stripped of single-repository minutiae and sprawling examples. I partitioned those `74` lines by invocation frequency and blast radius into five core primitives. The first primitive draws an explicit duty boundary: the control plane only decomposes requests, compiles dispatch briefs, advances run state, and executes final closeout, while remaining strictly barred from reading large source files, modifying business code, or running lengthy builds. The second primitive enforces tuple anti-collapse decomposition alongside a hard concurrency cap. The third primitive defines anchor persistence and handoff boundaries whenever a session approaches soft or hard context watermarks (detailed in the four-state drain-and-rotate lifecycle in [After 84.64M Tokens in 25 Minutes: Zero-Token Prechecks, Dual-Axis Sentinels, and Watermark Hot-Swap Ops](/en/posts/bot-anti-burn-deterministic-ops/)). The fourth primitive locks exclusive write authority over `.harness/` to the control plane, and the fifth mandates a zero-history red-team blind audit before any change merges.

Among those five primitives, the **anti-collapse decomposition protocol** sets the reliability floor for parallel delivery. Real engineering tasks arrive as colloquial compound sentences, such as a request to fix an API parser exception, add regression coverage along the way, and verify the packaging configuration. Under single-turn context pressure, an execution worker finishes the first clause, declares victory, and quietly drops the remaining clauses. `SOUL.md` requires rewriting every sub-task into an explicit three-part tuple consisting of **verb, target, and verifiable artifact**, followed by a mandatory pre-dispatch check asking which half of the original request would go missing if only item one shipped. Any detected omission splits into an independent verifiable sub-task assigned to its own clean execution window. Paired with a hard per-terminal concurrency cap, the control plane launched **`397`** sub-agent instances across **`N = 137`** production orchestrations, recording a mean of **`2.90`** instances per run, a median of **`3`**, and an observed range of **`[1, 6]`**, maintaining **`100%`** compliance with the physical `<= 6` concurrency guardrail.

### 1.2 `.harness/` Single-Writer Ledger Isolation, `Protocol V3.0` Diet, and Per-Repo Static Compilation

Compressing the resident controller down to `74` lines immediately exposed the next concurrency fault line: global runtime state storage. Prior to Gen 2, task progress notes, troubleshooting summaries, and temporary lock manifests sat scattered inside individual business repositories. Whenever multiple parallel workers wrote status updates back to the same checkout, they clobbered each other's files and occasionally swept temporary control artifacts straight into business commit history. To eliminate multi-writer races at the directory permission layer, I consolidated every cross-repo mutable artifact outside all business repositories into a dedicated **`<CONTROL_PLANE>/.harness/`** directory governed by strict **single-writer isolation**. Global progression state in `state.md`, verified engineering findings in `lessons.md`, advisory and lease manifests under `locks/`, the append-only orchestration ledger in `telemetry.tsv`, and structured policy tables in `repo_guardrails.json` and `cross_repo_contracts.json` accept writes solely from the control plane. Execution-plane workers hold strictly read-only visibility into those ledgers or interact only through narrow controlled scripts, removing shared-file clobber races by construction.

Once ledgers and repository-specific rules moved out of the resident prompt, the payload bloat inside my first cross-repo specification, `Protocol V2.0`, stood out in stark relief. That initial manual spanned `23` sections totaling **`7,791`** body characters and **`13,708`** full-template characters injected on dispatch. Auditing every section during the `V2.0` to `V3.0` refactor removed **`8,699`** full-template characters overall, cutting body size by **`58.00%`** (`7,791` to `3,272`) and full-template size by **`63.46%`** (`13,708` to `5,009`, incorporating a `12/22` deduplication pass that trimmed another `19.9%` from the body and `24.0%` from the template). Those deleted `8,699` characters clustered into three negative-return categories: clauses forcing workers to append per-tool-call event narrations (which burned **`15K to 35K` tokens** per run purely on process recounting), generic engineering platitudes repeated verbatim on every ticket, and verbose role-play framing paired with duplicated reminders.

After stripping repository-level red lines out of the resident prompt, I shifted them into compile-time static injection keyed by target repository inside the control plane, currently maintaining dedicated guardrails for **`6`** high-frequency core repositories alongside **`3`** cross-repo interface contracts. A real production incident demonstrated why static compile-time injection cannot be left to memory or informal conventions. During a runtime module refactor in a stateful API service, an execution worker quietly altered an internal field participating in digest calculation, shifting the server-computed **`executor_digest`**. Because that worker omitted the legacy digest fallback entry from the cross-repo compatibility map, every existing in-flight session failed immediately with **HTTP `409 Conflict`** on its next continuation request right after deployment. Zero-tolerance compatibility invariants break whenever an architecture relies on model recall across sessions; once I registered that digest contract inside `cross_repo_contracts.json` and wired the dispatch compiler to inject matching contracts automatically on every ticket targeting either repository, that entire class of breaking change stopped crossing the compilation gate.

![The 74-line SOUL.md microkernel, static .harness/ compilation injection, and three-tier role_matrix dispatch architecture](/images/posts/en/p04-fig1-soul-microkernel-role-matrix-styleC.png)

The dispatch compiler itself has to be deterministic, dependency-free, and hostile toward malformed arguments before a single worker spawns. The `54`-line pure standard-library Python function below implements the core logic of `compile_dispatch_brief`. Before assembling a `Protocol V3.0` dispatch packet, it enforces non-empty strings for `repo_key`, `task_id`, and `task_body`, rejects booleans masquerading as an integer `max_workers` limit (because `isinstance(True, int)` evaluates to true in Python), validates that the active worker count sits strictly within `[1, 6]` with unique non-empty names capped at `20` characters to prevent host truncation deadlocks on wait handles, and compiles strictly the guardrails and cross-repo contracts matching the requested `repo_key`. Finally, it appends immutable execution limits and `.harness/` single-writer rules so every worker opens its window with minimal, exact, non-negotiable boundaries.

```python
from __future__ import annotations

from collections.abc import Mapping, Sequence

HARD_CONCURRENCY_CAP = 6
MAX_WORKER_NAME_LEN = 20


def compile_dispatch_brief(
    repo_key: str,
    task_id: str,
    task_body: str,
    worker_names: Sequence[str],
    guardrails: Mapping[str, Sequence[str]],
    contracts: Sequence[Mapping[str, object]],
    max_workers: int = HARD_CONCURRENCY_CAP,
) -> str:
    if not all(isinstance(v, str) and v.strip() for v in (repo_key, task_id, task_body)):
        raise ValueError("repo_key, task_id, and task_body must be non-empty strings")
    if isinstance(max_workers, bool) or not isinstance(max_workers, int) or not (1 <= max_workers <= HARD_CONCURRENCY_CAP):
        raise ValueError(f"max_workers must be an int in [1, {HARD_CONCURRENCY_CAP}]")
    if not isinstance(worker_names, Sequence) or isinstance(worker_names, (str, bytes, bytearray)):
        raise ValueError("worker_names must be a sequence of worker identifiers")
    clean_workers: list[str] = []
    for raw_name in worker_names:
        if not isinstance(raw_name, str):
            raise ValueError("each worker name must be a string")
        name = raw_name.strip()
        if not name or len(name) > MAX_WORKER_NAME_LEN:
            raise ValueError(f"worker name must be 1..{MAX_WORKER_NAME_LEN} chars")
        clean_workers.append(name)
    if not (1 <= len(clean_workers) <= max_workers) or len(set(clean_workers)) != len(clean_workers):
        raise ValueError(f"workers must be unique and within [1, {max_workers}]")

    repo = repo_key.strip()
    repo_rules = [str(r).strip() for r in guardrails.get(repo, ()) if str(r).strip()]
    linked_contracts: list[str] = []
    for item in contracts:
        repos = item.get("repos", ())
        if isinstance(repos, Sequence) and not isinstance(repos, (str, bytes, bytearray)) and repo in repos:
            linked_contracts.append(f"{item['id']}: {item['rule']}")

    lines = [
        f"[DISPATCH V3.0] repo={repo} task={task_id.strip()} workers={','.join(clean_workers)}",
        f"## Task Contract\n{task_body.strip()}",
        "## Compiled Repo Guardrails",
        *(f"- {rule}" for rule in (repo_rules or ["(none)"])),
        "## Linked Cross-Repo Contracts",
        *(f"- {entry}" for entry in (linked_contracts or ["(none)"])),
        "## Immutable Worker Limits",
        "- context < 100K; read <= 120 lines/slice; serial small writes; Fail-2 stop.",
        "- .harness/ ledgers are single-writer (control plane only); never write directly.",
    ]
    return "\n".join(lines)
```

## 2. Zero-Token `.harness/scripts/gate.py`: Cross-Kernel Linearizable Dual Locks and Hunk-Delta Anti-Cheating

### 2.1 External `base_sha`, Git Blob SHA-1 Advisory Locks, and the Cross-Kernel Two-Stage Reaping Dual-Lock Protocol

Once concurrent multi-repo changes reach merge verification, prompt instructions alone fail against two predictable bypass modes. First, an execution worker inside a repository can rewrite local commit history by amending prior commits or rebasing branches, quietly invalidating any diff baseline stored inside that same repository. Second, a worker under test pressure can edit existing benchmark assertions to manufacture a green build. To shut the history-rewrite loophole permanently, `gate.py pre` records the pre-dispatch baseline commit hash **`base_sha`** inside the single-writer directory `<CONTROL_PLANE>/.harness/` outside every business repository, leaving the execution plane with zero write access to its own reference anchor. Protecting test suites proved trickier across operating systems: my early design flipped OS read-only file attributes on locked test files, which behaved predictably on macOS yet triggered recurring **`WinError 5`** access-denied failures on Windows NTFS during `git checkout` and build cleanup, repeatedly wedging entire test directories.

Retiring OS read-only bits led directly to **Git Blob SHA-1 advisory locks** isolated under a **`(repo, task_id)`** namespace. During `gate.py pre`, the gate walks protected file paths, computes native Git object digests (`b"blob " + str(len(raw)).encode() + b"\0" + raw` hashed with SHA-1), and writes the manifest into `.harness/locks/`. Before merge, `gate.py post` recomputes those digests in under `1 s`, halting unauthorized test edits with zero permission conflicts across macOS and Windows. On Windows NTFS, reading protected paths also requires walking every path segment via `os.lstat` to reject symlinks and **`0x400` reparse points (junctions)** alongside absolute paths and `..` traversal (dual-kernel NTFS reparse mechanics appear in [From 98.21% Hook Timeouts to 1 ms Read-Only FTS5: Hot-Path Storage and Dual-Kernel Contracts (Sulde v0.1 to v0.12)](/en/posts/sulde-evolution-v01-to-v12/)), preventing stray directory junctions from redirecting hash checks to decoy files outside the repo.

While the first advisory lock guards test integrity, a second atomic lease lock protects `.harness/` global ledgers and shared repository write exclusivity on a single host, permitting automated recovery after a **`7200s` (2-hour) TTL** if a lock holder crashes. The naive intuition creates the lock via `O_CREAT | O_EXCL`, then upon encountering `FileExistsError` reads the file, checks expiration, writes a temporary file, and invokes bare `os.replace` to overwrite the stale lock. Tracing concurrent interleavings exposes a fatal **split-brain dual-master** race: `os.replace` closes the reader half-write window yet **lacks compare-and-swap (CAS) semantics**. Suppose expired lock A just crossed `7200s` and Workers B and C observe expiration simultaneously. Fast-path Worker B executes `os.replace` first, installs its own lease, and enters the critical section. Milliseconds later, slow-path Worker C executes its already-scheduled `os.replace` and unconditionally overwrites B's live lease, leaving both masters concurrently corrupting the single-writer ledger.

Constructing linearizable mutual exclusion atop a local filesystem without native CAS requires serializing expiration takeover and voluntary release behind a second kernel atomic barrier. On the normal fast path, a contender invokes `O_CREAT | O_EXCL` directly to create the primary lock. Upon hitting `FileExistsError`, it inspects the existing lease while applying a **half-write grace window (`corrupt_grace_sec = 10.0`)** to any empty or truncated JSON payload whose modification timestamp falls within the previous `10 s`, preventing a concurrent fast-path writer still flushing bytes from being preempted on a transient `JSONDecodeError`. Once expiration or past-grace corruption is confirmed, the contender must exclusively create a secondary reaping barrier **`<lock>.reap`** using `O_CREAT | O_EXCL`. If a crashed predecessor leaves `.reap` stranded past `30 s` (`reap_stale_sec = 30.0`), **stale `.reap` self-healing** unlinks the orphan barrier and retries acquisition so a single crash can never deadlock the host.

The sole contender holding `.reap` performs a **double-check** on the primary lock inside the serialized critical section. If a fast-path peer renewed the primary lock in the interim, the contender backs off immediately. If the prior owner released and deleted the primary lock before `.reap` was acquired, calling `os.replace` is strictly forbidden because it would silently clobber any brand-new fast-path holder; instead, the contender falls back to `O_CREAT | O_EXCL` exclusive creation. Only when the expired primary lock still occupies disk (guaranteeing concurrent fast-path callers bounce off kernel `FileExistsError`) does the contender `fsync` a same-directory temporary file and execute atomic `os.replace` takeover. Voluntary release enters the same `.reap` barrier, checking exact `lease_id` equality before unlinking and returning `True` so a stalled process never deletes a successor's fresh lease. The `83`-line pure standard-library implementation below closes out reparse-safe `git_blob_sha1`, finite-TTL-checked `acquire_lease`, and `release_lease`:

```python
from __future__ import annotations
import hashlib, json, math, os, stat, time
from pathlib import Path
def git_blob_sha1(repo_root: Path, rel_path: str) -> str:
    cur = root = repo_root.resolve(); rel = Path(rel_path)
    if rel.is_absolute() or ".." in rel.parts: return "MISSING"
    for part in rel.parts:
        try: st = os.lstat(cur := cur / part)
        except OSError: return "MISSING"
        if stat.S_ISLNK(st.st_mode) or (getattr(st, "st_file_attributes", 0) & 0x400):
            raise ValueError(f"Reparse or symlink forbidden: {cur}")
    if not (res := cur.resolve()).is_relative_to(root) or not res.is_file(): return "MISSING"
    raw = res.read_bytes()
    return hashlib.sha1(f"blob {len(raw)}\0".encode("utf-8") + raw).hexdigest()
def _win_op(fn) -> None:
    for i in range(6):
        try: fn(); return
        except PermissionError:
            if i == 5: raise
            time.sleep(0.02)
_unlink = lambda p: _win_op(lambda: p.unlink(missing_ok=True))
def _write_excl(path: Path, raw: bytes) -> None:
    fd = os.open(str(path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    try:
        mv = memoryview(raw)
        while mv: mv = mv[os.write(fd, mv):]
        os.fsync(fd)
    except BaseException: os.close(fd); _unlink(path); raise
    os.close(fd)
def _read_lease(path: Path) -> tuple[dict[str, object] | None, bool]:
    for i in range(2):
        try:
            if isinstance(d := json.loads(path.read_text("utf-8")), dict): return d, True
        except FileNotFoundError: return None, False
        except (OSError, json.JSONDecodeError): pass
        if i == 0: time.sleep(0.05)
    return None, path.exists()
def _is_busy(path: Path, cur: dict[str, object] | None, now: float, grace: float) -> bool:
    if cur is not None and isinstance(exp := cur.get("expires_at"), (int, float)) and not isinstance(exp, bool):
        return float(exp) > now
    try: return path.stat().st_mtime >= now - grace
    except OSError: return False
def _enter_reap(reap: Path, stale_sec: float) -> None:
    for i in range(6):
        try: _write_excl(reap, f"{os.getpid()}\n".encode("utf-8")); return
        except (FileExistsError, PermissionError) as exc:
            try:
                if i == 0 and reap.stat().st_mtime < time.time() - stale_sec: _unlink(reap); continue
            except OSError: pass
            if i < 5: time.sleep(0.02); continue
            raise BlockingIOError("Concurrent lease mutation in progress") from exc
def acquire_lease(lock_path: Path, owner: str, ttl_sec: int = 7200, corrupt_grace_sec: float = 10.0, reap_stale_sec: float = 30.0) -> dict[str, object]:
    if not isinstance(owner, str) or not owner.strip() or isinstance(ttl_sec, bool) or not isinstance(ttl_sec, (int, float)) or not math.isfinite(ttl_sec) or ttl_sec <= 0:
        raise ValueError("owner must be non-empty str and ttl_sec must be finite > 0")
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    rec: dict[str, object] = {"owner": owner.strip(), "lease_id": f"{owner.strip()}:{os.getpid()}:{time.time_ns()}", "expires_at": time.time() + ttl_sec}
    raw = (json.dumps(rec) + "\n").encode("utf-8")
    for i in range(3):
        try: _write_excl(lock_path, raw); return rec
        except (FileExistsError, PermissionError):
            cur, exists = _read_lease(lock_path)
            if not exists and i < 2: time.sleep(0.01); continue
            if exists and _is_busy(lock_path, cur, time.time(), corrupt_grace_sec): raise BlockingIOError(f"Resource busy: {lock_path.name}")
            break
    reap, tmp = Path(f"{lock_path}.reap"), lock_path.parent / f".{lock_path.name}.{os.getpid()}.{time.time_ns()}.tmp"
    _enter_reap(reap, reap_stale_sec)
    try:
        cur, exists = _read_lease(lock_path)
        if exists and _is_busy(lock_path, cur, time.time(), corrupt_grace_sec): raise BlockingIOError("Lease renewed concurrently")
        rec["expires_at"] = time.time() + ttl_sec; raw = (json.dumps(rec) + "\n").encode("utf-8")
        if not exists:
            try: _write_excl(lock_path, raw); return rec
            except (FileExistsError, PermissionError) as exc: raise BlockingIOError("Fast-path race") from exc
        _write_excl(tmp, raw); _win_op(lambda: os.replace(str(tmp), str(lock_path))); return rec
    finally: _unlink(tmp); _unlink(reap)
def release_lease(lock_path: Path, lease_id: str, reap_stale_sec: float = 30.0) -> bool:
    if not lock_path.parent.exists(): return False
    _enter_reap(reap := Path(f"{lock_path}.reap"), reap_stale_sec)
    try:
        cur, exists = _read_lease(lock_path)
        if not exists or not cur or cur.get("lease_id") != lease_id: return False
        _unlink(lock_path); return True
    finally: _unlink(reap)
```

### 2.2 Hunk-Delta Anti-Cheating Scans in `gate.py post` and Zero-Exemption Credential Defense

The other deterministic pre-merge check inside `gate.py post` is a static anti-cheating scanner designed to block two frequent commit pollutants at zero token cost: leftover placeholder markers dropped by hurried execution workers, and hardcoded credentials written accidentally into tracked files (including API keys, private key blocks, and authenticated connection strings). My first revision used a straightforward per-line regex that aborted the merge whenever any `+` line inside a unified diff matched a placeholder token. That rule behaved accurately on ordinary source code, then produced waves of false positives inside repositories carrying frontend build artifacts or minified configuration bundles. Those single-line compressed bundles routinely stretch to **`>= 2048` characters** on a single line; changing even a handful of bytes forces `git diff` to emit the entire previous line as a `-` line and the entire updated line as a `+` line, dragging every preexisting upstream placeholder substring into the added side and repeatedly halting valid releases.

Exempting long lines wholesale to silence false positives would create a blind spot for smuggling fresh placeholders or secret keys inside minified bundles. Instead, `gate.py post` splits enforcement by line length and risk class. On ordinary source lines (`< 2048` characters), any newly added placeholder on a `+` line fails immediately. On compressed single-line bundles (`>= 2048` characters), the scanner aggregates counts across the same diff hunk and blocks only when `add_count > rem_count`, passing flat or shrinking legacy counts. Hardcoded credentials and private key signatures carry **zero exemption across all line lengths**: any `+` line matching a secret pattern halts the commit regardless of length. Combined with external `base_sha` anchoring and dual locks, these checks cover **`9` core gate unit tests** out of the control plane's **`30`** automated tests; the remaining **`21`** zero-token precheck unit tests appear in [After 84.64M Tokens in 25 Minutes: Zero-Token Prechecks, Dual-Axis Sentinels, and Watermark Hot-Swap Ops](/en/posts/bot-anti-burn-deterministic-ops/).

## 3. Clean-Context `Gate 2` Red-Team Blind Audit Firewall Isolated from Author Defenses

Zero-token deterministic scripts stop history rewrites, test tampering, dual-writer ledger corruption, and credential leaks cold. Semantic review sits outside their reach: hash checks and regular expressions cannot tell whether a patch quietly drifts away from its original contract, nor can they detect an exception handler that silently masks runtime failures behind a fallback branch. In my earliest workflow, I let the blue-team worker self-audit at the end of its own session and attach an author test summary before merge, and subtle regressions kept slipping through. The underlying failure mechanism stems from path dependence and sunk-cost anchoring inside conditional generative models. After a worker invests tens of thousands of tokens building an implementation and sees local unit tests turn green, its entire derivation chain persists inside the self-attention prefix. Asking that same session to review its own output, or forwarding the author's prose rationalization to a downstream reviewer, anchors subsequent sampling onto the existing trajectory and nudges the model into reframing boundary defects as intended graceful degradation.

Severing anchoring bias physically required replacing self-review with the **`Gate 2` red-team blind audit firewall** isolated from every author defense. Prior to merge, the control plane spawns a **zero-history, read-only session pinned strictly to the highest reasoning tier (`xhigh`)**, refusing any cost-saving downgrade on the final gatekeeper. All blue-team conversation transcripts, verbal justifications, and dirty local workstation assumptions are stripped away. The red-team auditor receives strictly four raw factual inputs: the original task contract locked prior to dispatch, the ground-truth `git diff` computed against the external `base_sha` persisted in `.harness/`, raw exit codes and evidence summaries from actual gate and unit-test executions, and the full redaction rescan report. Operating from an unpolluted context window, the red team reconstructs change semantics directly from the diff, verifies every clause against the locked contract, and emits an independent `PASS` or `REJECT` verdict.

![Zero-history xhigh Gate 2 red-team blind audit firewall and two final-stage P1 intercepts](/images/posts/en/p04-fig2-gate2-blind-audit-firewall-styleC.png)

Across **`N = 137`** production deliveries spanning `23` repositories, after in-task test verification and first-pass red-team rework, the final `Gate 2` blind audit recorded a **`98.54%` (`135 / 137`)** pass rate while still intercepting **`2`** genuine P1 regressions at the final gate whose author-side test suites appeared completely green (a `1.46%` final-stage rejection rate). The first intercept occurred during **Run `#63`**: while refactoring a result-generation pipeline, the execution worker sought to prevent errors in a dynamic processing branch from aborting the overall workflow and quietly inserted an exception catch block that overwrote output with a static template, raising zero errors and writing zero anomaly markers to the logs. Because existing automated tests only asserted happy-path inputs and non-empty responses, the author's entire local regression suite passed cleanly. Reading the raw `git diff` line by line against the original contract without any author narrative, the zero-history red team immediately spotted the silent fallback disguising genuine runtime failures as successful completions and blocked the merge as a defect-masking P1 regression.

The second final-stage intercept occurred during **Run `#76`**, exposing a path-dependency regression masked by a dirty local workstation. Inside the Sulde release entry point, the worker retained an in-process `load_module()` call that quietly stripped the `scripts/kb` search directory, causing lazy imports of `sulde_paths` to raise `ModuleNotFoundError` on clean hosts while omitting automatic resolution of the sealed `runtime_root`. Stale directory caches and leftover environment variables kept local self-tests green on the author's machine. Insulated from those host artifacts, `Gate 2` traced clean import resolution directly from the `git diff` and caught the defect before release. That intercept drove Track A to replace in-process `load_module()` with `python -B` subprocess forwarding plus automatic `runtime_root` lookup from `deployment-generation.json`, closing out the steady-state **`v0.13.6`** cap of Sulde (subprocess forwarding details appear in [Zero Model Coupling, Sub-2 ms Shadow Telemetry, and 4D Pareto Gates: Steady-State Governance in Sulde v0.13](/en/posts/sulde-evolution-v13-governance/)).

## 4. Complete Empirical Decomposition of `N = 137` (`397` Instances) and Physical Boundaries of a Single-Host Control Plane

Once the `74`-line microkernel, dual locks, and `Gate 2` blind audit all went live, multi-repo concurrency surfaced the next operational tension: compute allocation. Pinning search, lint checks, and routine coding to `xhigh` multiplies latency and token burn; downgrading every worker uniformly forfeits deep reasoning during complex fault triage and final audits. After `16` uniform `xhigh` baseline runs in `Phase 1`, I adopted a **three-tier heterogeneous `role_matrix`** schedule: light or medium tiers handle read-only exploration and verification, coding shifts by repository risk, and final `Gate 2` blind audits stay pinned to `xhigh`. Through `2026-12-23`, `.harness/telemetry.tsv` logged **`N = 137`** orchestrations and **`397`** sub-agent instances across `10` active delivery days (mean `2.90`, median `3`, peak `6`), **`67`** pre-merge rework cycles (`62/137 = 45.26%` of runs, max `2` per run, `0` Fail-2 breaches), **`23`** streaming disconnects (`unexpected EOF`, `22/137 = 16.06%` of runs), and **`135 / 2`** final `Gate 2` verdicts (`98.54%`), summarized by `effort_mode` below:

| Scheduling Policy | Runs (`N`) | Share | Instances (Total / Mean / Peak) | Pre-Merge Rework (Count / Run Rate) | Streaming EOF (Count / Run Rate) | Final Gate 2 Verdict (PASS / REJECT) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`xhigh`** (early uniform high-reasoning tier) | `16` | `11.68%` | `59` / `3.69` / `6` | `4` / `25.00%` (`4/16`) | `1` / `6.25%` (`1/16`) | `16 / 0` (`100.00%`) |
| **`role_matrix`** (three-tier heterogeneous matrix) | `118` | `86.13%` | `332` / `2.81` / `5` | `62` / `48.31%` (`57/118`) | `22` / `17.80%` (`21/118`) | `116 / 2` (`98.31%`) |
| **`high`** (narrow doc-review single override) | `3` | `2.19%` | `6` / `2.00` / `2` | `1` / `33.33%` (`1/3`) | `0` / `0.00%` (`0/3`) | `3 / 0` (`100.00%`) |
| **Full Sample Total** | **`137`** | **`100%`** | **`397` / `2.90` / `6`** | **`67` / `45.26%` (`62/137`)** | **`23` / `16.06%` (`22/137`)** | **`135 / 2` (`98.54%`)** |

Comparing the `xhigh` and `role_matrix` aggregate rows directly invites a textbook analytical error: at first glance, adopting the three-tier matrix appears to push the rework run rate from `25.00%` up to `48.31%` and the streaming disconnect rate from `6.25%` up to `17.80%`. That static aggregation mixes fundamentally different workloads into the same denominator. The initial `16` `xhigh` runs consisted almost entirely of localized single-repository fixes running at modest concurrency and compact prompt footprints. Switching to `role_matrix` coincided directly with fanning out concurrent delivery across all `23` repositories while still carrying the `13,708`-character `Protocol V2.0` template and reusing long-lived worker sessions. Separating the full timeline chronologically across four control-plane evolution stages (`Phase 1` to `Phase 4`, keeping the `3` isolated read-only documentation reviews on `12/21` out of the coding comparison) cleanly disentangles template compression, decomposition granularity, and stricter red-team rejection standards:

| Control-Plane Evolution Stage | Runs (`N`) | Mean Instances / Run | Rework Run Rate (`retries >= 1`) | EOF Run Rate (`eofs >= 1`) | Underlying Shift and Confounder Decomposition |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`Phase 1`**: Uniform `xhigh` baseline (`12/06` to `12/07`) | `16` | `3.69` | `25.00%` (`4/16`) | `6.25%` (`1/16`) | Early localized single-repo fixes with low protocol payload and low concurrency |
| **`Phase 2`**: `role_matrix` + `V2.0` template (`12/07` to `12/13`) | `32` | `3.91` | `50.00%` (`16/32`) | **`37.50%` (`12/32`)** | Full multi-repo fanout; `13,708`-char template plus persistent reused sessions drove EOF peak |
| **`Phase 3`**: `role_matrix` + `V3.0` compression (`12/14` to `12/15`) | `26` | `3.38` | **`65.38%` (`17/26`)** | `23.08%` (`6/26`) | Template diet lowered EOF first; stricter P0 architectural vetoes during multi-branch waves surfaced latent debt |
| **`Phase 4`**: `role_matrix` + `V3.0` + full `.harness/` guardrails (`12/21` to `12/23`) | `60` | **`1.98`** | **`40.00%` (`24/60`)** | **`5.00%` (`3/60`)** | Mean instances cut **`49.2%`**; per-instance rework flat (`0.193` to `0.202`); EOF run rate down **`86.7%`**, per-instance down **`73.7%`** |
| **Narrow `high` single-shot override** (`12/21`) | `3` | `2.00` | `33.33%` (`1/3`) | `0.00%` (`0/3`) | Isolated single-file read-only doc reviews kept separate from coding stages |

With confounders separated by phase, both curves yield direct causal explanations. First, the rework run rate climbed to `65.38%` in `Phase 3` and dropped **`25.38`** percentage points to `40.00%` in `Phase 4`. Although `Protocol V3.0` trimmed payloads in `Phase 3`, I simultaneously promoted localized patches over systemic architectural defects into red-team P0 vetoes (seven-category triage rules in [From 98.21% Hook Timeouts to 1 ms Read-Only FTS5: Hot-Path Storage and Dual-Kernel Contracts (Sulde v0.1 to v0.12)](/en/posts/sulde-evolution-v01-to-v12/)) during dense multi-branch releases, surfacing latent debt upfront as rework. In `Phase 4`, run-level rework fell sharply while per-instance normalized rework stayed flat: `Phase 3` scored **`17 / 88 = 0.193`** versus `Phase 4` at **`24 / 119 = 0.202`**, ruling out audit relaxation. Strict three-tuple decomposition and short-lived windows cut mean instances per run by **`49.2%`** (from `Phase 2`'s `125 / 32 = 3.91` to `Phase 4`'s `119 / 60 = 1.98`), halving per-run blast radius and lowering joint rework probability.

The streaming disconnect curve demonstrates an even stronger structural gain because its decline holds simultaneously across both run-level and per-instance denominators. At the run level, streaming disconnects dropped **`86.7%`** from the `Phase 2` peak of **`37.50%` (`12 / 32`)** down to **`5.00%` (`3 / 60`)** in `Phase 4`. Removing the scaling artifact of smaller runs confirms that per-instance normalized disconnect rates fell in lockstep by **`73.7%`**, dropping from **`12 / 125 = 0.096`** in `Phase 2` to **`3 / 119 = 0.025`** in `Phase 4`. Simultaneous dual-axis compression rules out any statistical illusion caused by slicing large tickets into smaller ones. Cutting `63.46%` out of `Protocol V3.0` templates, replacing resident prompt bloat with per-repo compile-time injection, isolating workers inside short-lived windows, and serializing small file writes together eliminated long silent transport stalls and raised stream reliability directly.

![Cross-kernel dual-lock protocol in .harness/scripts/gate.py and Phase 1 to Phase 4 empirical telemetry attribution](/images/posts/en/p04-fig3-advisory-lock-and-phase-telemetry-styleC.png)

Closing out this control-plane design requires stating its two physical boundaries plainly. The first boundary stems from local filesystem scope. Atomic lease locks built on `O_CREAT | O_EXCL` and `.reap` two-stage reaping enforce **multi-process mutual exclusion strictly on a single host's local filesystem**; they do not span multi-node clusters and must never run over network filesystems such as NFS mounts that lack strict atomic exclusive creation semantics (my macOS and Windows workstations each run an independent local control plane, delegating cross-machine branch conflicts to remote Git push checks). In addition, lease expiration relies on the local wall clock rather than an external monotonic fencing token. If a lock-holding process pauses across host hibernation or extreme OS scheduling starvation beyond `7200s` and wakes up to resume writing, a narrow theoretical overwrite window persists, so critical-section ledger writes still pair locks with idempotent overwrites or explicit version verification as a safety net.

The second boundary covers verification scope and audit cost efficiency. `Gate 2` reliably catches contract drift, silent fallbacks, and dirty-environment path coupling, yet static diff review never substitutes for production concurrency load testing, long-connection memory leak telemetry, or canary monitoring. Equally, paying dispatch compilation and locked `xhigh` audit overhead makes little sense for a few dozen lines of side-effect-free one-off scripting that finishes inside one session. Once both the single-session sidecar ([From 98.21% Hook Timeouts to 1 ms Read-Only FTS5: Hot-Path Storage and Dual-Kernel Contracts (Sulde v0.1 to v0.12)](/en/posts/sulde-evolution-v01-to-v12/) and [Zero Model Coupling, Sub-2 ms Shadow Telemetry, and 4D Pareto Gates: Steady-State Governance in Sulde v0.13](/en/posts/sulde-evolution-v13-governance/)) and this multi-repo single-writer control plane stabilized, the bottlenecks threatening unattended `24/7` runs shifted to quota-reset thundering herds, non-cache cold-recomputation false alarms, and ultra-long session degradation, examined across the unattended ledger in [After 84.64M Tokens in 25 Minutes: Zero-Token Prechecks, Dual-Axis Sentinels, and Watermark Hot-Swap Ops](/en/posts/bot-anti-burn-deterministic-ops/).
