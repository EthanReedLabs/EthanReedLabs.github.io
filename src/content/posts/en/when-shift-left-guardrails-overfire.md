---
title: "When Shift-Left Guardrails Overfire: How Heterogeneous Blind Review Killed a Rewrite Lexer and Converged on Six Hard Boundaries"
subtitle: "Why a cross-repo, real-time shift-left comment-stripping proposal was dismantled before a single line of code was written, and how I converged comment governance onto six frozen control-plane boundaries, a hunk-counted diff state machine, and compiler-AST-verified offline Python cleanup."
description: "Why a cross-repo, real-time shift-left comment-stripping proposal was dismantled before a single line of code was written, and how I converged comment governance onto six..."
lang: "en"
slug: "when-shift-left-guardrails-overfire"
translationKey: "sulde-series-08"
pubDate: 2026-12-28
series: "3-Plane Multi-Agent Control Plane & Sulde"
seriesOrder: 8
tags:
  - "shift-left"
  - "blind-review"
  - "comment-guard"
  - "ast-verification"
  - "control-plane"
author: "EthanReedLabs"
readingTimeMinutes: 21
draft: false
heroImage: "/images/posts/p08-fig1-shift-left-overfire-and-tautology-styleC.png"
---

> **Public Abstraction and Empirical Baseline**: Following the redaction contract across this series, I map my private local control-plane directory to `.harness/` and anonymize the three production repositories involved as Base A (single-writer control-plane source repo), Base B (tri-host sidecar plugin repo), and Base C (standalone Rust sandbox harness repo). Every metric, counterexample, and red-team closure below comes directly from two independent zero-history audited artifacts produced on `2026-12-28` (UTC+8): a seven-dimension chief-architect blind review (`D1` through `D7`) and the scoped Base A control-plane pilot (`8` files, `+2,886/-13`, `253/253` unit tests, `13/13` control-plane domains, `<= 29 ms` incremental pre-audit, and `4` rounds of red-team hardening). The preceding four-layer denoised ledger and `49 ms` shift-left pre-audit gate are covered in [Part 7 (Four-Layer Denoised FinOps Ledgers, a 49 ms Shift-Left Gate, and Event-Bus Circuit Breakers)](/en/posts/finops-quality-ledger-and-shift-left-gates/).

---

## 1. An Instinctive Shift-Left Overreach: Why a Three-End Real-Time Stripper Died Before Line One

Once a deterministic shift-left pre-audit gate begins catching mechanical regressions in milliseconds, engineering momentum nudges toward pushing every new constraint even further left, right onto the tool-write hot path. Around `2026-12-28`, a concrete operational annoyance turned that reflex into a full architectural draft. Immediately after finishing an engineering task that explicitly asked for branch-level architecture comments, I reviewed incremental diffs across unrelated routine tasks and noticed frontier models carrying the same commenting habit into ordinary commits. Zero-information step narration such as `# Step 1: Parse input` and `// Updated logic per request`, alongside multi-line blocks of commented-out legacy code, kept sneaking into dense production modules. Those redundant lines burned context tokens across every subsequent `read_file` call and quickly decayed into stale anchors that misled downstream agents after refactors.

Following the familiar heuristic of shifting checks as early as possible while never paying an LLM a second round to delete its own comments by hand, I drafted an ambitious "one-core, three-end" shift-left proposal. The draft proposed maintaining a handwritten eight-language lexer core synchronized across Python and Rust and deploying it simultaneously across all three repositories. In Base A, the control plane would block newly added comments globally by default. In Base B, the sidecar plugin would run a natural-language `comment_intent` classifier inside `UserPromptSubmit` and `PreInvocation` hooks and silently strip unauthorized comments during `PostToolUse` the moment bytes hit disk. In Base C, the standalone Rust runner would enforce Pre-Write silent stripping inside its tool broker and inside `TrustedGitBroker` commits. To justify rewriting production source bytes automatically, the initial draft leaned on a superficially clean safety claim: if the same lexer produced a `100%` identical non-comment token stream before and after stripping, logic drift would be guaranteed to equal `0`.

Before writing a single line of implementation code, I forced a pre-mortem through heterogeneous red-team confrontation. Setting my own draft aside, I dispatched a zero-history independent chief architect (`gemini-4-carbon-high`) with nothing more than the proposal summary and read-only access to the three live repositories, asking for a full seven-dimension audit spanning existing capability overlap (`D1`), genuine engineering upside (`D2`), lexer-identity counterexamples (`D3`), shift-left runtime friction (`D4`), system conflict and maintenance tax (`D5`), orthogonal alternatives (`D6`), and independent per-repository verdicts (`D7`). That single read-only audit prevented weeks of compounding architectural rework. Instead of issuing a vague approval or blanket rejection, the reviewer cited live source line numbers across all three codebases and returned three sharply differentiated verdicts.

