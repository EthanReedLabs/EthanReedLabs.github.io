---
title: "从 L3 工程控制系统到 L4 自编译工程操作系统：5.5 天 / 134 单实网前后实证对照"
subtitle: "当多 Agent 控制面跨过“人手写规则 + 事后复盘”的 L3 瓶颈，我如何把高频缺陷编译成 0-Token Recipe CLI、用双向棘轮与盲测留出集锁死防退化边界，并在 5.5 天 / 134 单实网前后对照里，诚实呈现流式 EOF 暴降 99.6% 与 FPY 波动及单次长上下文冷重算两类未达预期项"
description: "当多 Agent 控制面跨过“人手写规则 + 事后复盘”的 L3 瓶颈，我如何把高频缺陷编译成 0-Token Recipe CLI、用双向棘轮与盲测留出集锁死防退化边界，并在 5.5 天 / 134 单实网前后对照里，诚实呈现流式 EOF 暴降 99.6% 与 FPY 波动及单次长上下文冷重算两类未达预期项"
lang: "zh"
slug: "l3-to-l4-empirical-before-after"
translationKey: "sulde-series-10"
pubDate: 2026-12-31
series: "三层写隔离控制面与 Sulde 工程实录"
seriesOrder: 10
tags:
  - "L4自编译OS"
  - "配方编译器"
  - "盲测留出集"
  - "双向棘轮"
  - "实证对照"
author: "EthanReedLabs"
readingTimeMinutes: 21
draft: false
heroImage: "/images/posts/p10-fig1-l3-control-to-l4-self-compiling-os-styleC.png"
---

> **公开抽象与实证基线**：延续本系列脱敏规范，我将本地私有控制面目录统一抽象为 `.harness/`，并将全部业务仓库按工程职责匿名抽象为控制面仓、旁路插件仓、公开静态博客仓、6 层嵌入式硬件仓、Web 业务门户仓与上游编排器仓。全文全部指标与前后对照均直接由离线只读脚本零口算汇总自 `2026-12-25 22:23`（UTC+8，遥测 `#200`）封存的 Before 基线，以及此后至 `2026-12-31` 约 `5.5` 个自然日（实跑跨度 `4.99` 天、遥测 `#201` 至 `#334` 共 `134` 单，达到原定 `>= 30` 样本门槛的 `4.5x`，外加 `2026-12-26` 至 `12-30` 共 `5` 个完整北京时间日的质量 FinOps 账本：`124` 单结案、`460` 个会话、`17,708` 次模型调用与 `3,524.59M` 总 Token）的一手实网档案。前序防注释 `6` 边界与 `5` 把硬尺子双异构盲审见[第 8 篇（当左移硬拦截变成过度设计）](/zh/posts/when-shift-left-guardrails-overfire/)与[第 9 篇（零领域经验防被 AI 牵着走）](/zh/posts/five-rulers-and-dual-blind-audit/)，本文不再重复展开。

---

## 一、Before 基线封存与 L3 控制系统的结构上界

截至 `2026-12-25 22:23`（北京时间，遥测台账第 `#200` 行封存快照），我的多 Agent 研发体系已经建成了完整的 L3 工程控制系统：它有常驻微内核、三档异构角色矩阵、零历史 `Gate 2` 独立盲审、左移 `pre-audit` 门禁以及跨项目质量 FinOps 账本。可只要把这组封存的 Before 基线数字平铺在桌面上，L3 架构的结构性上界立刻一览无余。在 `12-25` 切面当天，全厂结案 `33` 单，首轮一次通过率（`FPY`）仅 **`51.5%`**（`17/33`），全天消耗 `4,616` 次模型调用与 `831.9M` 总 Token；尽管表面 KV 缓存命中率高达 `94.89%`，真正产生边际成本的非缓存消耗仍达到 **`52.44M`**（单结案均摊 **`1.59M`**）。同一天，底层转录日志里的原始结构化流式 `EOF` 高达 **`846`** 次，剔除成对重试回声后的真实独立 `EOF` 仍有 **`466`** 次，而手工台账只记了 **`18`** 次，同期 `503/429` 限流仅 `1` 次；把视野拉长到整个 `#1` 至 `#200` 历史基线（`19.08` 天、`200` 单），三档异构 `role_matrix` 的 `181` 单里返工率高达 **`49.72%`**（`90/181`，约 `49.7%`），单任务平均拉起 **`2.65`** 个子代理（峰值 `7` 个），手工台账里的 `EOF` 涉事任务占比达到 **`13.5%`**（`27/200`），而仓内已编译落盘的 `0-Token Recipe CLI` 数量严格为 **`0`**。

这组数字暴露出 L3 工程控制系统的两重硬瓶颈。第一重瓶颈是**“人工打补丁式治理”必然推高系统熵增**：在 L3 形态下，每次线上踩坑或红审抓出共性缺陷，我都靠人工把教训写成一段新提示词或一个新检查脚本。长期累积下来，截至 `12-29` 瘦身前峰值（`#305` 只读体检），控制面运行态同步的 Python 代码已膨胀到 **`37`** 个文件、**`35,494`** 行（其中甚至夹带了 `14` 个被误同步进运行态的 `test_*.py` 单测文件，合计 `11,738` 行），逼近甚至越过 `28,200` 行的维护红线；与此同时，常驻上下文余量被挤压到百字节级别，每加一条自然语言叮嘱都在稀释模型注意力。

