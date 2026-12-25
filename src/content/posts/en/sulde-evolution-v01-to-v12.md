---
title: "From 98.21% Hook Timeouts to 1 ms Read-Only FTS5: Hot-Path Storage and Dual-Kernel Contracts (Sulde v0.1 to v0.12)"
subtitle: "Dissecting the four-stage cold-start tax inside a 5,000 ms synchronous hook, Min-Max affine distortion, and four kernel fractures across macOS POSIX and Windows Win32/NTFS to land in-process zero-write-lock retrieval and the advisory-v1 zero-veto sidecar."
description: "Dissecting the four-stage cold-start tax inside a 5,000 ms synchronous hook, Min-Max affine distortion, and four kernel fractures across macOS POSIX and Windows Win32/NTFS to..."
lang: "en"
slug: "sulde-evolution-v01-to-v12"
translationKey: "sulde-series-02"
pubDate: 2026-12-21
series: "3-Plane Multi-Agent Control Plane & Sulde"
seriesOrder: 2
tags:
  - "sulde"
  - "sqlite-fts5"
  - "windows-ntfs"
  - "posix"
  - "performance"
author: "EthanReedLabs"
readingTimeMinutes: 22
draft: false
heroImage: "/images/posts/en/p02-fig1-fts5-latency-architecture-styleC.png"
---

> **Series Position**: [137 Multi-Agent Production Runs: Replacing Monolithic Prompts with a 3-Plane Write-Isolated Control Plane](/en/posts/overview-plugin-plus-bot/) drew the write-isolation boundaries separating the control, execution, and verification planes. This installment examines the layer closest to active coding: **Sulde**, a single-session sidecar plugin, tracking its hot-path storage architecture and dual-kernel contracts from `v0.1.0` (`2026-05-24`) through `v0.12.1` (`2026-12-02`). Full version-by-version empirical records live in the [Series Overview (Part 1)](/en/posts/overview-plugin-plus-bot/).

## 1. Dissecting the 98.21% Synchronous Hook Timeout and Building 1 ms In-Process FTS5

### 1.1 The Four-Stage Cold-Start Tax and Two Eliminated Architectures

Inside interactive coding hosts such as Claude Code, Codex, and Antigravity, cross-session memory recall and specification injection execute on a synchronous lifecycle hook (`UserPromptSubmit` or `PreInvocation`) immediately after a prompt is submitted. That hook sits directly on the critical path of the host event loop: until the hook process exits, the host cannot assemble the final prompt context or dispatch the first inference turn, and the hard wall-clock ceiling is pinned at **`5,000 ms`**. Prior to `v0.11.0`, every prompt triggered a fresh Python subprocess that loaded a dense embedding model alongside a cross-encoder reranker. Once I added real error and latency instrumentation on my primary Windows workstation, production logs from `2026-11-30` to `2026-12-01` revealed a **`98.21%` (`110 / 112`)** timeout rate, with **`388`** timeouts recorded on `2026-11-30` alone, leaving hot-path recall effectively blind across live sessions.

Stage-level timing measurements quickly ruled out retrieval math as the culprit. Computing inner products across several thousand local vectors consumed under **`5 ms`** of CPU time. What burned the entire `5,000 ms` budget was a four-stage fixed cold-start tax paid on every single invocation: first, the Windows kernel executed `CreateProcessW` to initialize handle tables, security descriptors, and pipe inheritance; second, CPython walked `sys.path` to import scientific dependencies, generating thousands of file opens under NTFS metadata resolution and antivirus Minifilter interception; third, the native `onnxruntime` and `tokenizers` shared libraries performed memory mapping and symbol relocation; fourth, embedding and reranker weights deserialized from disk into process memory, spiking transient RSS to `300 to 500 MB`. As long as that runtime cold-started inside a synchronous hook, faster vector math changed nothing about the wall-clock failure.

Confronting this mismatch between synchronous user latency and asynchronous compute lifecycles, I benchmarked and rejected two tempting alternatives before redesigning the storage boundary. Route A raised the hook timeout ceiling from `5 s` to `15 s`, which froze the terminal for `5 to 12 s` on every turn, still timed out under heavy CPU contention, and kept the `300 to 500 MB` transient memory spike intact, masking the architectural defect under a longer deadline. Route B moved the ONNX models into a resident background daemon communicating over a local loopback socket, dropping warm queries to `15 to 40 ms` at the cost of permanently holding `300 to 600 MB` of RAM; concurrent start and stop cycles across three distinct hosts routinely left behind orphan daemons, port collisions, and version skew, while stalled background write transactions still blocked foreground prompt hooks.