| Target Repository | Independent Blind Verdict | Concrete Source-Backed Conflicts and Architectural Basis |
| :--- | :---: | :--- |
| **Base A (Control-Plane Source Repo)** | **`SCOPE-DOWN`** | Keep an explicit dispatch contract switch (zero NLP guessing), end-of-task read-only diff checks, and compiler-AST-verified offline Python cleanup; reject multi-language rewrite lexers and blanket bans on high-value docs and fallback comments |
| **Base B (Tri-Host Sidecar Plugin Repo)** | **`REJECT`** | Violates the `advisory-v1` non-blocking constitution; breaks across asymmetric host protocols; triggers severe Context-Disk Desync on silent rewrites; blows past the `1.5 ms` Pareto latency budget (`25-120 ms` per `git diff`) and collides head-on with `anti_slop` exception rationales |
| **Base C (Standalone Rust Harness Repo)** | **`DEFER`** (Pre-Write & `TrustedGitBroker` rewrites permanently **`REJECT`**) | Milestone stands at `M1-A` before `M1-B` `HarnessToolBroker` exists; mutating source inside `TrustedGitBroker` taints the minimal security TCB and creates untested dirty commits; dual-stack Python and Rust eight-language lexers carry unsustainable drift tax |

The real value of that blind audit lay in cleanly separating the proposal's sound engineering premises from its overfitted enforcement mechanics. Two core observations in the draft stood up under scrutiny: AI narration slop and commented-out dead code genuinely degrade dense repositories and waste context across multi-turn sessions, and dispatching a second LLM edit loop just to remove comments burns tens of thousands of tokens plus `15-60 s` of latency while risking dropped branches or mid-stream `EOF` failures. Any comment cleanup must run deterministically at zero token cost. What pushed the original draft into catastrophic territory were three unexamined assumptions: treating same-lexer token identity as a proof of semantic safety, assuming silent mid-session disk mutation is invisible to an active model loop, and believing natural-language intent guessing plus tri-host real-time hooks can execute uniformly across hosts. Examining those three assumptions exposed the underlying mechanics clearly.

---

## 2. The Same-Lexer Tautology and Six Language-Level Counterexamples

The single most dangerous illusion inside the initial draft was the claim that verifying `100%` identity of the non-comment token stream before and after stripping guarantees zero logic drift. Writing the check algebraically exposes the common-mode blind spot immediately. Let `L` denote the lexer embedded inside the stripper, which partitions source bytes `S` into `Code` and `Comment` spans and produces stripped output `S'` by erasing every span tagged as `Comment`. Re-running that very same lexer `L` to check `Code(L(S)) == Code(L(S'))` creates a closed tautology that grades its own homework. That self-check catches only adjacent token pasting caused by missing whitespace (such as `return/*c*/1` fusing into `return1`). For the most destructive failure mode, boundary misclassification where `L` mistakes live executable code for a comment, the recall of `Code(L(S)) == Code(L(S'))` is strictly **`0%`**. Any production statement misclassified as `Comment` by `L(S)` was already dropped from the pre-strip baseline `Code(L(S))`; after physically deleting that code to produce `S'`, scanning `S'` with `L` yields the exact same truncated sequence, stamps green, and silently erases authorization or business logic from disk. Only an orthogonal target-language compiler AST or IR check can detect misclassification.

Even if a handwritten lexer somehow matched every official compiler down to the byte, comments and doc literals across modern languages are far from semantic no-ops. Dimension `D3` of the blind audit assembled six concrete counterexample families across mainstream stacks, every one of which breaks compilation or runtime contracts even while passing same-lexer identity cleanly. The first family hits **JavaScript, TypeScript, and TSX/JSX**. ECMAScript §12.1 explicitly defines context-sensitive lexical goals driven by the syntactic parser (`InputElementDiv` versus `InputElementRegExp`), so identical preceding tokens such as `)` or `}` yield opposite meanings: `if (a + b) /re/` opens a regular expression literal while `(a + b) / c / d` performs division. Far worse is unescaped `/` and `*` inside regex character classes. Consider three completely valid TypeScript lines: `const openChars = /[/*]+/g;`, followed by `const verified = enforceAdminPermission(ctx);`, followed by `const closeChars = /[*/]+/g;`. Without full JavaScript grammar context and a regex character-class sub-state machine, a lexer pairs `/*` on line one with `*/` on line three into a multi-line block comment, physically deletes the `enforceAdminPermission(ctx)` call on line two, and passes its own non-comment stream identity check at `100%`. In TSX and JSX templates such as `<p>Base URI: https://example.local // v2</p>`, bare `// v2` inside element children is a legal DOM text node; stripping without a full JSX tag stack slices straight through the closing `</p>` tag.

