---
title: "当左移硬拦截变成过度设计：异构盲审反杀与防注释 6 边界收敛"
subtitle: "为什么跨三端实时剥离注释的“1 核 3 端左移方案”在写下第一行代码前就被独立异构盲审逐条否决，以及我如何把防废话注释收敛为控制面 6 条冻结硬边界、Hunk 计数状态机与 Python 真 AST 同构离线清理"
description: "为什么跨三端实时剥离注释的“1 核 3 端左移方案”在写下第一行代码前就被独立异构盲审逐条否决，以及我如何把防废话注释收敛为控制面 6 条冻结硬边界、Hunk 计数状态机与 Python 真 AST 同构离线清理"
lang: "zh"
slug: "when-shift-left-guardrails-overfire"
translationKey: "sulde-series-08"
pubDate: 2026-12-28
series: "三层写隔离控制面与 Sulde 工程实录"
seriesOrder: 8
tags:
  - "左移反思"
  - "异构盲审"
  - "防注释门禁"
  - "真AST同构"
  - "控制面"
author: "EthanReedLabs"
readingTimeMinutes: 18
draft: false
heroImage: "/images/posts/p08-fig1-shift-left-overfire-and-tautology-styleC.png"
---

> **公开抽象与实证基线**：延续本系列脱敏规范，我将本地私有控制面目录统一抽象为 `.harness/`，并将涉及的三套现役代码库按职责抽象为 Base A（单写者控制面真源仓）、Base B（三宿主旁路插件仓）与 Base C（独立 Rust 沙箱执行器仓）。全文数据、反例与漏洞闭环均直接核验自 `2026-12-28`（UTC+8）经独立盲审通过的两份一手落盘：零历史异构首席架构盲审报告（`D1` 至 `D7` 全维剖析）与 Base A 收敛试点控制面交付记录（`8` 个文件 `+2,886/-13`、`253/253` 单测通过、`13/13` 域校验通过、`<= 29 ms` 增量提审自检与 `4` 轮红方盲审闭环）。前序四层去噪账本与 `49 ms` 左移提审闸门见[第 7 篇（多 Agent 工厂的四层去噪账本、49 ms 左移闸门与事件总线熔断）](/zh/posts/finops-quality-ledger-and-shift-left-gates/)。

---

## 一、一次看似合理的“左移”冲动：为什么“1 核 3 端实时改盘”在动工前就被反杀

把提审前左移硬闸门跑顺之后，工程直觉很容易顺势把约束继续前推到每次工具写盘瞬间。`2026-12-28` 前后，这个念头因一次具体经历成形：在完成一项明确要求为特定分支补充架构说明注释的编码任务后，我回看其他常规交付分支的增量 diff，发现模型把写注释的习惯带进了普通任务。大量 `# Step 1: Parse input`、`// Updated logic per request` 这类零信息量步骤旁白，以及整段被注释掉的废弃代码，频繁混进高密度源码，既在后续多轮 `read_file` 中空烧 Token，又在代码演进后退化成误导下游 Agent 的过期锚点。

顺着“把检查左移、绝不派模型再跑一轮手工删注释”的惯性，我起草了一套“1 核 3 端左移防未授权注释”初版方案。方案主张用 Python 与 Rust 双栈同步手写一套 `8` 语言词法核心并铺向三仓：Base A 控制面默认硬拦新增注释；Base B 旁路插件在 `UserPromptSubmit` 与 `PreInvocation` 用自然语言分类器猜测任务意图，并在 `PostToolUse` 落盘瞬间静默剥离注释；Base C 独立 Rust 执行器在写文件代理与 `TrustedGitBroker` 提交流程同步做 Pre-Write 清理。为背书改盘安全，初版还提出“同一词法器前后非注释符号流 `100%` 恒等即 `0` 逻辑偏移”。