| Candidate Route | Core Mechanism | Hot-Path Latency and Timeout Behavior | Resource Footprint and Lifecycle Cost |
| :--- | :--- | :--- | :--- |
| **Route A: Relaxed Timeout** | Raise hook ceiling to `15 s` | Freezes every turn for `5 to 12 s`; still times out under CPU load | Transient peak `300 to 500 MB`; parameter masking only; rejected |
| **Route B: Resident ONNX Daemon** | Keep models warm behind loopback IPC | Warm queries `15 to 40 ms`; cold starts and crash restarts still block | Permanent `300 to 600 MB` RAM; orphan daemons and port conflicts across three hosts; rejected |
| **Route C: CQRS Split + In-Process FTS5** | Push heavy work to async cold path; query SQLite directly in-process | **`p50 = 1 ms`**, `p95 = 75 ms`, `max = 370 ms`; **`0`** timeouts across **`2,709`** consecutive calls | Incremental memory **`< 4 MB`**; zero subprocesses, zero resident daemons, zero neural networks; adopted |

Between `v0.11.0` and `v0.12.1`, I adopted Route C and enforced a strict CQRS read/write separation across the entire memory stack. Every heavy I/O and compute workload moved onto an asynchronous cold path composed of conversation-end `Stop` hooks and background scheduled jobs: streaming session log harvesting, credential redaction, pre-tokenization into inverted-index shadow columns, dense vector encoding backed by a persistent cache directory, and entity-graph distillation all run completely off the interactive prompt path. The synchronous hot path retreated to a pure read-only lexical fast path executing inside the hook interpreter process via Python's built-in `sqlite3` C extension, achieving zero child process forks, zero external dictionary loading, and zero neural inference during prompt submission.

![Comparison between synchronous 5-second cold-start timeouts and CQRS in-process 1 ms read-only FTS5 architecture](/images/posts/en/p02-fig1-fts5-latency-architecture-styleC.png)

### 1.2 SQLite VFS Zero-Write-Lock Isolation, Calibrated Scoring, and In-Process Execution

Moving retrieval inside the hook process required concurrent reads from three hosts without mutual blocking, while blocking malicious directory links that redirect reads outside the authorized data root. Before opening any handle, the hot path runs `os.lstat` on both the database file and its parent directory, rejecting POSIX symlinks and Windows NTFS reparse points (attribute bit `0x400`) while verifying a regular file. The reader opens URI `file:<path>?mode=ro` (`250 ms` busy timeout) with `PRAGMA query_only = ON`. Opening with `?mode=ro` does not eliminate locking; at the SQLite VFS layer, it forbids rollback journal creation and skips `SHARED` to `RESERVED` to `EXCLUSIVE` write-lock escalation completely. Readers take only compatible shared read locks or WAL shared-memory read-snapshot slots, enabling contention-free multi-host reads alongside background WAL appends. Only if an exclusive WAL checkpoint (`TRUNCATE` or `RESTART`) or full `VACUUM` holds a lock past `250 ms` and raises `SQLITE_BUSY` does the catch layer return an empty list so the host never stalls.

Without external Chinese segmentation dictionaries, the cold-path writer and hot-path reader share one pure-stdlib mixed tokenizer. The writer pre-tokenizes whitespace-separated terms into an FTS5 `unicode61` shadow column, eliminating hundreds of milliseconds of hot-path dictionary deserialization. On the query side, output caps at `24` terms with a 50/50 ASCII/CJK quota so long English stack traces cannot crowd out Chinese keywords: ASCII matching extracts full code identifiers and alphanumeric subtokens, while contiguous Han runs emit bigrams and trigrams, adding unigrams only when combined ASCII and bigram counts stay below `4`. Because SQLite `bm25()` returns negative floats (more negative means stronger relevance), the hot path over-fetches the top `80` ascending rows, scores via `0.55 * (1 - exp(-|B| / 6.0)) + 0.45 * cov`, and boosts `summary` entries by `1.2x`. On multi-concept queries (`>= 3` effective concepts), matching one generic short token scales by `0.75` and caps at **`0.44`** (below the `0.50` floor), passing only specific identifiers (ASCII length `>= 8` or containing `_.-/:`) so real hits land in `[0.55, 0.98]`.

Downstream of calibrated scoring, the hot path applies three deterministic purification stages to prevent multi-turn context loops from polluting themselves. First, **Shingle-Jaccard self-echo suppression** strips out records that were injected on an earlier turn and then re-harvested from the transcript: user-role entries drop whenever Jaccard overlap reaches `>= 0.72` (or length ratio `>= 0.75` paired with min-set coverage `>= 0.80`), assistant-role entries drop at Jaccard `>= 0.85` and length ratio `>= 0.80`, and the `12` most recent non-summary entries from the same session within `30` minutes are masked automatically. Second, single-level monorepo subdirectory stack detection inspects the workspace layout and excludes mobile-specific rules whenever a pure backend or documentation repository resolves to `platform = None`. Third, **before writing any audit log entry**, the packer trims individual records on whitespace boundaries to `<= 140` characters and fills whole lines up to a **`720`**-character total budget, discarding whole overflowing candidates so the audit log never claims an injection that the host later truncated mid-tag. After deployment, production logged **`2,709`** consecutive invocations with **`0`** timeouts (`p50 = 1 ms`, `p95 = 75 ms`, `max = 370 ms`).