The second counterexample family targets **Python** runtime reflection and decoding semantics. Under Python's standard-library `tokenize` module, triple-quoted docstrings emit `tokenize.STRING` expression statements rather than `tokenize.COMMENT` tokens. Leaving bare string statements untouched allows any model to bypass comment guards by writing triple-quoted narration blocks; stripping leading docstrings destroys `co_consts[0]` and runtime `__doc__` attributes, breaking FastAPI and Pydantic OpenAPI route descriptions, Click and Typer CLI `--help` output, embedded `doctest` regression suites, and frameworks such as `docopt` and `PLY` that parse `__doc__` at startup as CLI grammar or BNF productions. Stripping a docstring-only custom exception class also leaves an empty indented block that immediately raises `IndentationError`, whereas synthesizing `pass` injects a brand-new AST node. Meanwhile, byte-offset-`0` `#!` shebangs and lines `1-2` PEP 263 `# coding:` headers are standard `#` comments lexically yet govern Linux kernel `binfmt_script` execution and Python byte decoding; deleting lines above a pre-existing line-3 `# coding: latin-1` comment shifts it into lines `1-2` and silently flips file decoding semantics. On top of that, Python 3.12 PEP 701 permits nested same-quote f-strings containing `#`, tripping any non-native handwritten tokenizer into inverted string state.

The third and fourth families cover **Rust** and **C/C++**, where compiler pre-phases and attribute macros turn comment stripping into a minefield. Rust block comments mandate arbitrary recursive nesting (`/* outer /* inner */ tail */`), so non-recursive patterns close on the first `*/` and leak disabled code directly into compilation. Rust `///` and `//!` doc comments desugar inside `rustc` into `#[doc = "..."]` AST attribute nodes: Base C's own `args.rs` relies on `///` doc comments consumed by `clap` derive macros to generate its CLI help contract, so stripping them breaks help snapshots, triggers `#![deny(missing_docs)]` failures, and empties `cargo test --doc`. Combining Rust lifetimes such as `&'static str` with character literals such as `let sep = '/';` flips single-quote parity in C-style brace lexers and causes `"https://example.local/v1"` on the next line to be sliced at `//`. In C and C++, ISO Translation Phase 2 backslash line-splicing (`\\\n`) executes strictly before Phase 3 comment removal: if a trailing-backslash `//` line immediately precedes `legacy_unsafe_drop_table();`, standard compilers treat the second line as commented out, whereas a naive stripper that deletes the first line without Phase 2 splicing silently resurrects dead dangerous code into production binaries. Multi-line `#define` macro breaks, `#x` stringizing shifts where `a+/*+*/+b` fuses into `a++b`, `/* fallthrough */` flags under `-Wimplicit-fallthrough -Werror`, raw strings `R"delim(...)delim"`, and `__LINE__` drift against formatter blank-line gates compound the hazard further.

The fifth and sixth families span **Go** and **CSS/SCSS/HTML**, cementing the maintenance math against dual handwritten lexers. In Go, `/* #cgo LDFLAGS: -lm ... */` immediately preceding `import "C"` is `100%` lexical comments even to official `go/scanner`, meaning a stripped file preserves an identical Go token stream while deleting every C header and linker flag required by `cgo` builds; compiler directives such as `//go:embed`, `//go:build`, and `//go:nosplit` tolerate zero whitespace errors as well. Across frontend stylesheets and server-rendered markup, valid unquoted CSS and SCSS `url(https://example.local/bg.png)` breaks under line-based `//` stripping, while React Streaming SSR (`<!--$-->`), Vue Teleport (`<!--teleport start-->`), and Vite (`<!-- @vite-ignore -->`) rely on exact HTML comment anchors for client hydration. Concrete codebase evidence settled the maintenance debate: inside Base C's security crate, read-only static lexical unwrapping for just `2` shell dialects (Bash and PowerShell) already required **`15,549`** lines of Rust. Maintaining synchronized Python and Rust rewrite-grade lexers across `8` or more full programming languages (conservatively `6,000-12,000` new lines of high-risk state machines) creates permanent drift and code-destruction liability with negative return.

---

## 3. Shift-Left Runtime Friction: Context-Disk Desync, Host Asymmetry, and Intent Guessing Failure

Even if a rewrite lexer were miraculously bug-free, injecting silent comment stripping into `PostToolUse` or Pre-Write tool middleware triggers an insidious runtime degradation: **Context-Disk Desync**. Tracing a routine multi-step editing loop across four timestamps makes the failure chain unmistakable. At `T1`, the model writes `50` lines containing `3` step-narration comments into `handler.py`, caching those exact `50` lines inside its conversation KV context. At `T2`, middleware silently strips the `3` comments as bytes flush to disk and reports write success, immediately splitting on-disk bytes from the model's live mental copy.