动工前我强迫自己先走一轮事前验尸与异构红蓝对抗：绕开已形成路径依赖的草稿，拉起一名零历史独立首席架构盲审员（`gemini-4-carbon-high`），仅喂给候选方案摘要与三仓只读源码基线，要求按 `D1` 至 `D7` 七个维度做全维批判。仅这一轮只读盲审，就拦截了一次注定持续数周的过度设计返工：盲审员依据三仓真实行号证据，对三个落点端分别签发了截然不同的独立裁决。

| 落点仓库 | 独立异构盲审裁决 | 实读源码揭示的核心冲突与定性依据 |
| :--- | :---: | :--- |
| **Base A（控制面真源仓）** | **`SCOPE-DOWN`** | 保留显式派单契约开关（禁 NLP 猜意图）与收尾只读检查及 Python 真 AST 离线清理；否决多语言手写词法直接改盘与一刀切禁高价值文档和异常注释 |
| **Base B（三宿主旁路插件仓）** | **`REJECT`** | 违背 `advisory-v1` 非阻断宪法；三宿主协议严重不对称；实时改盘必发上下文与磁盘撕裂；每步拉起 `git diff` 耗时 `25–120 ms` 击穿 `1.5 ms` 延迟门禁，且与 `anti_slop` 强制异常原因注释直接互搏 |
| **Base C（独立 Rust 执行器仓）** | **`DEFER`**（Pre-Write 与 `TrustedGitBroker` 改盘永久 **`REJECT`**） | 里程碑尚在 `M1-A`，写文件代理 `HarnessToolBroker` 属于尚未开发的 `M1-B`；在 `TrustedGitBroker` 提交流程篡改源码会污染最小安全 TCB 并制造未跑测脏提交；双栈 8 语言手写词法维护税失控 |

这份裁决最核心的工程价值，在于它剥离了提案里**成立的第一性判断**与**越界的执行手段**。提案有两条判断完全成立：AI 步骤旁白与注释死代码确实长期污染上下文；凡需清理必须由零 Token 确定性程序执行，严禁派 LLM 专门跑第二轮手工 `Edit`/`Write`（重写长文件既烧数万 Token 与 `15–60 s` 延迟，又易手滑漏分支或遇流式 `EOF`）。把方案推向失控的是三条隐含前提：同源词法恒等等于语义安全、编码中途静默改盘无副作用，以及自然语言猜意图与三宿主实时 Hook 可拉齐落地。

---

## 二、同源词法自证的重言式共模盲区与六大语言毁码反例

初版方案最易制造安全幻觉的设计，是用“同一词法器剥离前后非注释符号流 `100%` 恒等”来背书 `0` 逻辑偏移。设词法器为 `L`，它将源码 `S` 切分为 `Code` 与 `Comment` 两类并删去 `Comment` 区间得到 `S'`；若继续用同一套 `L` 校验 `Code(L(S)) == Code(L(S'))`，这就沦为自己批改自己作业的重言式闭环。它仅能拦截相邻标识符缺失空格粘连（如 `return/*c*/1` 粘成 `return1`），对最致命的边界误分类——把真实业务代码误判成注释——检出召回率严格为 **`0%`**，因为被误判的代码早已从剥离前基准序列 `Code(L(S))` 里剔除，删毁后再扫依然逐项相等。

即便词法切分精度对齐官方编译器，注释与文档字面量在现代语言里也远非语义零元。盲审沿 `D3` 构造了六组跨语言真实反例。第一组来自 **JavaScript、TypeScript 与 TSX/JSX**：ECMAScript 规范规定 `/` 的语义由语法树驱动，同样紧跟 `)` 之后，`if (a + b) /re/` 开启正则字面量而 `(a + b) / c / d` 是除法。更致命的是正则字符类里的未转义字符：在三行合法 TypeScript `const openChars = /[/*]+/g;`、`const verified = enforceAdminPermission(ctx);` 与 `const closeChars = /[*/]+/g;` 中，缺乏完整 JS 语法上下文与正则子状态机的词法器会把第一行 `/*` 与第三行 `*/` 配成跨行块注释，直接删毁第二行鉴权调用，且同源词法复扫 `100%` 通过；在 TSX 模板 `<p>Base URI: https://example.local // v2</p>` 中，`// v2` 是合法 DOM 文本，误切即炸毁闭合标签 `</p>`。