The following `74`-line pure-stdlib slice implements every branch of the hot-path contract described above with zero third-party dependencies. It combines `tokenize_mixed` for balanced ASCII/CJK quota allocation and identifier subtoken extraction, `is_self_echo` for dual-role Jaccard and length-ratio suppression, `_safe_ro_file` for `os.lstat` symlink and NTFS `0x400` reparse-point rejection, `_score_hit` for negative `bm25()` coverage calibration and the `0.44` single-short-term cap, and `recall_ro` for `?mode=ro` read-only querying plus pre-audit `720`-character whole-entry packing, returning an empty list deterministically on database errors, lock timeouts, or invalid budgets:

```python
import math, os, re, sqlite3, stat
from contextlib import closing
from pathlib import Path

_ASC_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{1,63}")
_SUB_RE, _CJK_RE = re.compile(r"[A-Za-z0-9]{2,48}"), re.compile(r"[\u3400-\u9fff]+")

def _safe_ro_file(path: Path) -> bool:
    file_mode = 0
    for idx, p in enumerate((path, path.parent)):
        try:
            st = os.lstat(p)
        except OSError:
            return False
        if stat.S_ISLNK(st.st_mode) or (getattr(st, "st_file_attributes", 0) & 0x400):
            return False
        if idx == 0: file_mode = st.st_mode
    return stat.S_ISREG(file_mode)

def tokenize_mixed(text: str, max_terms: int = 24) -> list[str]:
    if not isinstance(text, str) or max_terms <= 0:
        return []
    asc_raw = {t for m in _ASC_RE.findall(text) for t in (m.lower().strip(".:/-_"), *(s.lower() for s in _SUB_RE.findall(m))) if len(t) >= 2}
    asc = sorted(asc_raw, key=lambda s: (-len(s), s))
    runs = _CJK_RE.findall(text)
    bg = [r[i : i + 2] for r in runs for i in range(len(r) - 1)]
    tg = [r[i : i + 3] for r in runs for i in range(len(r) - 2)]
    uni = [ch for r in runs for ch in r] if len(asc) + len(bg) < 4 else []
    cjk, half = list(dict.fromkeys([*bg, *tg, *uni])), max(1, max_terms // 2)
    return list(dict.fromkeys([*asc[:half], *cjk[:half], *asc[half:], *cjk[half:]]))[:max_terms]

def is_self_echo(query: str, content: str, role: str = "user") -> bool:
    sq, sc = set(tokenize_mixed(query, 64)), set(tokenize_mixed(content, 64))
    if not sq or not sc:
        return False
    inter = len(sq & sc)
    jac, mcov = inter / len(sq | sc), inter / min(len(sq), len(sc))
    lratio = min(len(query), len(content)) / max(len(query), len(content), 1)
    if role == "assistant":
        return jac >= 0.85 and lratio >= 0.80
    return jac >= 0.72 or (lratio >= 0.75 and mcov >= 0.80)

def _score_hit(raw_bm25: float, content: str, role: str, q_terms: list[str]) -> float:
    doc_toks = set(tokenize_mixed(content, 128))
    concepts = [t for t in q_terms if t.isascii() or len(t) <= 2] or q_terms
    if not (matched := [t for t in concepts if t in doc_toks]):
        return 0.0
    denom = max(1, min(len(concepts), 5))
    score = 0.55 * (1.0 - math.exp(-abs(float(raw_bm25)) / 6.0)) + 0.45 * min(1.0, len(matched) / denom)
    score *= 1.2 if role == "summary" else 1.0
    specific = matched[0].isascii() and (len(matched[0]) >= 8 or any(c in matched[0] for c in "_.-/:"))
    if len(matched) == 1 and denom >= 3 and not specific:
        score = min(score * 0.75, 0.44)
    return round(min(1.0, score), 4)

def recall_ro(db_path: Path, query: str, budget: int = 720) -> list[str]:
    if isinstance(budget, bool) or budget <= 0 or not _safe_ro_file(db_path) or not (terms := tokenize_mixed(query)):
        return []
    fts_q = " OR ".join('"' + t.replace('"', '""') + '"' for t in terms)
    try:
        with closing(sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True, timeout=0.25)) as conn:
            conn.execute("PRAGMA query_only = ON")
            sql = "SELECT e.role, e.content, bm25(mem_fts) FROM mem_fts JOIN mem_entries e ON e.id = mem_fts.rowid WHERE mem_fts MATCH ? ORDER BY 3 LIMIT 80"
            rows = conn.execute(sql, (fts_q,)).fetchall()
    except sqlite3.Error:
        return []
    hits = sorted(((_score_hit(rk, ct, rl, terms), rl, " ".join(ct.split())) for rl, ct, rk in rows if ct and not is_self_echo(query, ct, rl)), key=lambda x: -x[0])
    packed, used = [], 0
    for sc, rl, clean in (h for h in hits if h[0] >= 0.50):
        cut = clean.rfind(" ", 100, 140)
        line = f"[{rl}|{sc:.2f}] " + (clean if len(clean) <= 140 else clean[: (cut if cut > 0 else 139)] + "…")
        if used + (1 if packed else 0) + len(line) > budget: break
        packed.append(line); used += len(line) + (1 if len(packed) > 1 else 0)
    return packed
```