At `T3`, the model reacts to test output and issues a targeted `edit_file` or `apply_patch` hunk anchored against the comment lines it remembers writing; because those lines no longer exist on disk, anchor matching fails **`100%`** of the time. At `T4`, the model must execute an extra full `read_file` to reload the file and retry the edit, doubling per-file iteration latency and marginal non-cache token spend. Worse still, models frequently notice "missing" comments after re-reading and silently re-insert them in the follow-up patch, locking the loop into a write, strip, mismatch, re-read, rewrite cycle that directly inflates `edit_streak` counters inside `rework_guard.py` and trips false rework alarms. This establishes an iron operational rule: **no hook or middleware may silently mutate committed workspace source bytes while an active multi-turn coding session is in flight**.

Inspecting Base B's live tri-host adapters exposed a second structural wall: uniform real-time shift-left enforcement is physically impossible across the three supported hosts. Claude Code exposes both `PreToolUse` and `PostToolUse` hooks with in-memory pre-edit snapshots, yet the `advisory-v1` constitution and `sanitize_output` filter strictly limit hook output to `additionalContext` strings while dropping any attempt to block or rewrite `tool_input`. Codex CLI executes core edits through `apply_patch` payloads often embedded inside shell commands, meaning the full patch output has already been generated before hook evaluation runs. Antigravity (AGY) lacks a `PreToolUse` hook event altogether; its `PostToolUse` adapter returns an empty `{}` object and queues hints asynchronously to disk for merged delivery only during `PostInvocation` after the entire multi-step turn concludes, leaving zero pre-edit snapshot when multiple edits hit an already dirty file. Under `advisory-v1` soft-text constraints, real-time comment reminders fall into a lose-lose trap: if the model ignores the reminder, adoption falls below the **`0.15`** threshold and Pareto probes evict the rule as noise; if the model obeys, it emits a whole extra `Edit` turn to delete its own comments by hand, re-creating the exact double-edit token burn I wanted to abolish.

Base B's existing Pareto anti-regression and hygiene gates sealed the `REJECT` verdict with hard numbers. The release verifier `upgrade_proof.py` caps per-hook latency regression at **`max(1.5 ms, 10%)`** and enforces **`MAX_PRE_INVOCATION_CHARS = 900`** with zero tolerance for bloat: adding even **`1`** character to `avg_pre_invocation_chars` without a measurable false-positive reduction or recall gain triggers `unjustified_prompt_bloat` and blocks release. Spawning a `git diff` subprocess on every `PostToolUse` costs **`25-120 ms`** on Windows alone (`15x-80x` over the `1.5 ms` tolerance), while injecting a standing anti-comment reminder into `PreInvocation` immediately violates zero-bloat constraints. At the same time, Base B's existing `anti_slop.py` explicitly mandates that empty `except`, `catch`, and `if err != nil` blocks across Python, TypeScript/JavaScript, and Go **must** carry an explanatory rationale comment or a `sulde:allow-slop` marker; banning ordinary comments indiscriminately pits two rules inside the same repository directly against each other.

Finally, attempting to auto-detect `comment_intent` inside `UserPromptSubmit` or `PreInvocation` using natural-language classifiers fails across four recurring classes of real-world prompts. Negation and conditional inversion flips instructions like "strip every useless comment" or "do not add inline comments outside public docstrings" into false allows whenever comment keywords trigger. Composite-task scope bleed grants session-wide comment exemptions to `billing.py` simply because the user asked for two state-machine comments in `auth.py`. Data-as-instruction leakage triggers false allows whenever pasted stack traces, PR review excerpts, git diffs, or dispatch protocol blocks happen to contain the word `comment`. Multi-turn continuation drift breaks on follow-up replies like "continue" or "run the tests," which hit short-continuation early exits: resetting per turn breaks authorized commenting on turn two, whereas persisting session state permanently disables the guardrail until rotation. Guessing policy from free-form prose is an unnecessary source of fragility; making policy an explicit dispatch enum removes ambiguity completely.

![Initial shift-left silent rewrite proposal, heterogeneous blind verdicts, same-lexer tautology, and Context-Disk Desync](/images/posts/p08-fig1-shift-left-overfire-and-tautology-styleC.png)

---

## 4. Six Frozen Hard Boundaries and Base A Convergence: Hunk FSM and True Python AST Isomorphism

### 4.1 Retreating to a Single Control-Plane Point: Six Schema-Locked Boundaries