第二重瓶颈是**反馈回路缺了“编译层”与“双向锁”**：L3 能发现缺陷，却没有把高频重复的机械检查自动编译为参数化、零 Token、可独立回放的确定性 CLI；即使人工写了新门禁，也缺少覆盖正反盲测案例的留出集与同时约束“精度不跌、延迟不超、代码体积不涨”的双向棘轮，更缺少阻断大语言模型在汇报里靠口算凑总账的前置硬闸门。要把这套控制面真正推向 L4 自编译工程操作系统，我必须把「遥测账本 -> 模式挖掘与 0-Token Recipe 编译 -> 合成盲测留出集与锦标赛评优 -> 双向复杂度与标量棘轮 -> 零口算 `facts.json` 前置闸门」连成一条闭环流水线，再用真实生产工作负载跑出前后对照账，既验收真收益，也公开清点所有未达预期项。

---

## 二、L4 自编译闭环的四连环架构与两项核心硬化切片

### 2.1 从遥测账本到 0-Token Recipe CLI：模式挖掘编译与淘汰备选代价

故障现场极其具体：在 `12-25` 前后的多仓高频交付中，大量重复返工集中爆发在三类机械检查上——双语技术稿与衍生文件之间的规格漂移和哈希守恒失配（`spec_drift`）、JSON Schema 与命令行边界参数的契约破裂（`schema_contract`），以及提审前漏跑或漏报靶向单测证据（`missing_test`）。L3 阶段每遇到一次这类缺陷，高阶 `gemini-4-neon-xhigh` 红审就要重读整包文件、耗掉数十万 Token 写驳回意见，再派实施 Worker 重跑一轮；更糟的是，同类机械问题隔天换个仓库又原样复发。

底层机制的破局点，在于把 `.harness/telemetry.tsv` 改造成编译器前端的输入语料。我落地了纯标准库离线挖掘与编译管线 `trace_to_tool.py`，对 `285` 行历史遥测（`281` 行成功结案）按统一仓库别名表与工作流分类器做归并聚合，仅保留出现频次 `>= 3` 的高频模式（共挖出 **`27`** 条候选模式），再按 `roi_score = freq * (1.0 + 0.35 * avg_swarms + 0.5 * retry_rate + 0.25 * eof_rate)` 给高频、高并发、高返工且高断流的模式打分排序，把排名前 **`3`** 的跨仓高回报缺陷簇（对应 `27` 条候选中的第 `#1`、`#2` 与 `#5` 位）编译落盘为纯离线、零 Token、只读安全的确定性 CLI 配方：覆盖 `14` 次历史交付的 `spec_drift_conservation_gate`（均值并发 `3.29`、返工率 `50.0%`、断流率 `7.14%`、`roi_score = 33.87`，进程内 `8.22 ms` / 冷启动 `115.1 ms`）、覆盖 `11` 次的 `missing_test_evidence_gate`（均值并发 `4.09`、返工率 `63.64%`、断流率 `27.27%`、`roi_score = 31.0`，进程内 `20.25 ms` / 冷启动 `139.9 ms`）与覆盖 `10` 次的 `schema_contract_boundary_gate`（均值并发 `3.3`、返工率 `30.0%`、断流率 `10.0%`、`roi_score = 23.3`，进程内 `9.90 ms` / 冷启动 `127.3 ms`）。

在架构定型前，我先后淘汰了两条看似更“自动化”的备选路线。第一条备选是让大语言模型按需动态生成一次性检查脚本并直接执行；代价是每次都要重付模型推理费用、脚本口径飘忽不定，且在未过审计前极易把有缺陷的正则或静态豁免带入主干。第二条备选是允许编译出的配方自动修改业务仓库文件做“一键自愈”；代价是把只读验证门禁变成了不可控的隐式写者，一旦误判就会破坏工作区或与宿主沙箱冲突。最终收敛的 L4 配方全部锁死 `zero_token: true`、`read_only_safe: true`、纯 ASCII Schema 键名与 `fail_closed` 前置检查，失败只返回非零退出码与纯 ASCII JSON 诊断报告，绝不触碰业务仓任何字节。

下面这段 `83` 行纯标准库 Python 切片还原了模式挖掘排序与纯 ASCII `recipe-spec-v1` 编译校验核心，对非字符串或布尔冒充标识符/整数、负数指标、非有限浮点以及调用方传入的嵌套非 ASCII 前置检查键名全部执行 Fail-Closed 拦截；其显式失效边界在于：它只负责从结构化遥测中提取高频可复用模式并生成只读规格，无法替代领域专家为开放式新需求编写语义断言。