第二组反例直击 **Python** 自身的运行期反射与编码机制。在标准库 `tokenize` 中，三引号文档字符串属于 `tokenize.STRING` 而非 `tokenize.COMMENT`：放任裸字符串不管，模型改用三引号即可绕过；强行剥离首条文档字符串，则会直接破坏 FastAPI 与 Pydantic 的 OpenAPI 描述、Click 与 Typer 的命令行帮助、`doctest` 断言，以及把模块 `__doc__` 当作参数定义或语法产生式的 `docopt` 与 `PLY`。此外，仅含文档字符串的空异常类剥离后会立刻触发 `IndentationError`；偏移 `0` 的 `#!` 与首两行 PEP 263 `# coding:` 控制内核解释器与字节解码器，一旦误删或因删掉上方注释使第三行 `# coding: latin-1` 滑入前两行，解码语义立刻剧变；Python 3.12 的 PEP 701 嵌套同引号 f-string 同样会让手写状态机翻转字符串边界。

第三与第四组来自 **Rust 与 C/C++**。Rust 块注释支持任意深度递归嵌套（`/* outer /* inner */ tail */`），非递归正则会提前闭合从而释放废弃代码；`///` 与 `//!` 在 `rustc` 前端解糖为 `#[doc = "..."]` 属性节点，Base C 仓 `args.rs` 靠它驱动 `clap` 生成 CLI 契约，误删即破坏帮助快照或触发 `#![deny(missing_docs)]`；生命周期 `&'static str` 配字符 `let sep = '/';` 还会翻转通用词法器的单引号奇偶性，把下一行 `"https://example.local/v1"` 截断。在 C/C++ 中，ISO 翻译阶段 2 的行尾反斜杠续行优先于阶段 3 注释消解：若带 `\` 的 `//` 注释下紧跟 `legacy_unsafe_drop_table();`，未拼行就删首行注释反而会静默复活死代码；多行 `#define` 断裂、`#x` 字符串化与 `a+/*+*/+b` 粘连成 `a++b`、`/* fallthrough */` 告警门禁及 `__LINE__` 偏移全是高危雷区。

第五与第六组覆盖 **Go 与 CSS/SCSS/HTML**。在 Go 中，`import "C"` 上方的 `/* #cgo LDFLAGS: -lm ... */` 对 `go/scanner` 而言 `100%` 是注释，剥离后 Go 符号流完全恒等，却直接砍掉了参与编译的 C 头文件与链接标志，此外还有 `//go:embed`、`//go:build` 与 `//go:nosplit`。在样式与 SSR 层，CSS/SCSS 合法无引号 `url(https://example.local/bg.png)` 会被 `//` 正则切毁，React `<!--$-->`、Vue `<!--teleport start-->` 与 Vite `<!-- @vite-ignore -->` 则是水合边界锚点。单为 Bash 与 PowerShell 这 `2` 种 Shell 做只读解包，Base C 就写了 **`15,549`** 行 Rust；双栈手写 `8` 门语言改盘词法器（预计新增 `6,000–12,000` 行高危代码）在工程账上完全失衡。

---

## 三、左移机制自身的反直觉退化：上下文磁盘撕裂、三宿主不对称与意图猜测失灵

即便词法剥离器完美无瑕，将其塞进实时编码循环的 `PostToolUse` 或 Pre-Write 路径依然会引发最隐蔽的退化：**上下文—磁盘状态撕裂（Context-Disk Desync）**。在 `T1` 时刻，模型向 `handler.py` 写入含 `3` 行步骤旁白的 `50` 行代码，其 KV Cache 精确记住了这 `50` 行原文；在 `T2` 时刻，中间件在落盘瞬间静默删去这 `3` 行注释并返回写入成功，磁盘字节与模型记忆当场分裂。