Acting on the chief architect's verdicts, I left Base B and Base C completely untouched and scoped the entire implementation into Base A's control-plane repository. Before writing code, I codified all **6 hard boundaries** into a pure-ASCII JSON Schema locking `additionalProperties: false` (`.harness/schemas/comment-guard-v1.schema.json`) and its paired policy contract (`.harness/comment_guard_policy.json`). At the schema level, `allow_mid_session_autofix` is fixed to `false`, `allow_nlp_intent_guessing` is fixed to `false`, `require_compiler_ast_isomorphism` is fixed to `true`, and `autofix_supported_extensions` is restricted to the single-element array `[".py"]`. That contract makes it impossible for future patches to smuggle real-time rewrites or non-Python auto-stripping back into the control plane.

| Hard Boundary | Contract Scope | Hardened Enforcement and Anti-Collision Rule |
| :---: | :--- | :--- |
| **Boundary 1** | **Doc Contracts Exempt** | Python module/class/function docstrings, Rust `///`/`//!`/`/**`/`/*!`, exported TS/JS JSDoc, and Go exported symbol docs stay `100%` preserved by default |
| **Boundary 2** | **Directive Hard Allowlist** | Offset-`0` `#!` shebangs, lines `1-2` PEP 263 headers, Go `cgo` and `//go:*`, C/C++ `fallthrough`/pragmas, case-insensitive Python `# noqa`/`# pragma:`/`# type:`/`# cython:`, TS/Rust/SSR anchors, and single or multi-line `/* SPDX / Copyright */` stay hard-exempt |
| **Boundary 3** | **Hygiene Rule Synergy** | `# sulde:allow-*` markers and single-line rationale comments inside `except`/`except*`/`catch`/`if err != nil` fallback blocks stay exempt, ending collision with `anti_slop` |
| **Boundary 4** | **Zero Mid-Session Rewrite** | Zero disk mutation during coding turns; `pre-audit` runs read-only diff checks only; `--fix` runs explicitly offline after coding and mandates formatter plus V1/V2 test reruns |
| **Boundary 5** | **True Compiler AST Lock** | Auto-fix covers `.py` exclusively behind `ast.dump(ast.parse)` isomorphism and header/encoding conservation, with Fail-Safe zero-byte writes on bare CR or span drift; non-Python stays strictly read-only |
| **Boundary 6** | **Explicit Dispatch Contract** | Triggered exclusively via `dispatch_prompt.py --comment-policy {default,strict-no-new,allow}` with zero NLP guessing; `default` adds `0` chars and monotonic policy locks block silent downgrades |

Landing this converged design in Base A touched only **`8`** files (`+2,886 / -13`, with `prod_net_loc = +2,016` and `test_net_loc = +857`, while keeping `SOUL.md` and `MEMORY.shared.md` at exactly **`0`** bytes changed). Pushing that pilot through **`4`** full rounds of independent zero-history `gemini-4-neon-xhigh` Gate 2 blind auditing exposed two subtle engineering pitfalls and forged the two pure standard-library slices below.

![Six frozen hard boundaries, read-only hunk-counted FSM, Python true AST offline cleanup, and 4-round red-team closure](/images/posts/p08-fig2-six-boundary-comment-guard-architecture-styleC.png)

### 4.2 Red-Team Finding and Slice 1: Hunk-Counted Unified-Diff FSM (Closing R3 P0-1 Header Spoofing)

During Round 3 of independent Gate 2 blind auditing, the red-team auditor constructed a **P0-1** adversarial exploit that broke early unified-diff parsing cleanly. Inside a legitimately modified file `attacker.py`, the payload added string or comment lines whose literal text read `++ b/victim.py`, `++ /dev/null`, `diff --git a/victim.py b/victim.py`, and `@@ -6,1 +6,1 @@`. Because `git diff --unified=0` prepends `+` to every added line, `++ b/victim.py` appeared verbatim on the wire as `+++ b/victim.py`. Early parsers matched `diff --git `, `+++ `, and `@@ ` naively by line prefix without tracking active hunk counters `old_rem` and `new_rem`. Consequently, a payload line inside an open hunk hijacked `current_file` onto innocent `victim.py`, both hiding unauthorized comments inside `attacker.py` from `strict-no-new` checks and risking deletion of pre-existing comments in `victim.py` under offline `--fix`.

Closing this injection class cleanly requires maintaining strict `old_rem` and `new_rem` hunk counters according to the unified-diff grammar. While `old_rem > 0 or new_rem > 0`, the state machine suppresses all header branches entirely and consumes only `+` additions, `-` deletions, leading-space context lines (supporting `-U3` diffs as well as `-U0`), and zero-count `\ No newline at end of file` markers on either the old or new side. Only after both counters reach zero does the parser re-enable `diff --git `, `+++ `, and `@@ ` transitions, while normalizing targets to drop `/dev/null`, optional tab timestamps, surrounding quotes, `..` traversal segments, and protected `.git/` or `.harness/` prefixes. The `63`-line pure standard-library Python slice below implements this spoofing-resistant hunk FSM:

```python
from __future__ import annotations

import re
from pathlib import Path

_HUNK_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
_SKIP_PREFIXES = (".git/", ".harness/")


def _normalize_target(raw: str) -> str:
    target = raw.split("\t", 1)[0].strip()
    if len(target) >= 2 and target[0] == '"' and target[-1] == '"':
        target = target[1:-1]
    if target == "/dev/null" or not target:
        return ""
    if target.startswith("b/"):
        target = target[2:]
    norm = Path(target).as_posix().lstrip("/")
    if ".." in Path(norm).parts or any(norm.startswith(p) for p in _SKIP_PREFIXES):
        return ""
    return norm


def parse_unified_added_lines(diff_text: str) -> dict[str, set[int]]:
    if not isinstance(diff_text, str):
        raise TypeError("diff_text must be str")
    added: dict[str, set[int]] = {}
    current_file = ""
    new_lineno = 0
    old_rem = 0
    new_rem = 0
    lines = diff_text.split("\n")
    if diff_text.endswith("\n"):
        lines.pop()
    for line in lines:
        hdr = line.rstrip("\r")
        if old_rem > 0 or new_rem > 0:
            if hdr.startswith("\\ No newline at end of file"):
                continue
            if line.startswith("+") and new_rem > 0:
                if current_file:
                    added.setdefault(current_file, set()).add(new_lineno)
                new_lineno += 1
                new_rem -= 1
            elif line.startswith("-") and old_rem > 0:
                old_rem -= 1
            elif line.startswith(" ") and old_rem > 0 and new_rem > 0:
                new_lineno += 1
                old_rem -= 1
                new_rem -= 1
            continue
        if hdr.startswith("diff --git "):
            current_file = ""
            old_rem = new_rem = 0
        elif hdr.startswith("+++ "):
            current_file = _normalize_target(hdr[4:])
            old_rem = new_rem = 0
        elif hdr.startswith("@@ "):
            m = _HUNK_RE.match(hdr)
            old_rem = int(m.group(2)) if (m and m.group(2) is not None) else (1 if m else 0)
            new_lineno = int(m.group(3)) if m else 0
            new_rem = int(m.group(4)) if (m and m.group(4) is not None) else (1 if m else 0)
    return added
```

### 4.3 Slice 2: Python True AST Isomorphism Offline Stripper and Four-Round Red-Team Results

Once added line numbers are scoped safely, offline cleanup must break the same-lexer tautology analyzed in Section 2. In the final Base A design, every non-`.py` file exits immediately with `unsupported_for_autofix_readonly_only` and zero disk writes. Inside `.py` files, cleanup splits into two independent stages. Stage one uses `tokenize.detect_encoding` and `tokenize.generate_tokens` to inspect `tokenize.COMMENT` tokens exclusively (automatically preserving every `tokenize.STRING` docstring and handling Python 3.12+ nested same-quote f-strings), while splitting source lines via `io.StringIO(before_src, newline="\n").readlines()` so embedded `\u2028` and `\x0c` characters never skew line numbers.

Stage two runs an upfront bare-CR guard plus an exact character-span assertion (`orig[c0:c1] == txt`, closing Round 3 **P2-2**), then re-encodes the stripped text and enforces an orthogonal **compiler AST isomorphism lock via `ast.dump(ast.parse(before), include_attributes=False) == ast.dump(ast.parse(after), include_attributes=False)`** alongside a second `tokenize.detect_encoding` and header signature comparison. Whenever removing comments above a pre-existing line-3 `# coding: latin-1` shifts it into lines `1-2` and flips detected encoding from `utf-8` to `iso-8859-1`, or whenever syntax fails to parse cleanly, the function trips Fail-Safe and returns `before_bytes` unchanged with `0` bytes mutated.

Two additional **P1** findings from Round 3 hardened directive and license exemptions alongside the AST lock. **R3 P1-1** upgraded Python tool directives to case-insensitive `(?i)` anchored immediately after `#\s*`, preserving uppercase and mixed-case `# NOQA: E501`, `# PRAGMA: NO COVER`, `# NOSEC`, and compound trailing comments like `# explain why  # NOQA: F401` while still rejecting ordinary prose such as `# explain type: not a directive`. **R3 P1-2** promoted multi-line `/* SPDX-License-Identifier: MIT ... */` headers to block-level exemptions across Rust (including nested block comments), TypeScript, C, and Go while keeping ordinary multi-line comment blocks strictly flagged. The `84`-line pure standard-library Python slice below encapsulates this orthogonal offline cleanup pipeline:

```python
from __future__ import annotations

import ast
import io
import re
import tokenize
from pathlib import Path

_BARE_CR_RE = re.compile(rb"\r(?!\n)")
_PEP263_RE = re.compile(r"^[ \t\f]*#.*?coding[:=][ \t]*([-\w.]+)")
_DIRECTIVE_RE = re.compile(
    r"(?i)(?:#\s*(?:type\s*:|noqa\b|pragma\s*:|cython\s*:|fmt\s*:|ruff\s*:|mypy\s*:|pyright\s*:|pylint\s*:|nosec\b|bandit\s*:|isort\s*:)"
    r"|SPDX-License-Identifier\s*:|\bCopyright\s+(?:\(c\)|[0-9]{4})|sulde:allow-)"
)


def _header_sig(text: str) -> tuple[str, str]:
    lines = [ln.rstrip("\r\n") for ln in io.StringIO(text, newline="\n").readlines()]
    shebang = lines[0] if lines and lines[0].startswith("#!") else ""
    coding = next((ln for ln in lines[:2] if _PEP263_RE.match(ln)), "")
    return shebang, coding


def _except_rationale_lines(tree: ast.AST, comments: list[tuple[int, int, int, str]]) -> set[int]:
    exempt: set[int] = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.ExceptHandler) or len(node.body) != 1 or node.end_lineno is None:
            continue
        stmt = node.body[0]
        trivial = isinstance(stmt, (ast.Pass, ast.Continue)) or (
            isinstance(stmt, ast.Return) and (stmt.value is None or isinstance(stmt.value, ast.Constant))
        )
        in_span = [ln for ln, _, _, _ in comments if node.lineno <= ln <= node.end_lineno]
        if trivial and len(in_span) == 1:
            exempt.add(in_span[0])
    return exempt


def strip_added_py_comments(filename: str, before_bytes: bytes, added_lines: set[int]) -> dict[str, object]:
    if Path(filename).suffix.lower() != ".py":
        return {"ok": True, "modified": False, "reason": "unsupported_for_autofix_readonly_only", "stripped": 0, "after_bytes": before_bytes}
    if _BARE_CR_RE.search(before_bytes):
        return {"ok": False, "modified": False, "reason": "bare_cr_line_ending_failsafe", "stripped": 0, "after_bytes": before_bytes}
    try:
        enc, _ = tokenize.detect_encoding(io.BytesIO(before_bytes).readline)
        before_src = before_bytes.decode(enc)
        ast_before = ast.parse(before_src)
        toks = [t for t in tokenize.generate_tokens(io.StringIO(before_src, newline=None).readline) if t.type == tokenize.COMMENT]
    except (SyntaxError, LookupError, UnicodeDecodeError, tokenize.TokenError) as exc:
        return {"ok": False, "modified": False, "reason": f"parse_failsafe:{type(exc).__name__}", "stripped": 0, "after_bytes": before_bytes}
    raw_lines = io.StringIO(before_src, newline="\n").readlines()
    non_dir = [
        (t.start[0], t.start[1], t.end[1], t.string) for t in toks
        if not ((t.start[0] == 1 and t.start[1] == 0 and t.string.startswith("#!"))
                or (t.start[0] <= 2 and _PEP263_RE.match(raw_lines[t.start[0] - 1]))
                or _DIRECTIVE_RE.search(t.string))
    ]
    exempt_exc = _except_rationale_lines(ast_before, non_dir)
    targets = {ln: (c0, c1, txt) for ln, c0, c1, txt in non_dir if ln in added_lines and ln not in exempt_exc}
    if not targets:
        return {"ok": True, "modified": False, "reason": "no_non_exempt_added_comments", "stripped": 0, "after_bytes": before_bytes}
    out_lines: list[str] = []
    for ln, orig in enumerate(raw_lines, start=1):
        if ln not in targets:
            out_lines.append(orig)
            continue
        c0, c1, txt = targets[ln]
        if orig[c0:c1] != txt:
            return {"ok": False, "modified": False, "reason": "comment_span_mismatch_failsafe", "stripped": 0, "after_bytes": before_bytes}
        eol = "\r\n" if orig.endswith("\r\n") else ("\n" if orig.endswith("\n") else "")
        if orig[:c0].strip():
            out_lines.append(orig[:c0].rstrip(" \t") + eol)
    try:
        after_bytes = "".join(out_lines).encode(enc)
        enc_after, _ = tokenize.detect_encoding(io.BytesIO(after_bytes).readline)
        after_src = after_bytes.decode(enc_after)
        ast_after = ast.parse(after_src)
    except (SyntaxError, LookupError, UnicodeError) as exc:
        return {"ok": False, "modified": False, "reason": f"post_parse_failsafe:{type(exc).__name__}", "stripped": 0, "after_bytes": before_bytes}
    if enc_after != enc or _header_sig(after_src) != _header_sig(before_src):
        return {"ok": False, "modified": False, "reason": f"header_or_encoding_drift:{enc}->{enc_after}", "stripped": 0, "after_bytes": before_bytes}
    if ast.dump(ast_before, include_attributes=False) != ast.dump(ast_after, include_attributes=False):
        return {"ok": False, "modified": False, "reason": "ast_mismatch_failsafe", "stripped": 0, "after_bytes": before_bytes}
    return {"ok": True, "modified": after_bytes != before_bytes, "reason": "stripped_ast_verified", "stripped": len(targets), "after_bytes": after_bytes}
```