```python
from __future__ import annotations

import math
from collections.abc import Mapping, Sequence

_ASCII_ID = frozenset("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_")


def _is_ascii_key(key: str) -> bool:
    return bool(key) and (key[0].isalpha() or key[0] == "_") and all(ch in _ASCII_ID for ch in key)


def _bad_ascii_keys(node: object, path: str = "$") -> list[str]:
    if isinstance(node, Mapping):
        bad = [f"{path}.{k!r}" for k in node if not isinstance(k, str) or not _is_ascii_key(k)]
        for k, v in node.items():
            bad.extend(_bad_ascii_keys(v, f"{path}.{k}"))
        return bad
    if isinstance(node, list):
        return [b for i, item in enumerate(node) for b in _bad_ascii_keys(item, f"{path}[{i}]")]
    return []


def mine_recipe_candidates(rows: Sequence[Mapping[str, object]], min_frequency: int = 3, top_k: int = 3) -> list[dict[str, object]]:
    if isinstance(rows, (str, bytes)) or not isinstance(rows, Sequence):
        raise TypeError("rows must be a sequence of mappings")
    if isinstance(min_frequency, bool) or not isinstance(min_frequency, int) or min_frequency < 1:
        raise ValueError("min_frequency must be int >= 1")
    if isinstance(top_k, bool) or not isinstance(top_k, int) or top_k < 1:
        raise ValueError("top_k must be int >= 1")
    buckets: dict[str, dict[str, float]] = {}
    for row in rows:
        if not isinstance(row, Mapping):
            raise TypeError("each row must be a mapping")
        raw_pid, raw_rt = row.get("pattern_id"), row.get("redteam")
        if not isinstance(raw_pid, str) or not _is_ascii_key(raw_pid.strip()):
            raise ValueError(f"invalid pattern_id: {raw_pid!r}")
        if not isinstance(raw_rt, str) or raw_rt.strip().lower() != "pass":
            continue
        retries, eofs, swarms = row.get("retries", 0), row.get("eofs", 0), row.get("swarms", 1)
        for name, val in (("retries", retries), ("eofs", eofs), ("swarms", swarms)):
            if isinstance(val, bool) or not isinstance(val, int) or val < 0:
                raise ValueError(f"{name} must be non-negative int")
        if swarms < 1:
            raise ValueError("swarms must be >= 1")
        acc = buckets.setdefault(raw_pid.strip(), {"freq": 0.0, "rework": 0.0, "eof_hit": 0.0, "swarms": 0.0})
        acc["freq"] += 1.0
        acc["rework"] += 1.0 if retries >= 1 else 0.0
        acc["eof_hit"] += 1.0 if eofs >= 1 else 0.0
        acc["swarms"] += float(swarms)
    ranked: list[dict[str, object]] = []
    for pid, acc in buckets.items():
        freq = int(acc["freq"])
        if freq < min_frequency:
            continue
        retry_rate, eof_rate, avg_swarms = round(acc["rework"] / freq, 4), round(acc["eof_hit"] / freq, 4), round(acc["swarms"] / freq, 2)
        roi_score = round(freq * (1.0 + 0.35 * avg_swarms + 0.5 * retry_rate + 0.25 * eof_rate), 2)
        if not math.isfinite(roi_score):
            raise ValueError("non-finite roi_score")
        ranked.append({"pattern_id": pid, "frequency": freq, "retry_rate": retry_rate, "eof_rate": eof_rate, "avg_swarms": avg_swarms, "roi_score": roi_score})
    ranked.sort(key=lambda x: (-float(x["roi_score"]), -int(x["frequency"]), str(x["pattern_id"])))
    return ranked[:top_k]


def compile_recipe_spec(candidate: Mapping[str, object], defect_category: str, extra_prechecks: Sequence[Mapping[str, object]] = ()) -> dict[str, object]:
    if not isinstance(candidate, Mapping) or isinstance(extra_prechecks, (str, bytes)) or not isinstance(extra_prechecks, Sequence):
        raise TypeError("candidate must be a mapping and extra_prechecks a sequence")
    raw_pid = candidate.get("pattern_id")
    if not isinstance(raw_pid, str) or not isinstance(defect_category, str):
        raise ValueError("pattern_id and defect_category must be str")
    pid, cat = raw_pid.strip(), defect_category.strip()
    if not _is_ascii_key(pid) or not _is_ascii_key(cat):
        raise ValueError("pattern_id and defect_category must be ASCII identifiers")
    if any(not isinstance(c, Mapping) for c in extra_prechecks):
        raise TypeError("each extra_precheck must be a mapping")
    spec: dict[str, object] = {
        "schema_version": "recipe-spec-v1", "pattern_id": pid, "defect_category": cat, "zero_token": True, "read_only_safe": True,
        "idempotent_prechecks": [{"check_id": "zero_pyc_hygiene", "fail_closed": True}, *(dict(c) for c in extra_prechecks)],
        "rollback_hooks": [{"hook_id": "noop_readonly_guard", "read_only_safe": True}],
    }
    if _bad_ascii_keys(spec):
        raise ValueError("non-ASCII schema key detected")
    return spec
```

### 2.2 双向棘轮、合成盲测留出集与零口算 `facts.json` 前置闸门

故障现场出现在控制面自身持续演进之后：随着新门禁与报表脚本不断累加，我通过只读体检发现运行态 Python 代码已涨至 **`37`** 个文件、**`35,494`** 行（其中 `14` 个被误同步进运行态的 `test_*.py` 占了 `11,738` 行），与此同时，多起红审驳回暴露出大语言模型在撰写实证报告时频繁出现行号越界、加总口算错误以及留存占位词的问题。更危险的是，在某次硬件 Stage 0 复核中，脚本内一条静态豁免直接掩盖了铜皮与地焊盘短路的风险，直到红方第二轮盲审才将其拦下。