紧接着在 `T3` 时刻，模型根据测试反馈构造包含注释锚点的 `edit_file` 或 `apply_patch` 补丁，由于磁盘上已无该锚点，匹配 **`100%`** 失败；到了 `T4` 时刻，模型被迫额外调用全量 `read_file` 重读并重试编辑，单文件多步迭代的延迟与非缓存 Token 消耗翻倍，甚至常把“消失的注释”重新补回，同时推高 `rework_guard.py` 的 `edit_streak` 计数诱发误报熔断。由此确立一条硬纪律：**在多轮 Agent 编码会话进行期间，任何中间件与 Hook 绝对禁止静默篡改工作区已落盘源码字节**。

切回 Base B 三宿主旁路插件源码，三宿主实时左移在协议层同样无法拉齐。Claude Code 虽具 `PreToolUse` 与内存快照，但 `advisory-v1` 与 `sanitize_output` 锁死 Hook 仅可输出 `additionalContext` 文本；Codex CLI 核心改码走内嵌 Shell 的 `apply_patch`，触发时补丁已生成；Antigravity（AGY）宿主更物理缺失 `PreToolUse`，其 `PostToolUse` 返回 `{}` 并延迟至整轮结束后的 `PostInvocation` 才合并注入。在软提示边界下，模型忽略提示会跌破 **`0.15`** 采纳红线被驱逐，听从提示又会多发一轮 `Edit` 手工删注释，落入双输。

同时，Base B 既有门禁 `upgrade_proof.py` 把单步 Hook 延迟劣化锁死在 **`max(1.5 ms, 10%)`**、预调用上限锁在 **`900`** 字符，且 `avg_pre_invocation_chars` 哪怕增加 **`1`** 个字符都会触发 `unjustified_prompt_bloat` 否决发版。Windows 下单次拉起 `git diff` 子进程即耗时 **`25–120 ms`**（超标 **`15x–80x`**），常驻叮嘱同样一触即红；此外 `anti_slop.py` 明确要求空 `except`、`catch` 与 `if err != nil` 块内必须保留解释性注释或 `sulde:allow-slop`，无差别禁注释直接与之正面互搏。

至于在 `UserPromptSubmit` 或 `PreInvocation` 用自然语言分类器自动猜测 `comment_intent`，同样存在四类无法根治的误判：其一为否定与条件句反转（如“别写废话注释”“把注释清掉”反被判为放行）；其二为复合任务作用域越界（给 `auth.py` 补注释顺手豁免了 `billing.py` 倾倒废话）；其三为粘贴报错日志、审查摘录或派单协议中的 `comment` 字样触发数据冒充指令污染；其四为多轮续聊短回复“继续”触发早退短路引发的状态漂移。确定性解法只能是把策略提升为派单契约里的显式枚举参数。

![初版左移静默改盘方案、异构盲审三端裁决、同源词法重言式盲区与上下文磁盘撕裂剖析](/images/posts/p08-fig1-shift-left-overfire-and-tautology-styleC.png)

---

## 四、六条冻结硬边界与 Base A 收敛实现：Hunk 状态机与 Python 真 AST 同构锁

### 4.1 从全线左移退回控制面单点：六条书面冻结硬边界

接受异构盲审裁决后，我没有碰 Base B 旁路插件和 Base C 独立执行器的一行代码，把全部工程范围收敛进 Base A 控制面真源仓，并在动工前把盲审产出的 **6 条硬边界** 固化进了纯 ASCII 键且锁死 `additionalProperties: false` 的 JSON Schema（`.harness/schemas/comment-guard-v1.schema.json`）与策略真源（`.harness/comment_guard_policy.json`）。Schema 在契约层直接把 `allow_mid_session_autofix` 锁死为 `false`、把 `allow_nlp_intent_guessing` 锁死为 `false`、把 `require_compiler_ast_isomorphism` 锁死为 `true`、把 `autofix_supported_extensions` 锁死为仅含 `.py` 的单元素数组，确保后续任何迭代都无法借小修小补把已经否决的实时改盘或非 Python 盲改偷渡回控制面。