By Round 4 of independent red-team verification, the pure standard-library Base A control plane delivered clean empirical numbers across every axis: **`253/253`** unit tests passed (`19` top-level tests including `12` adversarial boundary cases plus `234` core script tests); isolated temporary sync, doctor, and control-plane validation verified **`72/72`** files and **`13/13`** domains cleanly; incremental `comment_guard` checks inside `quality_ledger.py pre-audit` ran in **`<= 29 ms`** (`22-29 ms`, comfortably under the `50 ms` ceiling) by reusing the git diff cache with a `#`-prefix fast path; a `30 KB` ReDoS sweep across `13` policy regexes and `6` module regexes against `8` adversarial payloads peaked at **`4.02 ms`**; `dispatch_prompt.py --comment-policy default` stayed byte-identical to omitting the flag (`0` chars prompt bloat); and all `6` monotonic policy-lock transitions (upgrades allowed, downgrades blocked, corrupt lock fail-closed) passed before the auditor signed `FINAL_AUDIT_VERDICT: PASS` with `0` P0 and `0` P1 findings.

---

## 5. Honest Failure Boundaries, Three Open P2s, and When Shift-Left Actually Pays Off

Trimming an overfitted three-end real-time stripper down to a `<= 29 ms` six-boundary control-plane guard only stays honest if I document what it explicitly refuses to do. The first explicit boundary is **non-Python read-only scope**. Across JavaScript, TypeScript, TSX, Rust, Go, C/C++, Vue, SCSS, and HTML, offline `--fix` always skips with `unsupported_for_autofix_readonly_only`, while read-only `check` conservatively inspects whole-line comments so JS regex literals, JSX element text, Rust lifetimes, and unquoted CSS `url(...)` suffer zero false positives. If cross-language semantic comment auditing is ever needed during `M2+` inside the standalone Rust runner, the right path is linking official `tree-sitter` C grammar tables shared across Python and Rust rather than resurrecting handwritten dual-stack lexers.

The second explicit boundary consists of **three non-blocking P2 observations** recorded transparently in Round 4 and left open deliberately to avoid speculative over-patching. **P2-1** sits in `dispatch_prompt.py` under `--already-assembled --validate-only`: if a pre-assembled prompt was generated under `default` (no embedded contract line) and the caller explicitly passes `--comment-policy strict-no-new` or `allow`, validation returns `ok: true` with `comment_policy_injected: false` instead of rejecting the missing non-default contract line. **P2-2** affects direct CLI invocations of `comment_guard.py --base UNBORN` outside `quality_ledger.py`, where non-zero exit codes from `git diff` or `git ls-files` are ignored rather than failing closed immediately (standard `--base <rev>` invocations and all `quality_ledger.py` paths already fail closed). **P2-3** affects Rust read-only nested block comment depth tracking, where `s.count("/*") - s.count("*/")` treats the contrived three-character overlap `/*/` as net depth `0` (strictly read-only, zero disk mutation risk). The toolchain also remains untested on binary diffs exceeding `100 MB` or non-Git workspaces lacking `--base`.

Looking back across the arc from a "one-core, three-end" real-time rewrite draft to a scoped six-boundary control-plane pilot sharpens a clear rule for multi-agent governance. **Shifting a guardrail left creates positive engineering leverage only when it remains read-only, preserves the model's context-to-disk view, and relies on an orthogonal compiler or schema oracle.** The moment a guardrail begins silently rewriting disk bytes mid-loop, guessing policy from free-form prose, or grading its own handwritten lexer, pushing it further left multiplies rework, silent code destruction, and maintenance debt. Spending one read-only round of zero-history heterogeneous blind review to cut seventy percent of an overbuilt proposal before line one, then hardening the remaining thirty percent across four red-team rounds at a single clean seam, is how deterministic governance stays lean enough to trust.