底层机制由三把互相咬合的确定性锁组成。第一把是**合成盲测留出集与锦标赛防篡改评优**（`.harness/heldout/`）：我构造了 `22` 条覆盖 `3` 条 Recipe（各 `6` 条正反样本）与 `comment_guard`（`4` 条）的合成盲测用例，连续 `3` 轮重复执行要求准确率严格保持 **`100.0%`** 且漂移为 **`0.0%`**；锦标赛评优脚本 `tournament_eval.py` 强制锚定可信基线提交并封锁断言数倒退（`forbid_assertion_reduction: true`，由基线 `253` 条升至 `260` 条），最终 `l4-recipes-v1` 以 **`87.556`** 分击败基线 **`71.5`** 分晋级。第二把是**双向棘轮**（`.harness/ratchet/`）：`scalar_baseline.json` 锁死精度下界与延迟上界（`comment_guard` `<= 50 ms` 实测 `29.0 ms`、`pre-audit` `<= 500 ms` 实测 `120.0 ms`、三条 Recipe 冷启动 `115.1–139.9 ms` 远低于 `500 ms` 预算），而 `py_complexity_baseline.json` 从反方向死锁代码体积与结构熵——先将 `14` 个误同步单测剥离运行态并拆分巨石模块，把运行态 Python 净减 **`-12,205`** 行（由 `37` 文件 `35,494` 行瘦身至 **`25`** 文件 **`23,289`** 行，现网最新稳态为 **`23,298 / 23,350`** 行上限，`runtime_test_files == 0`），并将 `5` 个核心大文件的行数与 AST 语句数写入棘轮基线。第三把是**零口算 `facts.json` 前置闸门与冻结提交快通道**：`quality_ledger.py pre-audit` 在提审前自动核验 `<TRACE_DIR>/facts.json` 的每条文件行号范围、占位符清零与 `totals_checks` 布尔一致，并在零改码快进发布场景启用 `frozen-release-check`（单次仅耗时 **`57 s`** 且 `fallback_to_full_gate2 = false`），避免把高阶红审算力浪费在重复重审已冻结提交上。

我在这里淘汰了两条常见但极易被刷分的备选方案：一条是只盯准确率、不锁运行态行数与断言数的单向评分表，它会放任“靠删旧测试或堆几千行补丁刷分”的退化合并；另一条是在验证脚本里允许加静态豁免开关，它已经用真实的硬件短路逃逸证明了“豁免口子一旦留出就会变成盲区”。下面这段 `83` 行纯标准库 Python 切片同时实现了双向棘轮校验器与 `facts.json` 离线前置闸门；它的明确失效边界在于，代码只保证引用行号真实存在且声明的加总检查全部为真，无法替人类判断上游原始统计口径是否选错了分母。