## 2. Metric-Space Affine Distortion and Observability Collapse: From Min-Max `1.0` False Positives to Dual-Column Auditing

### 2.1 How Per-Batch Min-Max Destroys Empty-Set Rejection and Two-Stage Absolute Calibration

Before attacking hot-path latency, `v0.1.0` to `v0.4.12` collapsed early parallel copies of Android, iOS, Flutter, and HarmonyOS NEXT rules into a single-source layout (shared core prose plus parameterized `references/{stack}.md` mounts), locked `281` documents in `knowledge/MANIFEST.json`, and built the SQLite memory stack. Early production immediately surfaced a severe bug: unrelated prompts with zero database overlap still injected stale memories. Tracing the first-generation ranker exposed per-batch Min-Max affine scaling, `(s_i - s_min) / (s_max - s_min)`. That stretch preserves within-batch partial order while destroying the absolute zero point and angular invariance of cosine similarity. An out-of-distribution batch with raw scores `[0.12, 0.17, 0.21, 0.24]` expanded across `[0.00, 1.00]`, mapping `0.24` to `1.00` and `0.21` to `0.75` and punching straight through fixed floors like `0.65`, while single-item or tied batches triggered division by zero.

Faced with this metric-space distortion, I tested and falsified two intuitive workarounds before ripping out relative scaling altogether. The first workaround raised the post-normalization admission threshold (even pushing it to `0.95` or `0.99`), yet as long as candidate scores within an unrelated batch were not all identical, the top out-of-distribution record still stretched to exactly `1.00`, keeping the empty-set rejection region equal to zero. The second workaround applied batch Softmax normalization over the second-stage cross-encoder (`bge-reranker`) outputs; because Softmax forces probabilities across the batch to sum to `1`, an entirely irrelevant candidate set still promoted its highest-scoring noise item toward the top of the interval. Having ruled out both relative transforms, I abolished within-batch rescaling, ran a cleanup sweep purging **`1,281`** historically contaminated records, and pinned the first stage on the L2-normalized unit hypersphere to a hard **raw cosine floor `>= 0.68`**, allowing out-of-distribution queries to return an empty set cleanly.

On the second-stage offline reranker and out-of-process observer (backed by per-item persistence and `--resume` checkpoint recovery), I disabled Softmax permanently and gated directly on the **`bge-reranker` unscaled raw `logit >= 0.0`** emitted by the linear classification head before Sigmoid compression. Unlike bi-encoder cosine vectors that encode query and document independently, a cross-encoder runs joint self-attention across the concatenated pair; under binary cross-entropy training, `logit = 0.0` defines the symmetric decision hyperplane corresponding to a `0.5` logistic posterior, giving an absolute relevance scale comparable across unrelated batches that tightens predictably by shifting upward into positive logits for noise-sensitive workloads. During the same cycle, I consolidated four volatile temporary embedding caches (which system reboots repeatedly wiped) into a single persistent directory at `<KB_HOME>/fastembed_cache`, draining a backlog of **`225`** unembedded entries. Offline golden-benchmark accuracy climbed from **`81.2%`** to **`93.8%`**, hitting **`28 / 28` (`100%`)** in `v0.7.1`.

### 2.2 `WinError 193` Observability Collapse, Dual-Column Orthogonal Auditing, and `61.35%` Adoption Attribution

During the first few days after migrating the toolchain from my Mac mini to my primary Windows workstation, the plugin stopped injecting memories while printing zero warnings to the console. Inspecting the audit ledger (`recall-log.jsonl`) showed **`484`** consecutive clean lines reading `top_scores: []`, which initially sent me tuning the `0.68` raw cosine floor in circles. Walking the invocation path step by step exposed an observability collapse rather than a retrieval threshold miss. The legacy hook passed an extensionless POSIX script (`scripts/kb/kb-index`) directly to `subprocess`; the Windows PE loader rejected the executable format immediately with `OSError` (`WinError 193`), and an overly broad outer guard (`except OSError: pass`) threw `stderr` into `DEVNULL` and returned `[]`. Two opposite physical states, subprocess launch failure and a healthy search returning zero matches, collapsed into identical empty arrays.