| 硬边界编号 | 契约名称 | 落地硬化机制与防冲突口径 |
| :---: | :--- | :--- |
| **边界 1** | **文档契约默认豁免** | Python 模块/类/函数 Docstring、Rust `///`/`//!`/`/**`/`/*!`、导出 TS/JS JSDoc 与 Go 导出符号文档注释 `100%` 默认保留 |
| **边界 2** | **编译/运行/FFI 指令白名单** | 偏移 `0` 的 `#!`、首两行 PEP 263、Go `cgo` 与 `//go:*`、C/C++ `fallthrough`/pragma、大小写不敏感的 Python `# noqa`/`# pragma:`/`# type:`/`# cython:`、TS/Rust/SSR 锚点及单多行 `/* SPDX / Copyright */` 硬豁免 |
| **边界 3** | **代码卫生规则协同** | `# sulde:allow-*` 与 `except`/`except*`/`catch`/`if err != nil` 降级块内的单行原因注释默认豁免，彻底消除与 `anti_slop` 的左右互搏 |
| **边界 4** | **执行时机零撕裂铁律** | 编码循环中途 `0` 盘面篡改；`pre-audit` 仅做增量只读检查；`fix` 仅限编码结束后显式离线执行一次，且完成后强制重跑格式化器与 V1/V2 单测 |
| **边界 5** | **真编译器 AST 同构锁** | 自动清理仅限 `.py` 并校验 `ast.dump(ast.parse)` 完整同构及编码/文件头守恒，遇裸 CR 或跨度失配 Fail-Safe 零字节写入；非 Python 源码恒定只读跳过 |
| **边界 6** | **显式派单契约触发** | 仅认 `dispatch_prompt.py --comment-policy {default,strict-no-new,allow}` 显式参数，零 NLP 意图猜测；`default` 模式增加 `0` 字符，策略锁单调防降级 |

这套 6 边界收敛方案在 Base A 控制面落地后，总计只触碰了 **`8`** 个文件（`+2,886 / -13`，生产净增 `+2,016` 行、测试净增 `+857` 行，同步进 `SOUL.md` 与 `MEMORY.shared.md` 的字节改动严格为 **`0`**）。在把试点提交交给独立零历史红方审计员（`gemini-4-neon-xhigh`）连审 **`4`** 轮之后，整套控制面才真正暴露出两类极具代表性的工程硬坑，也把最值得复用的两段纯标准库硬化逻辑逼了出来。

![六条冻结硬边界防注释收敛架构、收尾只读 Hunk 状态机、Python 真 AST 离线清理与四轮红审闭环](/images/posts/p08-fig2-six-boundary-comment-guard-architecture-styleC.png)

### 4.2 漏洞复盘与硬化切片一：Hunk 计数 unified-diff 状态机（封堵 R3 P0-1 伪造头越权）

独立红方审计进入第三轮（Round 3）时，审计员构造了一个直接绕过早期 diff 解析器的 **P0-1** 对抗样本：在一个合法修改的文件 `attacker.py` 中，新增多行 Python 字符串或注释，其字面内容恰好长成 `++ b/victim.py`、`++ /dev/null`、`diff --git a/victim.py b/victim.py` 与 `@@ -6,1 +6,1 @@`。在 `git diff --unified=0` 输出的补丁流里，新增行自带前缀 `+`，于是文件内容里的 `++ b/victim.py` 会被原样序列化成 `+++ b/victim.py`。早期的解析函数只用简单的行前缀分支去匹配 `diff --git `、`+++ ` 和 `@@ `，没有按 unified-diff 规范追踪当前 hunk 剩余的旧行计数 `old_rem` 与新行计数 `new_rem`。结果解析器在活跃 hunk 中途把载荷里的 `+++ b/victim.py` 错当成了新的文件头，直接把后续行号映射到了完全无辜的 `victim.py` 上，不仅让 `attacker.py` 里的违规注释躲过了检查，在离线 `fix` 模式下甚至可能把 `victim.py` 里对应行号的原有注释误判为本次新增并删毁。