```python
from __future__ import annotations

import math
import re
from collections.abc import Mapping

_PLACEHOLDER_RE = re.compile(r"\b(?:" + "|".join(("TB" + "D", "TO" + "DO", "FIX" + "ME")) + r")\b", re.IGNORECASE)
_REF_RE = re.compile(r"^(.+?):(\d+)(?:-(\d+))?$")
_BOOL_KEYS = ("ok", "passed", "equal", "match")


def _finite(val: object, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(float(val)):
        raise ValueError(f"{name} must be finite")
    return float(val)


def _nonneg_int(val: object, name: str) -> int:
    if isinstance(val, bool) or not isinstance(val, int) or val < 0:
        raise ValueError(f"{name} must be non-negative int")
    return val


def evaluate_bidirectional_ratchet(baseline: Mapping[str, object], candidate: Mapping[str, object]) -> dict[str, object]:
    errors: list[str] = []
    if _finite(candidate.get("heldout_accuracy_pct"), "heldout_accuracy_pct") < _finite(baseline.get("heldout_accuracy_min_pct"), "heldout_accuracy_min_pct"):
        errors.append("heldout_accuracy_below_floor")
    if _finite(candidate.get("accuracy_drift_pct"), "accuracy_drift_pct") != 0.0:
        errors.append("nonzero_accuracy_drift")
    lat = _finite(candidate.get("avg_recipe_latency_ms"), "avg_recipe_latency_ms")
    if lat < 0.0 or lat > _finite(baseline.get("recipe_latency_budget_ms"), "recipe_latency_budget_ms"):
        errors.append("recipe_latency_budget_exceeded")
    if _nonneg_int(candidate.get("assertions_count"), "candidate.assertions_count") < _nonneg_int(baseline.get("assertions_count"), "baseline.assertions_count"):
        errors.append("assertion_count_reduced")
    if _nonneg_int(candidate.get("runtime_test_files"), "runtime_test_files") != 0:
        errors.append("runtime_test_files_nonzero")
    if _nonneg_int(candidate.get("synced_prod_loc"), "synced_prod_loc") > _nonneg_int(baseline.get("max_synced_prod_loc"), "max_synced_prod_loc"):
        errors.append("synced_prod_loc_exceeded")
    return {"ok": len(errors) == 0, "errors": errors}


def _find_placeholders(node: object, path: str = "$") -> list[str]:
    if isinstance(node, str):
        return [path] if _PLACEHOLDER_RE.search(node) else []
    if isinstance(node, Mapping):
        hits = [f"{path}.{k}" for k in node if isinstance(k, str) and _PLACEHOLDER_RE.search(k)]
        for k, v in node.items():
            hits.extend(_find_placeholders(v, f"{path}.{k}"))
        return hits
    if isinstance(node, list):
        return [h for i, item in enumerate(node) for h in _find_placeholders(item, f"{path}[{i}]")]
    return []


def verify_facts_ledger(payload: Mapping[str, object], file_line_counts: Mapping[str, int]) -> dict[str, object]:
    if not isinstance(payload, Mapping):
        raise TypeError("payload must be a mapping")
    errors: list[str] = [f"placeholder:{p}" for p in _find_placeholders(payload)]
    refs = payload.get("file_refs")
    if not isinstance(refs, list) or not refs:
        errors.append("missing_or_empty_file_refs")
    else:
        for idx, entry in enumerate(refs):
            m = _REF_RE.match(entry.strip()) if isinstance(entry, str) else None
            if not m:
                errors.append(f"invalid_file_ref:{idx}")
                continue
            rel, lo, hi = m.group(1), int(m.group(2)), int(m.group(3) or m.group(2))
            max_ln = file_line_counts.get(rel)
            if not isinstance(max_ln, int) or isinstance(max_ln, bool) or max_ln < 1:
                errors.append(f"missing_file:{rel}")
            elif not (1 <= lo <= hi <= max_ln):
                errors.append(f"line_out_of_range:{rel}:{lo}-{hi}>{max_ln}")
    tc = payload.get("totals_checks")
    if not isinstance(tc, Mapping) or not tc:
        errors.append("missing_or_empty_totals_checks")
    else:
        for k, v in tc.items():
            keys = [bk for bk in _BOOL_KEYS if isinstance(v, Mapping) and bk in v]
            if v is True or (keys and all(v[bk] is True for bk in keys)):
                continue
            errors.append(f"totals_check_failed:{k}")
    return {"ok": len(errors) == 0, "errors": errors}
```

![L3 工程控制系统与 L4 自编译工程操作系统闭环架构对照](/images/posts/p10-fig1-l3-control-to-l4-self-compiling-os-styleC.png)

---

## 三、5.5 天 / 134 单实网前后对照账本：真正的突破在哪里

在进入数据对照前，我先交代一条时间口径上的实话：原计划在封存 Before 基线后等待满 `7` 个自然日再结案复盘，但截至 `2026-12-31` 收口时刻，真实自然日跨度约为 **`5.5`** 天（从 `2026-12-25 22:23` 切点至 `2026-12-31`，遥测实际运行跨度为 `4.99` 个活跃日，覆盖 `2026-12-26` 至 `12-30` 共 `5` 个完整北京时间日的质量 FinOps 账本）。虽然自然日略短于 `7` 天，但窗口内已累计完成 **`134`** 单真实多仓交付（遥测 `#201` 至 `#334`），达到原定 `>= 30` 样本下限的 **`4.5x`**，横跨控制面、旁路插件、公开静态博客、Web 门户、上游编排器与 6 层嵌入式硬件六条业务线，已具备充分的实证统计效力。

| 实证维度 | Before 基线（`12-25` 切面 / `#1..#200`） | After 全窗（`#201..#334` / `12-26..30`） | L4 稳态后 `3` 日（`12-28..30`） | 实证定性 |
| :--- | :---: | :---: | :---: | :--- |
| **样本与跨度** | 单日 `33` 单 / 历史 `200` 单（`19.08` 天） | `134` 单（`4.99` 活跃天）/ `5` 日账本 `124` 单 | `57` 单（`8 + 26 + 23`） | 样本达标 `4.5x`，自然日 `~5.5` 天 |
| **单日真实结构化 `EOF`** | `466`（原始 `846`，手工仅 `18`） | `5` 日共 `651`（`534 -> 111 -> 0 -> 2 -> 4`） | 均值 **`2.0`/天**（总计 `6`） | **核心突破**：日均暴降 **`99.6%`** |
| **高异常会话与失败浪费** | `12-25` 切面高异常空烧持续累积（`12-25` 全日 `28` 个 / `10.77M`） | `5` 日 `40` 个 / `35.60M`（`12-26` 过渡峰值 `19` 个 / `24.38M` 即 `30.2%`），直接失败 `8.476M` | **`0` 个** / `0.00M`（失败 `0.023M`） | **核心突破**：高异常空烧清零 |
| **`503/429` 限流错误** | `1` 次 | **`0` 次**（`17,708` 次调用全窗） | **`0` 次**（`5,912` 次调用） | **稳定清零** |
| **单任务平均子代理数** | `2.65`（峰值 `7`） | **`1.19`**（峰值 `4`，`-55.1%`） | `1.00 / 1.00 / 1.04` | **核心突破**：爆炸半径腰斩 |
| **手工台账 `EOF` 任务率** | `13.5%`（`27/200`，总计 `42` 次） | **`4.48%`**（`6/134`，总计 `11` 次） | `2` 次（`12-30` 为 `0`） | 任务级断流率下降 **`66.8%`** |
| **非缓存消耗 / 结案单** | `1.59M`（`52.44M / 33`） | `1.81M`（`223.99M / 124`，受 `12-26` 拖累） | **`1.39M`**（`1.24 / 1.38 / 1.45M`） | 稳态较基线降 **`12.6%`**，较峰值降 `45.1%` |
| **首轮直过率（`FPY`）** | 单日 `51.5%` / `role_matrix` 返工 `49.72%` | `5` 日 `56.45%` / `role_matrix` 返工 `45.74%` | `75.0% -> 53.8% -> 47.8%` | **未达 `70%` 目标**，硬物理任务拉低 `12-30` |
| **红审 `P0` 拦截数** | 依赖人工与红审事后拦截 | `110` 轮审计共 `19` 个 `P0`（`4 / 14 / 1 / 0 / 0`） | `12-29..30` `45` 轮审计 **`0` 个 `P0`** | **核心突破**：严重缺陷左移收敛 |
| **L4 编译资产与体积** | `0` 条 Recipe / 瘦身前峰值（`12-29` `#305`）`37` 文件 `35,494` 行 | `3` 条 0-Token Recipe / `22/22` 盲测 `100.0%` | **`25` 文件 `23,298 / 23,350` 行** | 净瘦身 **`-12,205`** 行，`0` 运行态单测 |