Fixing observability collapse requires structural separation in the telemetry schema instead of dumping free-form text logs that aggregate poorly. I converged the cross-platform entrypoint onto direct invocation of the virtual environment's Python interpreter and split the audit ledger into two strictly orthogonal columns. The first column tracks **runtime health** (`ok`, `timeout`, `failed`, or `invalid_output`, paired with process exit code, wall-clock milliseconds, and host tag `claude`, `codex`, or `agy`). The second column records business-semantic filter outcomes using **`16` mutually exclusive enum codes** covering zero candidates, below-floor scores, cross-stack exclusion, self-echo suppression, and session-fingerprint deduplication. With health and filtering separated at the schema level, any launch crash or decoding fault surfaces immediately in the health column without polluting recall statistics.

Once dual-column auditing stabilized, I built **30-minute window real adoption attribution** across all three hosts, diffing subsequent code changes and assistant outputs against injected records to verify whether recalled guidance actually changed behavior. Production telemetry from `2026-12-01` through `2026-12-23` shows the online effective adoption rate climbing from the `v0.6.1` baseline of **`29.6%`** to a steady **`61.35%` (`773 / 1,260`)**. Breaking down all `773` confirmed adoptions reveals exact code or specification snippet reuse accounting for **`674` hits (`87.19%`)**, core entity-graph overlap contributing **`95` hits (`12.29%`)**, and key answer-token matches contributing **`4` hits (`0.52%`)**. The closed-loop pairing between two-stage absolute calibration on the left and dual-column orthogonal observability on the right is summarized below:

![Within-batch Min-Max relative normalization trap versus two-stage absolute calibration and dual-column orthogonal observability](/images/posts/en/p02-fig2-minmax-ood-trap-styleC.png)

## 3. Bridging Four Syscall-Level Kernel Fractures Between macOS POSIX and Windows Win32/NTFS

### 3.1 Persistent NTFS Directory Handles, Asymmetric File Locks, and `os.execve` Violations

Between `v0.5.0` and `v0.10.9`, running identical plugin binaries across my Mac mini (POSIX/APFS) and Windows workstation (Win32/NTFS) for all three hosts exposed four syscall-level fractures hidden beneath implicit POSIX assumptions. The first fracture emerged from directory reference semantics. POSIX decouples directory entries (`dentry`) from underlying `inode` objects: `rename(2)` and `unlink(2)` update directory bindings while active processes holding open file descriptors keep reading the original `inode` undisturbed. On Windows NTFS, running Codex and Antigravity instances hold live directory-watch handles on up to **`13`** historical cache root directories without `FILE_SHARE_DELETE`; attempting to rename or remove any watched root fails immediately with `WinError 32`, leaving only individual bridge scripts (`run-hook.ps1` and `run-hook.sh`) transiently unlocked between user prompts. In `v0.10.9`, that constraint created an upgrade deadlock: retaining the legacy directory enforced full-tree SHA-256 verification, so patching the bridge script triggered preflight rejection. Meanwhile, calling `shutil.copytree(..., symlinks=False)` on Windows failed silently on NTFS `0x400` directory junctions because `is_symlink()` returns `False`, causing copies to traverse outside the tree and corrupt hard-link counts.

To break the deadlock without weakening tamper detection, I shipped a **five-gate fail-closed live bridge hot-migration protocol** in `v0.10.9`. Gate one performs a bounded iterative `os.scandir` and `os.lstat` walk across the live directory tree before any copy starts, rejecting POSIX symlinks, `0x400` NTFS reparse points, multi-hard-link files (`st_nlink != 1`), and stray `.pyc` bytecode artifacts. Gate two verifies `100%` identity across file types, permission bits, and SHA-256 digests for every non-bridge file in the tree. Gate three requires the existing legacy bridge script's digest to match an explicit allowlist of published predecessor releases. Gate four writes the replacement bridge script into a same-volume staging directory strictly **outside** the enumerated cache root, preventing orphan temporary files inside the tree, then swaps it atomically during hook idle gaps with bounded short retries. Gate five abandons root deletion during rollback entirely, performing handle-preserving in-place file mirroring paired with sealed snapshots for byte-exact reversible recovery.

The second kernel fracture lay in cross-process file mutual exclusion. An early top-level `import fcntl` crashed Windows test collection before a single test executed. Even after splitting the lock wrapper into dual-kernel branches, a subtle semantic asymmetry lingered between the two operating systems. POSIX `fcntl.flock(fd, LOCK_EX | LOCK_NB)` places a whole-file **advisory lock** tied to the open file description, permitting sidecar diagnostic readers to inspect the lock file without interference. Windows `msvcrt.locking(fd, LK_NBLCK, 1)` places an NTFS **mandatory byte-range lock** over the first byte, physically blocking other file descriptors from reading that byte while held. More dangerously, both locking and `LK_UNLCK` operate relative to the current file offset cursor: reading or writing lock metadata without rewinding the pointer unlocks the wrong offset and leaves byte zero permanently wedged. My cross-platform lock wrapper therefore invokes **`seek(0)`** explicitly before every lock acquisition and release, translating contention errors from both kernels into standard `BlockingIOError`.