根治这类注入漏洞的唯一正道，是在解析器里严格维护 `old_rem` 与 `new_rem` 两个 hunk 剩余行计数器：只要 `old_rem > 0 or new_rem > 0`（处于活跃 hunk 内部），解析器**彻底屏蔽**所有头匹配分支，只允许消费 `+` 新增行、`-` 删除行、` ` 上下文行（兼容 `-U3` 补丁）以及不消耗行数的 `\ No newline at end of file` 标记（兼容旧侧与新侧任意位置出现）。只有当两个计数器同时归零、当前 hunk 完整闭合后，才重新放开 `diff --git `、`+++ ` 与 `@@ ` 头匹配，同时在路径归一化阶段过滤 `/dev/null`、去除可选时间戳与引号、拦截 `..` 路径穿越并跳过 `.git/` 与 `.harness/` 保护目录。下面这段 `63` 行纯标准库 Python 切片完整封装了这套防伪造头的 Hunk 计数状态机：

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

### 4.3 硬化切片二：Python 真 AST 同构离线去注释器与四轮红审实测收官

解决了新增行精准定位后，离线清理器必须正面破除第二章的重言式陷阱。在 Base A 最终实现中，非 `.py` 文件一律返回 `unsupported_for_autofix_readonly_only` 且零字节碰盘；`.py` 清理则拆成彼此正交的两级。第一级通过 `tokenize.detect_encoding` 与 `tokenize.generate_tokens` 仅收集 `tokenize.COMMENT`（天然免疫属于 `tokenize.STRING` 的文档字符串并兼容 Python 3.12+ 嵌套引号 f-string），同时用 `io.StringIO(before_src, newline="\n").readlines()` 避免 `\u2028` 与 `\x0c` 引发的行号偏移。

第二级在剥离前执行前置裸 CR 拦截与精确字符跨度断言（`orig[c0:c1] == txt`，闭环 Round 3 **P2-2**），剥离重编码后则强制触发**官方编译器 `ast.parse` 的 `ast.dump(..., include_attributes=False)` 同构锁**，叠加二次编码探测与文件头守恒校验——一旦原本位于第三行的 `# coding: latin-1` 因删去上方注释滑进首两行导致编码从 `utf-8` 漂移为 `iso-8859-1`，或遇任何语法异常，函数均触发 Fail-Safe 原样返回 `before_bytes` 保证 `0` 字节写盘。

同步闭环的还有 Round 3 红审抓出的两项 **P1** 缺陷：**R3 P1-1** 将 Python 指令正则升级为大小写不敏感 `(?i)` 且锚定 `#\s*`，使 `# NOQA: E501`、`# PRAGMA: NO COVER`、`# NOSEC` 及复合注释 `# explain why  # NOQA: F401` 全部豁免，同时继续拦截 `# explain type: not a directive` 普通废话；**R3 P1-2** 则将跨 Rust（含嵌套块注释）、TypeScript、C 与 Go 的多行 `/* SPDX-License-Identifier: MIT ... */` 许可证头升级为块级豁免。下面这段 `84` 行纯标准库 Python 切片完整展示了这条正交离线去注释管线：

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