把这张账本拆开看，L4 升级真正兑现了四项硬核且不可伪造的工程突破。在 `12-26` 至 `12-30` 共 `110` 轮扫描的独立审计中，结构化缺陷聚类一共记录 `19` 个 `P0` 与 `84` 个 `P1`（合计 `103` 项）：`spec_drift` 占 `47` 项、`schema_contract` 占 `21` 项、`redaction_leak` 与 `env_guardrail` 各 `14` 项、`visual_slop` 占 `5` 项、`missing_test` 与 `domain_physics` 各 `1` 项，`eof_truncation` 为 `0`，这直接印证了先编译 `spec_drift` 与 `schema_contract` 的杠杆优先级。第一项也是最陡峭的突破，是**流式 `EOF` 与高异常空烧的断崖式坍塌**。切点前后的 `12-25`（`466` 次真实去重 `EOF`）与 `12-26`（`534` 次、`19` 个高异常会话烧掉 `24.38M` 非缓存即 `30.2%`，单次失败调用直接浪费 `7.851M`）仍是旧惯性峰值；随着单任务并发收紧、文件切片读写与 L4 前置闸门在 `12-27`（`111` 次）落地，到了 `12-28`、`12-29` 与 `12-30` 连续三个完整交付日，真实结构化 `EOF` 骤降至 **`0`、`2`、`4`** 次（日均 `2.0` 次，较基线 `466` 次暴降 **`99.6%`**），高异常会话数连续三天归零（`0 / 0 / 0`），直接失败调用的非缓存浪费从 `7.851M` 跌到 `0.000M`、`0.003M` 与 `0.020M`，且整 `5` 天 `17,708` 次调用里 `503/429` 限流严格保持 **`0`** 次。

第二项突破是**子代理扇出与任务爆炸半径的实质性压缩**。在 Before 的 `#1..#200` 阶段，单任务平均拉起 `2.65` 个子代理（峰值 `7` 个），多路并发叠加长上下文正是诱发流式断链的主因；进入 `#201..#334` 后，依托单任务单干净 Worker 约束与任务拆棒纪律，单任务均值子代理数压低到 **`1.19`** 个（下降 **`55.1%`**，峰值 `4` 个），手工台账里的 `EOF` 涉事任务占比同步从 `13.5%` 降至 **`4.48%`**（下降 `66.8%`）。

第三项与第四项突破集中在**边际成本回落、严重缺陷收敛与控制面自瘦身**。虽然 `12-26` 的剧烈动荡把 `5` 日均值单任务非缓存成本拉高到 `1.81M`（`223.99M / 124`），但剥离过渡期看稳态后三天（`12-28..30`），单结案非缓存消耗稳定落在 `1.24M`、`1.38M` 与 `1.45M`（三天均值 **`1.39M`**，较 `1.59M` 基线下降 **`12.6%`**，较 `12-26` 峰值 `2.53M` 下降 **`45.1%`**）；与此同时，红审 `P0` 拦截数从 `12-26` 的 `4` 个、`12-27` 的 `14` 个收敛至 `12-28` 的 `1` 个，并在 `12-29`（`26` 轮）与 `12-30`（`19` 轮）合计 **`45`** 轮独立盲审中保持 **`0` 个 `P0`**。在控制面本体侧，双向复杂度棘轮倒逼出一轮真减法：运行态 Python 由 `37` 文件 `35,494` 行压降至 `25` 文件 `23,289` 行（净削 **`-12,205`** 行，最新基线稳态 `23,298 / 23,350` 行，`0` 运行态测试文件），叠加零改码快进发布的 `57 s` `frozen-release-check` 轻量通道，交付底座首次实现“能力变强而体积变轻”。