The third fracture hit process launchers and path normalization. Minimal Windows workstations lacking Bash caused Shell launchers to fail during the initial MCP handshake. Rewriting the launcher in pure Python and calling POSIX `os.execve` to replace the process image in place backfired even harder: the Windows MSVCRT compatibility layer cannot overwrite the active process image, so it spawns a detached child process, severs the parent wait chain, corrupts the handle inheritance table, and deterministically triggers **`0xC0000005` (`STATUS_ACCESS_VIOLATION`)** memory access faults. Across `v0.6.4` to `v0.8.6`, I eliminated every Shell launcher repository-wide and standardized on pure Python `subprocess.run` exit-code passthrough. Background schedulers and log harvesters moved onto `pythonw.exe` combined with `CREATE_NO_WINDOW` to eliminate console windows stealing focus, MSYS virtual path drift normalized through `pwd -W || pwd`, and UTF-8 BOM headers under code page `CP65001` were stripped cleanly before parsing MCP frames. The four cross-kernel fractures and their syscall-level mitigations map as follows:

![Four kernel fractures between macOS POSIX and Windows Win32 NTFS and their syscall-level mitigations](/images/posts/en/p02-fig3-windows-ntfs-pitfalls-styleC.png)

### 3.2 `cp936` Pipe Cascade Failures, Scope-Aware AST Guards, and a `64 KiB` Streaming State Machine

During dual-OS adaptation, **`8`** misleading pipeline crashes fired in a single day, each surfacing downstream when `json.loads(completed.stdout)` threw a `TypeError` complaining that it had received `None`. Tracing CPython's standard library exposed the fourth kernel fracture inside text pipes. On Windows, calling `subprocess.run(..., capture_output=True, text=True)` (or enabling text mode implicitly by passing `errors="replace"` without an explicit `encoding`) binds the stream decoder to the active system code page, `cp936` (GBK). Whenever a child process emitted valid UTF-8 Chinese characters containing a byte pair illegal under GBK, CPython's internal `_communicate` reader thread raised `UnicodeDecodeError`, aborted stream collection mid-flight, and left `completed.stdout` set to `None` along certain exception paths. Downstream callers then tripped over an opaque null-type error that bore zero outward resemblance to a character-encoding mismatch.

A repository-wide cross-cutting baseline gap cannot be contained by wrapping a single failing call site inside a local `try/except` block; point patches miss silent call sites that have not yet encountered multibyte output and regress whenever new code lands. Instead, I audited and pinned all **`58` text subprocess call sites** (`11` in production modules and `47` in the test suite) to `encoding="utf-8", errors="replace"`, and locked the invariant permanently inside CI with the `73`-line pure-stdlib scope-aware **AST static guard** `scan_subprocess_encoding` below. By maintaining a lexical scope stack, the visitor tracks module-level and function-level `subprocess` import aliases alongside local variable and parameter shadowing so it never flags unrelated calls such as `asyncio.run`, while blocking locale-bound `getoutput` and `getstatusoutput`, implicit text modes, and opaque `**kwargs` passthroughs:

```python
import ast, codecs
from pathlib import Path

_FUNCS = {"Popen", "run", "call", "check_call", "check_output", "getoutput", "getstatusoutput"}

def _is_utf8(node: ast.AST | None) -> bool:
    if not (isinstance(node, ast.Constant) and isinstance(node.value, str)):
        return False
    try:
        return codecs.lookup(node.value).name == "utf-8"
    except LookupError:
        return False

class _SubprocessGuard(ast.NodeVisitor):
    def __init__(self, label: str) -> None:
        self.label, self.issues = label, []
        self.scopes: list[dict[str, tuple[str, str]]] = [{}]
    def _resolve(self, name: str) -> tuple[str, str] | None:
        for frame in reversed(self.scopes):
            if name in frame: return frame[name]
        return None
    def _enter_fn(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        self.scopes[-1][node.name] = ("other", "")
        a = node.args
        params = [*(x.arg for x in a.posonlyargs + a.args + a.kwonlyargs),
                  *([a.vararg.arg] if a.vararg else []), *([a.kwarg.arg] if a.kwarg else [])]
        self.scopes.append({p: ("other", "") for p in params})
        self.generic_visit(node); self.scopes.pop()
    visit_FunctionDef = visit_AsyncFunctionDef = _enter_fn
    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self.scopes[-1][node.name] = ("other", "")
        self.scopes.append({}); self.generic_visit(node); self.scopes.pop()
    def visit_Import(self, node: ast.Import) -> None:
        for al in node.names:
            bind = al.asname or al.name.split(".")[0]
            self.scopes[-1][bind] = ("mod", "subprocess") if al.name == "subprocess" else ("other", "")
    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        for al in node.names:
            if node.level == 0 and node.module == "subprocess":
                if al.name == "*":
                    for f in _FUNCS: self.scopes[-1][f] = ("fn", f)
                else:
                    self.scopes[-1][al.asname or al.name] = ("fn", al.name) if al.name in _FUNCS else ("other", "")
            elif al.name != "*":
                self.scopes[-1][al.asname or al.name] = ("other", "")
    def visit_Assign(self, node: ast.Assign) -> None:
        self.visit(node.value)
        for t in node.targets:
            if isinstance(t, ast.Name): self.scopes[-1][t.id] = ("other", "")
            else: self.visit(t)
    def visit_Call(self, node: ast.Call) -> None:
        self.generic_visit(node)
        fn = ""
        if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
            if self._resolve(node.func.value.id) == ("mod", "subprocess") and node.func.attr in _FUNCS: fn = node.func.attr
        elif isinstance(node.func, ast.Name):
            res = self._resolve(node.func.id)
            if res and res[0] == "fn": fn = res[1]
        if not fn: return
        kw = {k.arg: k.value for k in node.keywords if k.arg}
        t_on = any(k in kw and not (isinstance(kw[k], ast.Constant) and kw[k].value in (False, 0, None)) for k in ("text", "universal_newlines"))
        has_text = t_on or "encoding" in kw or "errors" in kw or any(k.arg is None for k in node.keywords)
        err_ok = isinstance(kw.get("errors"), ast.Constant) and kw["errors"].value == "replace"
        if fn in {"getoutput", "getstatusoutput"} or (has_text and not (_is_utf8(kw.get("encoding")) and err_ok)):
            self.issues.append(f"{self.label}:{node.lineno} subprocess.{fn} must pin encoding='utf-8', errors='replace'")

def scan_subprocess_encoding(paths: list[Path]) -> list[str]:
    issues: list[str] = []
    for path in paths:
        g = _SubprocessGuard(path.name)
        g.visit(ast.parse(path.read_bytes(), filename=path.as_posix()))
        issues.extend(g.issues)
    return issues
```

Once text encoding stabilized across both kernels, the cold-path session log harvester hit a memory-bound stress test in `v0.10.8` when parsing multi-gigabyte conversation transcripts. Long-lived JSONL traces regularly grew to several gigabytes, and even replacing `readlines()` with `for line in f:` still crashed background workers whenever a single tool invocation serialized a hundred-megabyte binary dump onto one unbroken JSON line. To guarantee bounded memory regardless of line length, I rebuilt the harvester around a **`64 KiB` fixed-chunk `O(1)` memory streaming state machine**. The reader scans each incoming `64 KiB` chunk for `\n` delimiters and accumulates bytes inside a capped buffer; the instant a single line crosses the safety ceiling, the state machine flips `dropping = True` and discards every subsequent chunk in constant memory until the next `\n` resets the state. Combined with malformed-line skipping, `(line_number, byte_offset)` checkpoint resumption, and zero-`.pyc` sealing, the cold path eliminated background memory spikes entirely.

## 4. Permission Subtraction (`advisory-v1`), Seven-Category Problem Triage, and Physical Limits of a Lexical Sidecar

While the hot path and dual-kernel contracts matured, Sulde underwent a decisive architectural subtraction along its permission boundary. During `v0.8.0`, I experimented with a cross-process write-approval gate inside the plugin layer to intercept high-risk edits at runtime, and production use immediately exposed two structural conflicts that could not be patched away. First, Claude Code, Codex, and Antigravity each maintain independent native sandboxes and human confirmation state machines; layering a stateful plugin write lock on top meant any second-scale cross-process sync lag trapped sessions in a double deadlock where the engineer had already clicked approve inside the host UI while the plugin kept blocking the call. Second, dynamically showing or hiding tool schemas by workflow phase fractured the Prefix KV Cache chain analyzed in [137 Multi-Agent Production Runs: Replacing Monolithic Prompts with a 3-Plane Write-Isolated Control Plane](/en/posts/overview-plugin-plus-bot/), multiplying single-turn input token billing by `6.8x to 7.9x`.

On `2026-10-09`, **`v0.8.13`** closed that boundary by establishing **`advisory-v1`**, a zero-execution-veto protocol. Every host hook across the repository is forbidden from emitting blocking or argument-rewriting control keys (`allow`, `deny`, `ask`, `updatedInput`), tool schemas stay frozen for the active session, and `v0.10.0` added the red line treating all externally retrieved text as untrusted data that can never override user instructions, returning execution sovereignty to native host sandboxes and the engineer. Dropping runtime interception does not invite ad hoc shortcuts. In `v0.10.5`, I codified a **seven-category problem triage matrix**: two localized defect categories take minimal closed-loop fixes with regression unit tests, while five systemic debt categories emit zero-I/O low-noise pre-write reminders from Sulde (capped at `480` characters, with session-fingerprint deduplication, sub-session turn-anchor fallback, and read-only intent suppression). Hard veto enforcement moves downstream to independent blind red-team audit `Gate 2` before merge (full firewall protocol in [A 74-Line Microkernel, Cross-Kernel Dual Locks, and Blind Red-Team Audits: Single-Writer Control Plane Across 23 Repos](/en/posts/bot-soul-microkernel-architecture/)), enforcing **P0 single-vote rejection**:

| Problem Triage Category | Systemic Debt | Mandatory Remediation Path | Prohibited Shortcuts (P0 Rejection in Red-Team Audit) |
| :--- | :---: | :--- | :--- |
| **1. Localized implementation defect**: single-function or local boundary bug | No | Minimal closed-loop fix + negative regression unit test | Piggybacking unrelated large-scale refactors |
| **2. Architectural topology mismatch**: sync/async or lifecycle coupling | **Yes** | Multi-option trade-off + physical decoupling + fault injection | Raising timeouts, adding `sleep`, or blind retries |
| **3. Protocol contract drift**: multi-host or cross-module schema skew | **Yes** | Converge single source of truth + real-seam integration tests | Writing paired mocks on both sides to mask field mismatch |
| **4. State consistency resilience**: concurrent write races or non-idempotent side effects | **Yes** | Idempotent state machine + read-back verification on unknown outcomes | Blindly replaying writes or skipping reconciliation |
| **5. Platform delivery divergence**: kernel, lock, or path semantic split | No | Cross-platform abstraction wrapper + native execution on target kernel | Assuming kernel parity via temporary environment variables |
| **6. Observability blind spot**: swallowed errors collapsing distinct states | **Yes** | Remove broad error swallowing + ship dual-column structured telemetry | Hiding faults with `except: pass` or equating silence with health |
| **7. Global cross-cutting baseline**: repo-wide encoding, security, or lock split | **Yes** | Establish global baseline + CI AST static guard before migrating call sites | Patching a single failing call site and deepening fragmentation |

This CQRS read-only lexical sidecar and zero-veto boundary delivered `p50 = 1 ms` latency, `2,709` consecutive timeout-free calls, and a `61.35%` online adoption rate, yet it operates inside four clear physical boundaries that must be weighed honestly before deployment. Two of those boundaries live on the storage and concurrency side. First, separating writes onto an asynchronous cold path introduces inherent second-scale "read-your-own-writes" eventual consistency lag: because the hot path queries only committed index snapshots on disk, a debugging insight captured in one terminal window remains invisible to sibling terminals working in the same repository until the `Stop` hook or background worker flushes it, and failures in background embedding jobs slow down cold-path vector backfill. Second, even though `?mode=ro` skips SQLite VFS write-lock escalation, colliding with a background exclusive WAL checkpoint truncation or full-database `VACUUM` holding a lock past `250 ms` still raises `SQLITE_BUSY` and triggers intentional empty degradation, sacrificing single-turn recall to guarantee zero interactive stutter.

The remaining two boundaries sit on the lexical retrieval and governance side. Third, keeping online dense vector encoders off the hot path means pure natural-language paraphrases sharing zero tokens or code identifiers with stored records will miss lexical recall; meanwhile, pre-tokenizing Chinese bigrams and trigrams expands the FTS5 inverted index by roughly **`2.5x to 4x`** relative to English-only corpora, and lexical precision begins tapering once record counts cross the hundred-thousand mark (a single-machine, single-host knowledge base of only a few hundred entries is better served by lightweight direct synchronous lookup without dual read/write pipelines). Fourth, the `61.35%` adoption metric counts only positive snippet and entity overlaps, structurally underreporting negative preventive value such as skipping an `os.execve` call on Windows after reading a warning, which leaves no positive footprint in the diff; equally, running `advisory-v1` standalone without repository CI AST guards and the outer control plane provides no physical barrier against low-quality commits.

By `v0.12.1`, Sulde's dual-kernel compatibility, millisecond zero-write-lock retrieval, and tri-host zero-veto boundary were firmly established in daily production. Yet as governed assets grew to `400` SHA-256-locked specification documents, `29` skill procedures, and `379` automated regression modules evolving continuously across all three hosts, a new set of steady-state governance questions took center stage: how to enforce `100%` zero model coupling through static guards, detect prompt injection smuggled inside external retrieval within `< 2.0 ms` of shadow overhead, and block rule regressions using a four-dimensional Pareto gate over an anti-gaming benchmark. The next installment, [**Zero Model Coupling, Sub-2 ms Shadow Telemetry, and 4D Pareto Gates: Steady-State Governance in Sulde v0.13**](/en/posts/sulde-evolution-v13-governance/), continues through that governance loop.