到了独立红方审计第四轮（Round 4），全套 Base A 控制面在零外部依赖的纯 Python 标准库上交出了干净的实测账单：控制面总计 **`253/253`** 个单测全部通过（`19` 项上层单测含 `12` 项对抗边界用例加 `234` 项核心脚本单测），隔离临时目录实跑同步、自检与全量控制面校验覆盖 **`72/72`** 份文件与 **`13/13`** 个域全部绿灯；挂载进 `quality_ledger.py pre-audit` 后，复用既有 Git diff 缓存加 `#` 前缀快路径的增量实测耗时稳定在 **`<= 29 ms`**（`22–29 ms`，远低于 `50 ms` 预算）；针对 `13` 条策略正则与 `6` 条模块正则配 `8` 类 `30 KB` 恶意回溯载荷的 ReDoS 压测最高耗时仅 **`4.02 ms`**；派单拼装器 `dispatch_prompt.py --comment-policy default` 与未传参版本保持逐字节一致，实现 **`0`** 字符常驻膨胀，且策略锁全矩阵 `6` 类单调跃迁验证（允许升级、拦截私自降级、损坏锁文件 Fail-Closed）全部通过，最终以 `0` P0 / `0` P1 签发 `FINAL_AUDIT_VERDICT: PASS`。

---

## 五、诚实失效边界、三项非阻塞 P2 与左移治理的工程边界

把一套过度设计的三端实时改盘方案，一路砍成控制在 `<= 29 ms` 的单点 6 边界护栏，最需要守住的纪律是如实交代它做不到什么，绝不把它包装成跨语言万能守卫。这套 Base A 试点目前存在两类明确、公开的已知边界。第一类是**非 Python 语言的严格只读边界**：对于 JavaScript、TypeScript、TSX、Rust、Go、C/C++、Vue、SCSS 与 HTML 源码，离线 `--fix` 一律原样跳过并标明 `unsupported_for_autofix_readonly_only`，而 `check` 只读模式采取保守的整行注释检查策略，以确保在 JS 正则字符类、JSX 裸文本、Rust 生命周期与 CSS 无引号 `url(...)` 上保持零误报；如果未来需要在独立执行器的 `M2+` 阶段做真正跨语言的语义级注释体检，唯一合理的演进路径是直接链接在 Python 与 Rust 间共享同一套底层 C 文法表的 `tree-sitter`，绝不走双栈手写词法器回头路。

第二类是第四轮红审记录在案、刻意保留未过度打补丁的**三项非阻塞 P2 观察项**。**P2-1** 位于 `dispatch_prompt.py` 的 `--already-assembled --validate-only` 路径：若预拼装提示词按 `default` 生成（未嵌入契约行），调用方显式传入 `--comment-policy strict-no-new` 或 `allow` 时当前返回 `ok: true` 且 `comment_policy_injected: false`，尚未将非默认契约行缺席判为报错。**P2-2** 位于直接 CLI 调用 `comment_guard.py --base UNBORN` 场景：绕开 `quality_ledger.py` 时，底层 `git diff` 或 `git ls-files` 的非零退出码尚未立即 Fail-Closed（正常 `--base <rev>` 与 `quality_ledger.py` 全路径均已 Fail-Closed）。**P2-3** 位于 Rust 只读扫描的嵌套块注释深度统计：`s.count("/*") - s.count("*/")` 遇到人工构造的 `/*/` 会算出净深度 `0`（严格只读、零写盘风险）。整套工具也尚未在超 `100 MB` 二进制 diff 或无 `--base` 的非 Git 目录中验证。

回头复盘这次从“1 核 3 端实时剥离”到“Base A 单点 6 边界收敛”的完整折返，我对多 Agent 工程里“左移”二字有了比之前清醒得多的边界感。**左移治理只有在同时满足只读无副作用、不割裂模型上下文视图、存在独立于自身之外的真编译器或 Schema 裁决器时，才产生正向工程杠杆**。只要一道护栏开始在多轮编码中途静默改写磁盘字节、开始靠关键词正则去猜用户的自然语言意图、或者开始用自己手写的词法器给自己批改零偏移证明，把它继续往前左移就只会成倍放大上下文撕裂、隐蔽毁码与长期双栈维护税。相比急着写下第一行代码，在动工前花一轮零历史异构盲审把过度设计砍掉七成，再在收尾单点把剩下三成磨过四轮红方对抗，才是高密度 AI 工程体系里真正省钱也省命的做法。