![Before 基线（#200）与 After 窗口（5.5 天 / 134 单）实证对照计分板：突破项与未达预期项全景](/images/posts/p10-fig2-before-after-empirical-scoreboard-styleC.png)

---

## 四、诚实面对未达预期项：四道无法靠规则绕过的 L4 硬边界

如果只把流式 `EOF` 暴降 `99.6%` 与 `45` 轮审计零 `P0` 摆上台面，这篇实证就会退化成选择性报喜。把 `134` 单全量数据和 `12-29` 至 `12-30` 的离线回放基准摊平以后，我必须直面四项明确未达预期（`BELOW_TARGET`）或暴露 L4 硬边界的真实短板，每一项都有一手日志与量化归因支撑。

| 未达预期项 | 原定预期目标 | 真实实测与回放结果 | 底层工程根因 |
| :--- | :---: | :---: | :--- |
| **`FPY` 波动与 `12-30` 回落** | 单日 `FPY >= 70.0%` | `5` 日均值 `56.45%`；`12-30` 全日跌至 **`47.8%`**（`11/23`，含 `12` 例返工与 `#321`/`#330`）；午间 `39` 单回放（`19` 返工）`P0-1` 仅 `53.8% -> 61.5%` / `51.3% -> 56.4%`（`BELOW_TARGET`） | 午间回放 `19` 例返工中 `6/19`（`31.6%`）为纯 ECAD/MCAD/STEP 物理几何返工；全天 `12-29..30` 共 `49` 单 `24` 返工，含 `3` 单诚实触发红审两轮上限阻断（`#301`、`#321`、`#330`） |
| **高上下文单派冷重算** | `>= 100K` 冷重算 `-60%`、缓存命中 `>= 94.5%` | `12-29` 实测 `51` 次 `>= 100K` 冷重算（`#301` 单派飙至 `348.9K`）；`P0-2` 代码仅削 `19.6%`（`10/51`）、命中率 `92.68% -> 93.20%`（`BELOW_TARGET`） | 全部 `41` 次（`>= 50K`）/`32` 次（`>= 100K`）Worker 冷重算发生在单次派单内部（`multi_dispatch = 0`），派前阈值无法在回合中途拆棒 |
| **`3` 条 Recipe 覆盖边界** | 用编译配方吞掉大部分返工 | `3` 条已编译配方仅覆盖 `285` 行历史里 `35` 次直接模式（`14 + 10 + 11 = 12.3%`） | 只读文本/Schema/单测门禁天然只能拦截机械契约漂移，对开放域架构权衡与物理仿真无能为力 |
| **手工台账持续失真** | 制度硬化后手工登记趋于准确 | `12-26..30` 手工记 `9` 次 `EOF` 对照结构化 `651` 次（**`72.3x`** 偏差）；稳态 `12-28..30` 仍为 `2` vs `6`（`3.0x`） | 故障发生在子代理中途重试阶段，只要最终勉强收敛，人工结案摘要就会系统性漏记 |

第一项核心短板是 **`FPY` 剧烈波动以及 `2026-12-30` 全日跌至 `47.8%`（`11/23`）**。放宽到整个 After 窗口看，`role_matrix` 返工率确实从基线的 `49.72%`（`90/181`）小幅回落至 `45.74%`（`59/129`，改善 `3.98` 个百分点），`5` 日账本整体 `FPY` 也从 `51.5%` 升至 `56.45%`（`70/124`），但逐日曲线高度锯齿：`12-26` 为 `62.5%`、`12-27` 为 `54.3%`、`12-28` 冲上 `75.0%`、`12-29` 回落到 `53.8%`、`12-30` 全日再探底到 `47.8%`（全天 `12-29` 加 `12-30` 共 `49` 单、`24` 例返工，含 `12-29` 的 `#301` 与 `12-30` 的 `#321`、`#330` 共 `3` 单诚实触发红审两轮上限返回 `REJECT`）。为查明深因，我按 `12-30 19:04:28`（北京时间）截点抽取了当时已结案的 `39` 单回放队列（覆盖 `12-29` 全部 `26` 单与 `12-30` 截至 `#324` 的前 `13` 单，含 **`19`** 例返工、基线 `20/39 = 51.3%`，其中该截点内包含的两笔上限驳回是 `#301` 与 `#321`，而 `#330` 发生于当晚 `21:55:50` 属于全日账本）做逐单离线拆解，结果戳破了一个危险幻觉：`19` 例返工里有 **`6` 例（`31.6%`）**属于纯粹的 6 层硬件 PCB 铜皮间距、STEP 模型 Y 轴符号与原生 DRC 物理几何问题，另有 `4` 例属于常规逻辑与运维边界，`2` 例已由既有 `pre-audit` 覆盖。即便上线了零口算 `facts.json` 与派单三类硬守卫（`P0-1`），严格可完全消除的返工转化率也只有 `2/19`，仅把 `FPY` 从 `53.8%` 抬到 `61.5%`（`12-29`）或从 `51.3%` 抬到 `56.4%`（`39` 单回放队列），哪怕把全部 `5` 例部分受益任务算作上限也只到 `69.2%`，诚实定级为 `BELOW_TARGET`。这说明当任务重心切向硬物理与高难新设计时，软件卫生门禁无法代替领域原生仿真校验器。

第二项核心短板是**高上下文（`220K` 至 `348.9K`）单派冷重算逃逸**。在 `2026-12-29` 的纯编排器回放切片（`83` 个会话、`2,562` 次调用、基线缓存命中率 `92.68%`；剔除了全天账本 `2,586` 次调用 / `92.69%` 中额外计入的 `1` 个命令行会话，使 `orca_home` 拆分口径从 `54 -> 20` 与全日账本 `53 + 1` 严丝合缝）里，系统实测出现 **`51`** 次上下文 `>= 100K` 的冷重算（`cr == 0`，若放宽到 `>= 50K` 则是 `67` 次），分布为 `orca_worker` `32` 次、`orca_home` `16` 次与 `orca_subagent` `3` 次；就在同一天，编号 `#301` 的单次实施 Worker 自己滚到了 **`348.9K`** 上下文才撞上红审驳回。我原本预期把主会话硬换舱线从 `260K` 压低到 `220K`、冻结 `MEMORY.md` 写入并给 Worker 加上 `150K` 拆棒预警（`P0-2`）就能削掉 `60%` 冷重算并把缓存命中推回 `94.5%`，但历史回放直接给出了 `BELOW_TARGET`：全部 `41` 次（`>= 50K`）与 `32` 次（`>= 100K`）Worker 冷重算都发生在首次单派内部（`multi_dispatch = 0`），派前检查脚本根本来不及在任务中途插手，直接代码净效应仅削减 `19.6%`（`10/51`）、把缓存命中率从 `92.68%` 微抬至 `93.20%`；唯有把 `150K` 拆棒变成任务执行中途的真实检查点交接，上限模拟才能触达 `-74.5%` 冷重算与 `94.46%` 缓存命中。

第三与第四项边界同样明确：`3` 条已编译 0-Token Recipe 在 `285` 行历史遥测里仅直接匹配 `35` 次（**`12.3%`**），它们牢牢守住了文件守恒、Schema 边界与单测清点这三类重复底线，却绝无可能覆盖开放域架构权衡或硬件电磁兼容问题；而手工台账与底层转录日志之间的观测鸿沟在动荡期依然高达 **`72.3x`**（`12-26..30` 手工记 `9` 次对照结构化 `651` 次，稳态三天仍为 `2` 对照 `6` 即 `3.0x`）。不过，正是这两项旁路观测改造（`P1-1` 与 `P1-2`）在回放中达标甚至超标：`P1-1` 将 `34/83` 个子代理会话（`9.50M` 非缓存消耗）从主会话账桶精准剥离进 `orca_subagent`，把滞留监控唤醒次数从 `8` 次压至 `2` 次（`-75.0%`）且四类突围反例召回率保持 **`100.0%`（`4/4`）**；`P1-2` 将硬件误判进视觉缺陷的记录由 `3` 条清零（`5` 条精准归入 `domain_physics`），把 `4` 组碎片化仓库别名 `100.0%` 归并，实现了日报与周报零口径差。

---

## 五、从 L3 到 L4 的真实分界线与下一阶段工程边界

跑完这 `5.5` 天、`134` 单横跨六条业务线的真实前后实证，我彻底看清了 L3 工程控制系统与 L4 自编译工程操作系统的真实分界线。L4 绝不意味着系统可以摆脱人类约束自由改写自己，也绝不意味着加上几条脚本就能把 `FPY` 魔术般拉到 `100%`。真正把 L4 和 L3 区分开来的，是四件可审计、可复现的工程机制：**用离线编译器把重复缺陷从昂贵模型上下文卸载到毫秒级 0-Token CLI；用合成盲测留出集与双向棘轮同时锁住精度下界与代码体积上界，实现边进化边瘦身；用零口算 `facts.json` 前置闸门把数字与行号核对彻底交给确定性程序；以及用离线历史回放诚实定级每一项改动的 `MEETS_TARGET` 与 `BELOW_TARGET`，拒绝用平均数掩盖失效工况。**

这套现役 L4 底座自身依然带有四条清晰且公开的失效边界。第一，在执行层，`150K` Worker 拆棒目前仍依赖编排侧或任务内软检查点，宿主机运行时尚未提供强制回合中途断点截断，单派超长上下文的冷重算风险仍需靠拆小任务包前置化解。第二，在物理与硬件域，纯文本与 JSON 规则无法代替 KiCad 电气/布线规则校验与三维几何干涉仿真，硬件返工率下降必须依赖原生 CAD/EDA 工具链接入同一套确定性验真接口。第三，在时间维度上，本文结论建立在 `~5.5` 天 / `134` 单实跑之上，长周期季节性漂移与规则陈旧淘汰效率仍需留待 `30` 天窗口继续追踪。第四，全部已编译 Recipe 严格锁定为只读核验器，故意放弃自动改码权限；任何生产配置变更与跨仓合流仍需经由零历史独立盲审与人工最终拍板。守住这四条诚实边界，自编译系统才会在每一次迭代后变得更轻、更准、更可验证。
