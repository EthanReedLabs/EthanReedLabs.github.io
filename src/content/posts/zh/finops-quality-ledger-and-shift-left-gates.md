---
title: "手工遥测只记了 18 次 EOF，真实日志里藏着 466 次：多 Agent 工厂的四层去噪账本、49 ms 左移闸门与事件总线熔断"
subtitle: "为什么在多 Agent 研发工厂里“凭体感”与“手工记账”会系统性失真，以及我如何用四层去噪实证账本、49 ms 零 Token 蓝方提审前硬闸门与无损 WAL 游标事件总线熔断把 52.8% 的首轮直过率推向确定性工程"
description: "为什么在多 Agent 研发工厂里“凭体感”与“手工记账”会系统性失真，以及我如何用四层去噪实证账本、49 ms 零 Token 蓝方提审前硬闸门与无损 WAL 游标事件总线熔断把 52.8% 的首轮直过率推向确定性工程"
lang: "zh"
slug: "finops-quality-ledger-and-shift-left-gates"
translationKey: "sulde-series-07"
pubDate: 2026-12-25
series: "三层写隔离控制面与 Sulde 工程实录"
seriesOrder: 7
tags:
  - "FinOps账本"
  - "质量左移"
  - "四层去噪"
  - "事件总线熔断"
  - "可观测性"
author: "EthanReedLabs"
readingTimeMinutes: 19
draft: false
heroImage: "/images/posts/p07-fig1-four-layer-observability-gap-styleC.png"
---

> **公开抽象与实证基线**：延续本系列脱敏规范，我将本地私有控制面目录统一抽象为 `.harness/`，并将具体业务仓库匿名为按职责划分的功能域标签（硬件 PCB 仓、Web 前端仓、后端鉴权仓、公开静态博客仓、技术评测题库仓、控制面脚本仓、旁路插件仓与知识库仓）。全文数据均直接核验自 `2026-12-25`（UTC+8）经独立零历史红方盲审通过的两份一手真值落盘：单日与 7 日质量 FinOps 实证账本（`36` 单结案、`152` 个会话、`5,061` 次模型调用与 `37` 份红审报告），以及针对开源多 Agent 编排器 `stablyai/orca`（`70e90fed`）的只读源码取证与自研编排器事件总线熔断契约草案。前序常驻上下文瘦身与插件交错 A/B 门禁见[第 6 篇（三层微内核按需路由与 7 轮交错帕累托 A/B 门禁）](/zh/posts/microkernel-routing-and-pareto-ab-gate/)。

---

## 一、为什么多 Agent 工厂里的“体感”和“手工记账”一定会系统性撒谎

把多 Agent 研发体系连续跑进十余个仓库的高频交付以后，最危险的盲区往往源于管理者对整条产线的成本与稳定性产生错觉。到了 `2026-12-25`（北京时间，按严格 `[00:00:00, +24h)` BJT 窗口切片）收尾盘点时，我手头一共有 **`36`** 单结案任务分布在 **`12`** 个工作线里，涵盖前端重绘、后端鉴权升级、硬件 PCB 设计、公开静态站点发布、知识库精选与控制面加固。如果只看结案总览里的独立 `Gate 2` 红审最终通过率，数字是极其体面的 **`36/36`（`100.0%`）**；如果只翻我自己维护的手工遥测台账 `.harness/telemetry.tsv`，整天登记在案的流式 `unexpected EOF` 异常只有 **`18`** 次，看起来整套工厂运转得相当平顺。

但只要把单日真实的底层模型调用转录日志全部摊开重算，这层平顺表象立刻崩塌。首轮一次通过率（`FPY`）实际只有 **`19/36`（`52.8%`，精确 `52.78%`）**，意味着将近一半的任务（`17` 单）在最终过审前都经历了返工，累计触发 **`21`** 次重试；回看更长的 7 日滚动窗口，`127` 单结案任务的 `FPY` 同样徘徊在 **`69/127`（`54.3%`）**。更惊人的偏差出现在异常计数上：同一天底层 `152` 个会话（`150` 个编排器会话加 `2` 个命令行会话）的 **`5,061`** 次模型调用里，经过严格去噪后的真实独立流式 EOF 故障高达 **`466`** 次，手工台账里的 `18` 次低估了 **`25.9` 倍**。

手工台账之所以出现数量级失真，根源在于记账链路存在三重结构性漏斗。第一重漏斗是**记账主体与故障主体分离**：手工台账由主控在任务结案时回填，而流式中断大多发生在执行子代理（Worker）或审计子代理的回合中途；只要底层重试几次后勉强续上了输出，结案摘要里就不会留下任何痕迹。第二重漏斗是**高缓存命中率掩盖真实空烧**：当天 `5,061` 次调用的总吞吐高达 **`925.21M`** token（其中输入 `46.51M`、KV 缓存读取 `867.26M`、输出 `11.44M`），整体 KV 缓存命中率达到 **`94.9%`**（精确 `94.91%`），单看这个百分比很容易让人以为成本控制得很好；可真正产生边际费用的非缓存消耗（`input + output`）直接烧掉了 **`57.94M`**（单任务均值 **`1.61M`**），其中仅属于高异常会话（单会话出错 `>= 3` 次，共 `28` 个会话）的非缓存消耗就占了 **`10.77M`（`18.6%`）**，单次失败调用的直接非缓存浪费也有 **`3.50M`（`6.0%`）**。第三重漏斗是**红审“最终全绿”掩盖了大量低级机械返工**：`36/36` 的最终红审通过率背后，高阶 `gemini-4-neon-xhigh` 盲审当天实际上拦截了 **`36`** 项真实 P0/P1 缺陷（`P0 = 6`、`P1 = 30`），而其中超过八成都是本该在提审前用本地确定性脚本毫秒级拦下的数字核对偏差、接口字段契约漏洞与环境卫生问题。

把这三条偏差叠在一起，就能看清多 Agent 工厂进入规模化交付后的真正瓶颈：**缺乏全自动去噪账本时，我既不知道钱究竟烧在有效深耕还是失控重试上，也不知道昂贵的高阶红审究竟是在把关架构风险，还是在替低级机械疏漏做人工校验**。要摆脱凭体感运营，必须按顺序打通三环：先建四层去噪实证账本还原真账，再把高频红审缺陷编译成 `49 ms` 的零 Token 左移硬闸门，最后在编排器层彻底封堵导致失控长会话反复空转的事件总线盲区。

---

## 二、四层观测误差剖析：从 `18` 到 `1,041`，再到 `888` 与真实 `466`

### 2.1 为什么“全量扫描”如果不做结构化去噪，同样会撒谎

意识到手工台账 `.harness/telemetry.tsv` 漏记严重之后，我最初考虑过用一行轻量命令直接统计当天所有 `transcript.jsonl` 里出现 `"unexpected EOF"` 或 `"eof"` 的行数。这种粗放关键词扫描在 `2026-12-25`（对齐 `today-ledger.json` 快照时间点）跑出来的结果同样严重失真：仅匹配 `"unexpected EOF"` 就命中 **`1,041`** 行，其中除了 `881` 条结构化 EOF 记录外，还混杂了 **`160`** 行完全正常的非错误讨论正文（例如排查 EOF 方案或撰写文档时在对话正文里引用了错误字符串，单是 `audit-report.md` 专项核查就确认包含 `38` 行非错误状态的 `PLANNER_RESPONSE` 正文讨论）；若把关键词放宽到大小写不敏感的 `"eof"`，原始命中数更直接冲破 **`2,012`** 行。手工台账严重低估，裸关键词扫描又严重高估，两端误差都足以把工程决策带偏。

要拿到可审计的真值，必须把观测链路拆成严格递增精度的四个层级。第一层是**手工遥测台账**（`18` 次 EOF），只能反映人工或主控显式记得登记的极端停摆。第二层是**全量文本关键词扫描**（`1,041` 行 `"unexpected EOF"`，含 `160` 行非错误讨论正文，裸 `"eof"` 达 `2,012` 行），会把“讨论故障的对话”和“真正发生的传输故障”混为一谈。第三层是**仅提取结构化错误记录**，即严格按 UTC+8 日界窗口解析 JSONL，过滤掉全部非错误正文与 **`71`** 条属于正常工具执行报错的 `GENERIC(ERROR)` 记录（如文件不存在、命令返回非零），只保留 `type == "PLANNER_RESPONSE"` 且 `status == "ERROR"` 的失败模型回合，以及 `type == "ERROR_MESSAGE"` 的系统报错行，得到 **`888`** 条原始结构化错误记录。

真正关键的一刀切在第四层：**剔除成对重试回声（paired retry echo deduplication）**。翻看底层转录日志的相邻行结构后，我发现同一次流式中断往往会成对落盘两条相邻结构化记录——前一条是 `PLANNER_RESPONSE(status == "ERROR")`，带着本次失败调用真实消耗的 `input_tokens`、`cache_read_tokens`、`output_tokens` 与 `stream reading error: unexpected EOF`；紧随其后的下一条（`step_index == prev_step + 1`）则是系统补发的 `ERROR_MESSAGE`（`API error (attempt N): ...`）。如果两类记录都直接计数，单次故障就会被机械翻倍。最初版本的脚本曾只按 `<= 180 s` 时间窗去重，结果在独立红审首轮就被精准揪出缺陷：遇到流式耗时超过 `180 s` 才断链的长回合时，成对回声逃过了时间窗导致重复计数（例如某 20 次调用会话曾被误报超限）。升级为“优先按 `step_index == prev_step + 1` 相邻步号严格配对，缺失步号时回退 `<= 600 s` 时间窗，同时完整保留无前驱的独立 `request failed:` `ERROR_MESSAGE`”之后，单日精确剥离 **`422`** 条成对回声（`7` 日窗口更精确剥离 `1,106/1,106` 条相邻回声，实测最大跨度 `368.0 s`），最终还原出 **`466`** 次真实独立流式 EOF 故障。

| 观测层级 | 数据来源与过滤规则 | `2026-12-25` 实测值 | 误差方向与根因 |
| :--- | :--- | :---: | :--- |
| **L1 手工台账** | `.harness/telemetry.tsv` 结案手工登记 | `18` | **低估 `25.9×`**；仅记录引发主控注意的极端停摆，忽略中途重试 |
| **L2 裸关键词扫描** | 转录日志全文匹配 `"unexpected EOF"`（裸 `"eof"` 达 `2,012`） | `1,041` | **高估 `2.23×`**；由 `881` 条结构化行与 `160` 行正文讨论（含 `38` 行非错误 `PLANNER_RESPONSE`）混杂构成 |
| **L3 结构化错误提取** | 剔除 `71` 条 `GENERIC(ERROR)` 工具错与正文，仅计 `PLANNER_RESPONSE(ERROR)` + `ERROR_MESSAGE` | `888` | **高估 `1.91×`**；同一次断链产生的相邻重试回声被双计 |
| **L4 成对回声去重** | `step_index == prev_step + 1`（缺失回退 `<= 600 s`）剔除 `422` 条回声 | **`466`** | **真实独立流式 EOF 基线**；同期 `503/429` 限流为 **`0`**（7 日仅 `1` 次） |

### 2.2 真账揭示的两条反直觉规律：传输断链压倒限流，极少数失控会话吃掉半壁江山

四层去噪后的真实账本直接推翻了我之前靠体感形成的两个错误判断。第一个错误判断是把“任务偶发变慢或卡住”习惯性归咎于上游配额限流（HTTP `429` 或 `503`）。真实数据给出了近乎极端的对比：`2026-12-25` 单日 **`466`** 次结构化故障全部是流式传输 `EOF`，`503/429` 限流为 **`0`** 次；把视角拉宽到完整 7 日滚动窗口（`16,965` 次调用、`218.12M` 非缓存消耗），结构化 EOF 故障高达 **`1,216`** 次，而全部非 EOF 错误加起来只有 **`1`** 次。这意味着继续在提示词里堆叠限流退避话术完全打偏了靶子，真正需要治理的是长输出或长上下文触发的流式传输断链。

第二个错误判断是把“总 Token 消耗高”等同于“空烧浪费”。把当天 `152` 个会话按非缓存消耗与异常次数交叉排序后，画面立刻分明：全天非缓存消耗排第一的会话 `b642c2e5` 跑了 `362` 次调用、烧掉 `3.68M` 非缓存 token（总吞吐 `99.30M`），但结构化错误为 **`0`** 次，属于高密度有效交付；而排第二的会话 `6d542422` 在 `233` 次调用、消耗 `2.21M` 非缓存 token（总吞吐 `75.06M`）的过程中独自触发了 **`156`** 次 EOF，占当天全厂真实 EOF 的 **`33.5%`**。若把排前三的异常会话叠加起来（`6d542422` 的 `156` 次 + `fefc25b5` 的 `65` 次 + `30effb8f` 的 `18` 次，合计 `239` 次），仅 **`3`** 个失控长会话就制造了全天 **`51.3%`** 的异常；而全天发生过错误的会话一共只有 `38` 个，其中出错 `>= 3` 次的 `28` 个高异常会话合计消耗了 **`10.77M`** 非缓存 token，占当天全部非缓存支出的 **`18.6%`**。如果不把“高消耗高产出”与“高消耗高异常”在账本里拆开，盲目压缩单会话配额只会误伤正常工作线，却放任真正的失控重试继续空转。

![四层观测漏斗、长尾异常集中度与编排器观测通道割裂剖析](/images/posts/p07-fig1-four-layer-observability-gap-styleC.png)

下面这段 `81` 行纯标准库 Python 切片浓缩了四层账本里最核心的结构化去噪逻辑：它先拒绝非法的负值、`NaN`/`Inf` 或布尔回退窗口，再将 `GENERIC(ERROR)` 工具错误与非错误状态的 `PLANNER_RESPONSE` 正文讨论一刀剔除，区分传输 `eof` 与配额 `rate_limit`，最后优先按相邻 `step_index == prev_step + 1`（缺失步号时回退 `<= 600 s` 时间窗）精确剥离成对重试回声，并在任何未配对分支及时清空前驱缓存，完整保留无前驱的独立系统错误。

```python
from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone

EOF_MARKERS = ("unexpected eof", "stream reading error", "connection_closed", "stream idle timeout")
RATE_MARKERS = ("429", "503", "rate limit", "rate_limited", "resource_exhausted", "overloaded")


def _parse_utc(raw: object) -> datetime | None:
    if not isinstance(raw, str) or not raw.strip():
        return None
    text = raw.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    return dt.astimezone(timezone.utc) if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def extract_structured_error(record: Mapping[str, object]) -> tuple[bool, str | None]:
    etype = str(record.get("type") or "").strip().lower()
    status = str(record.get("status") or "").strip().upper()
    if etype == "generic":
        return False, None
    if etype == "planner_response":
        if status != "ERROR":
            return False, None
    elif etype != "error_message":
        return False, None
    blob = " ".join(
        str(record.get(k) or "")
        for k in ("error", "errorMessage", "apiError", "failureReason", "message")
    ).lower()
    if not blob.strip():
        return False, None
    if any(m in blob for m in RATE_MARKERS):
        return True, "rate_limit"
    if any(m in blob for m in EOF_MARKERS):
        return True, "eof"
    return True, "other"


def dedup_structured_eofs(records: Sequence[Mapping[str, object]], max_fallback_sec: float = 600.0) -> dict[str, int]:
    if isinstance(max_fallback_sec, bool) or not isinstance(max_fallback_sec, (int, float)) or not math.isfinite(max_fallback_sec) or max_fallback_sec < 0:
        raise ValueError("max_fallback_sec must be a finite non-negative number")
    counts = {"real_eof": 0, "rate_limit": 0, "other": 0, "echo_suppressed": 0, "raw_structured": 0}
    last_planner_err: tuple[datetime | None, str, int | None] | None = None
    for rec in records:
        etype = str(rec.get("type") or "").strip().lower()
        is_err, cat = extract_structured_error(rec)
        if etype == "planner_response" and not is_err:
            last_planner_err = None
            continue
        if not is_err or cat is None:
            continue
        counts["raw_structured"] += 1
        dt = _parse_utc(rec.get("created_at") or rec.get("timestamp"))
        step_raw = rec.get("step_index")
        step = step_raw if isinstance(step_raw, int) and not isinstance(step_raw, bool) else None
        if etype == "planner_response":
            counts["real_eof" if cat == "eof" else cat] += 1
            last_planner_err = (dt, cat, step)
            continue
        is_echo = False
        if last_planner_err is not None and last_planner_err[1] == cat:
            prev_dt, _, prev_step = last_planner_err
            if step is not None and prev_step is not None:
                is_echo = step == prev_step + 1
            elif dt is not None and prev_dt is not None:
                is_echo = 0.0 <= (dt - prev_dt).total_seconds() <= max_fallback_sec
        if is_echo:
            counts["echo_suppressed"] += 1
            last_planner_err = None
        else:
            counts["real_eof" if cat == "eof" else cat] += 1
            last_planner_err = None
    return counts
```

---

## 三、从 `36` 项红审拦截到 `49 ms` 零 Token 左移闸门：别把高阶模型当 Lint 用

### 3.1 `37` 份红审报告的 7 类根因聚类：八成返工本不该消耗推理 Token

把单日和 7 日的 FinOps 消耗看清之后，下一个直接问题是：既然当天 **`36`** 单结案任务的最终红审通过率是 `100.0%`，那为什么首轮一次通过率 `FPY` 只有 **`52.8%`**（`19/36`，其余 `17` 单返工共重试 `21` 次）？我用纯标准库脚本 `quality_ledger.py` 自动扫遍当天 **`37`** 份独立 `Gate 2` 红审报告，把每一项被拦下的真实缺陷归入 7 个封闭根因枚举，得到了当天 **`36`** 项拦截（`P0 = 6`、`P1 = 30`）以及 7 日滚动窗口 **`94`** 项拦截（`P0 = 13`、`P1 = 81`）的分布。

| 根因枚举 | `2026-12-25` 拦截数（P0 / P1） | 7 日滚动拦截数 | 典型现场样本（已脱敏） | 对应零 Token 左移防线 |
| :--- | :---: | :---: | :--- | :--- |
| **`spec_drift`** | **`15`**（`4 / 11`） | `31` | 手算行号或件数失真、BOM 料号与参数表漂移 | 改由 `python -B` 校验脚本实算计数、行号与 SHA-256 |
| **`schema_contract`** | **`9`**（`0 / 9`） | `31` | 空字段键名、短布尔参数解析失效、缺陷提取子列表膨胀 | 本地边界单测冻结 JSON/CLI Schema 与 Fail-Closed 解析 |
| **`env_guardrail`** | **`5`**（`1 / 4`） | `10` | `.pyc` 残留、CRLF 污染、硬件板层过孔缺失 | `pre-audit` 1 秒扫描 `.pyc`/CRLF/TODO 与环境不变量 |
| **`redaction_leak`** | **`3`**（`1 / 2`） | `9` | 校验脚本硬编码私有词、测试日志残留路径或主机名 | `pre-audit` 扫描全部追踪产物（含 `.sh`/`.ps1`/`.svg`） |
| **`missing_test`** | **`2`**（`0 / 2`） | `3` | 短开关 `=false` 边界缺回归用例、未附失败断言 | 缺 `verification.json` 实跑退出码 `0` 禁止提审 |
| **`eof_truncation`** | **`1`**（`0 / 1`） | `2` | 超长输出中途截断、截断前未保分层阈值 | `< 4.5 KB` 串行小块编辑加确定性组装脚本 |
| **`visual_slop`** | **`1`**（`0 / 1`） | `8` | 图表口径与正文矛盾、窄屏横向溢出 | Playwright `@2x` 自动检测溢出并目检配图 |

单日排前三的 **`spec_drift`（`15`）、`schema_contract`（`9`）、`env_guardrail`（`5`）合计占去 `29/36`（`80.6%`）**；放到 7 日窗口里，前四类机械可检缺陷（`schema_contract` `31`、`spec_drift` `31`、`env_guardrail` `10`、`redaction_leak` `9`）高达 **`81/94`（`86.2%`）**。让最昂贵的高阶盲审反复充当脱敏扫描器、行号计算器和字节码清洁工，既拉低了 `FPY`，也分散了它查并发竞态与鉴权边界的注意力。

### 3.2 `quality_ledger.py pre-audit`：把高频缺陷编译成 `49 ms` 蓝方提审前硬闸门

为把这八成机械缺陷左移到提审前，我在 `.harness/scripts/quality_ledger.py`（纯 Python 3.13 标准库、`0` 依赖、`30/30` 专属单测与 `102/102` 控制面回归全绿）中落地了 `pre-audit` 子命令，并要求蓝方提审前必须先过这一关。它全程消耗 **`0`** Token，独立红审自测耗时 **`49 ms`**（完整单日与 7 日账本汇总均小于 `0.4 s`），一次完成 `6` 项硬校验：全追踪目录脱敏扫描（含 `.sh`/`.ps1`/`.svg` 及 TOML、INI、CFG 配置文件）、`0 .pyc` 与 `0 __pycache__`、纯 UTF-8 LF、`summary.md` 行数上限、`verification.json` 严格 Fail-Closed 验真与 Diff 残留 `TODO` 告警。

这套闸门自身在首轮独立红审里也被拦下 `3` 项真实 P1 才定型：首轮缺陷提取器误把子条目计入导致硬件报告从 `4` 项胀到 `39` 项；首轮 `180 s` 去重窗漏掉长流式回声；首轮扩展名白名单漏扫 `.sh`/`.ps1` 且对非整型退出码放行。三处均补齐回归单测后二轮过审，同时诚实保留两条边界：Python `pathlib` 对无扩展名点文件（如 dotenv 配置点文件）返回空后缀，且纯散文无编号标题不会强制归桶以避免误报。

![质量与 FinOps 左移飞轮：自动归因账本、49 ms 零 Token 硬闸门与无损 WAL 事件总线熔断](/images/posts/p07-fig2-quality-ledger-shift-left-flywheel-styleC.png)

---

## 四、编排器第 3 层深潜：为什么单个失控会话能连撞 `156` 次 EOF 却无人拦阻

### 4.1 开源多 Agent 编排器源码里的三条共性盲区

单日账本已经指明，排前三的失控会话吃掉了全天 **`51.3%`** 的 EOF 异常，头号异常会话 `6d542422` 甚至独自在 `233` 次调用里连撞 **`156`** 次 EOF。光靠第 2 层每 5 分钟外部巡检只能做到“事后止血”，我想搞清楚更深一层的问题：编排器本身就在会话旁边运行，为什么面对连续十几分钟、几十次重复的流式断链，却既没有告警也没有熔断？为了找到精确机理，我对开源多 Agent 编排器 `stablyai/orca`（`2026-12-25` 主干快照 `70e90fed`）做了一次完全只读的隔离源码取证，发现了多 Agent 编排器在流式异常治理上的三条典型架构盲区。

第一条盲区是**易失 UI 通道与持久 Journal 通道割裂**。在 `70e90fed` 主干里，部分上游重试监听器已经能够实时解析 `transcript.jsonl` 中的 `API error (attempt N)` 并推送界面提示，但它走的是易失的内存活动态通道 `setActivity`，不会写入持久化的 SQLite Journal；而编排器侧负责盯防 Worker 静默卡死的监视器（`ChatWorkerModelWait`）只订阅 Journal 提交事件。于是同一款编排器里出现了鲜明的跨 Adapter 断层：会把重试写入持久 `providerRetrying` Journal 行的链路能被编排器感知，只发易失 UI 活动态的链路在编排器眼里则是完全静音的。

第二条盲区是**纯思考流重置静默时钟，并引发上游读尾竞态**。该监视器原本设有多档静默提醒阈值（无工具 `10` 分钟、运行工具 `15` 分钟、后台命令宽限 `60` 分钟、追提醒 `2` 小时），但它在处理事件时只对显式的 `providerRetrying` 状态行跳过活跃度刷新。在真实 EOF 死循环里，模型每次断链重启后往往都会先输出一段 `reasoning` 思考块才再次撞上流式 EOF——这些纯思考块照常刷新了 `activityAt`，导致 `10` 分钟静默倒计时被反复清零，永远无法触发。更隐蔽的是，ACP 会话槽位把 `agent_thought_chunk` 也算作重试进展信号，思考块一到就会取消防抖、中止在途的转录读尾并把文件偏移快进到末尾，顺手把刚刚发生的重试事件直接吞掉；同时解析器又只匹配 `SYSTEM/ERROR_MESSAGE`，漏掉了直接以 `PLANNER_RESPONSE(status == "ERROR")` 结束的失败记录。

第三条盲区是**启动超时参数与回合结束态熔断器的作用域错配**。很多使用者会误以为给派单传入 `--timeout-ms` 就能给回合加上执行上限，但源码核验表明，该参数默认 `60,000 ms`，控制的仅仅是 Worker 启动握手与首条指令就绪的截止时间；一旦 Worker 进入 `ready` 并开启回合，编排器内部并不存在每回合最大重试或卡死时长上限。与此同时，编排器既有的 `circuit_broken` 状态（累计 `3` 次失败触发）只在派单或回合真正退出结算后才会评估，面对 CLI 进程尚未退出、回合一直悬空的内部 EOF 重试风暴完全无能为力；而且既有静默通知采用“非破坏性观察”哲学，只会发一封纯提醒邮件，绝不主动中断运行中的 Worker。

基于这份实证，我对是否立刻向上游提自动强杀 PR 给出了诚实的工程判定：**对立即提交自动强杀熔断 PR 明确 `NO-GO`**——上游正有 `14` 文件的可配置静默提醒 PR（`#75861`）与覆盖 `145` 文件的 Fallback Agent 接管栈（`#77411`）占满同文件热区，强行切入既会严重冲突，也违背上游的非破坏性观察原则；**对等上述栈落定后再提窄范围信号桥接 PR 判定为 `CONDITIONAL-GO`**（约 `149` 行生产代码与 `60` 行回归测试，`Test/Prod` 约 `0.40`，只修补跨通道信号透传、`PLANNER_RESPONSE` 解析、`liveRetryShown` 去重与禁止 `reasoning` 重置时钟，把终止或切流决策交还给协调器）。

### 4.2 面向自研编排器的无损 WAL 游标事件总线熔断契约（v0.1）

无论上游何时合入，这三条源码级教训已经足够提炼出一份可直接用于独立编排器（例如 Rust + Tauri 架构）的**事件总线原生熔断契约 v0.1**。整套契约围绕五条硬不变量展开：首先，**无损控制面与尽力而为 UI 广播严格分离**——所有 Adapter 产出的归一化事件必须先顺序追加到 SQLite WAL 持久日志，熔断监督器只按单调递增的 `event_id` 游标追赶，绝不订阅背压时会丢帧的异步内存广播通道，同时为每条事件记录进程内单调时钟 `monotonic_ms` 与跨重启恢复用的 UTC 墙钟 `wall_clock_ms`（重启恢复剩余租约时强制 `clamp` 截断，防止系统 NTP 校时回拨把租约异常拉长）。

其次，**进度信号做严格二分，并把配额限流与传输断链彻底拆开**。只有真正提交的助手正文增量、工具启停输出与回合结束（`SubstantiveProgress`）才能清零连续重试计数与无进展时钟；思考块与进程心跳（`NonProgressSignal`）只证明进程存活，绝不重置故障时钟。HTTP `429` 限流不进传输类 EOF 计数器，而是进入携带强制租约 TTL 的有界 `QuotaCooldown` 掩码，跨续租累计上限锁死在 `30` 分钟（`1,800,000 ms`），避免反复续租造成永久冻结。

最后，**五态状态机叠加预杀原子重检与进程隔离守卫**。派单启动后先进入 `180` 秒 `Warmup` 预热免杀期（持久化到期墙钟并注册显式到期重评估定时器，避免预热期内已爆满 `5` 次 EOF 后静默悬挂）；离开预热期后，连续传输重试 `>= 3` 进 `StalledWarning` 即时唤醒协调器，满足连续 `>= 5` 次、或连续 `>= 3` 次且无进展满 `20` 分钟、或连续 `>= 2` 次且风暴累计满 `15` 分钟即跳闸进入 `CircuitTripped`。真正执行终止前，必须在事务锁内重检是否已收到迟到的 `worker_done` 或实质进展以消除竞态，并且严格区分隔离级别：独占进程组允许执行 OS 级进程组终止，共享服务端池则严禁杀伤宿主进程，只能调用会话级取消并封禁该派单栅栏，防止连坐同机健康 Worker。

下面这段 `76` 行纯标准库 Python 切片落地了事件总线原生熔断契约 v0.1 的核心状态转移：它先按 `(turn_id, epoch)` 栅栏拦截旧会话残留或乱序事件并锁定终态 `CircuitTripped` 防止同代复活，严格区分实质进展与纯思考信号（思考信号推进无进展时钟后同样参与跳闸评估），将 `429` 限流隔离到 `30` 分钟有界冷却预算内，并在预热期到期重评估与三组双阈值跳闸时按进程隔离级别输出精确终止动作。

```python
from __future__ import annotations

from dataclasses import dataclass

WARMUP_MS = 180_000
MAX_QUOTA_WAIT_MS = 1_800_000


@dataclass
class BreakerState:
    turn_id: str
    epoch: int
    process_isolation: str = "dedicated_process"
    state: str = "Warmup"
    warmup_expires_at_ms: int = WARMUP_MS
    consecutive_retries: int = 0
    storm_episode: int = 0
    storm_accumulated_ms: int = 0
    no_progress_ms: int = 0
    quota_accumulated_ms: int = 0


def apply_bus_event(
    st: BreakerState,
    event_kind: str,
    turn_id: str,
    epoch: int,
    now_ms: int,
    elapsed_ms: int = 0,
    error_class: str = "stream_eof",
) -> dict[str, object]:
    if turn_id != st.turn_id or epoch != st.epoch:
        return {"accepted": False, "state": st.state, "action": "drop_fenced"}
    if st.state == "CircuitTripped":
        return {"accepted": False, "state": st.state, "action": "already_tripped"}
    if isinstance(elapsed_ms, bool) or elapsed_ms < 0:
        raise ValueError("elapsed_ms must be a non-negative int")
    if event_kind == "substantive_progress":
        if st.consecutive_retries > 0:
            st.storm_episode += 1
        st.consecutive_retries = 0
        st.storm_accumulated_ms = 0
        st.no_progress_ms = 0
        if now_ms >= st.warmup_expires_at_ms:
            st.state = "Healthy"
        return {"accepted": True, "state": st.state, "action": "reset_progress"}
    if event_kind == "non_progress_signal":
        st.no_progress_ms += elapsed_ms
    elif event_kind == "provider_retry":
        if error_class == "rate_limit_429":
            st.quota_accumulated_ms += elapsed_ms
            if st.quota_accumulated_ms > MAX_QUOTA_WAIT_MS:
                return {"accepted": True, "state": st.state, "action": "quota_ceiling_fallback"}
            return {"accepted": True, "state": st.state, "action": "quota_cooldown_only"}
        st.consecutive_retries += 1
        st.no_progress_ms += elapsed_ms
        st.storm_accumulated_ms += elapsed_ms
    elif event_kind != "warmup_expired":
        raise ValueError(f"Unsupported event_kind: {event_kind!r}")
    if now_ms < st.warmup_expires_at_ms:
        act = "warn_only" if st.consecutive_retries >= 3 else "observe_warmup"
        return {"accepted": True, "state": "Warmup", "action": act}
    trip = (
        st.consecutive_retries >= 5
        or (st.consecutive_retries >= 3 and st.no_progress_ms >= 1_200_000)
        or (st.consecutive_retries >= 2 and st.storm_accumulated_ms >= 900_000)
    )
    if trip:
        st.state = "CircuitTripped"
        stop_op = "kill_process_group" if st.process_isolation == "dedicated_process" else "cancel_session_only"
        return {"accepted": True, "state": st.state, "action": stop_op}
    if st.consecutive_retries >= 3:
        st.state = "StalledWarning"
        return {"accepted": True, "state": st.state, "action": "notify_coordinator"}
    st.state = "DegradedRetrying" if st.consecutive_retries > 0 else "Healthy"
    return {"accepted": True, "state": st.state, "action": "keep_clocks" if event_kind == "non_progress_signal" else "continue"}
```

---

## 五、工程取舍边界：什么时候该搭三层防线，什么时候只需一张轻表格

把四层去噪账本、`49 ms` 零 Token 左移闸门和事件总线熔断契约放在同一条演进线上看，我最直接的感受是：**多 Agent 工厂里的质量治理和 FinOps 治理本质上是同一本账**。当单日调用量迈过数千次、并行仓库超过七八个、且团队已经引入独立高阶盲审时，手工记录和最终通过率一定会制造乐观幻觉。只有把真实的 `52.8%` 首轮通过率、`57.94M` 非缓存支出、`18.6%` 高异常空烧、以及 `18 -> 1,041 -> 888 -> 466` 的观测偏差摊在桌面上，才能准确把工程精力投向回报最高的两处：用 `49 ms` 本地确定性脚本在提审前吃掉八成以上的机械缺陷，让昂贵的高阶红审专攻真正的架构与并发漏洞；同时在编排器层补齐无损事件总线与进程隔离熔断，把极少数独占一半异常的失控长会话关进笼子里。

反过来，如果当前的 AI 辅助开发只是单人单仓、每天几十次交互、且没有多 Worker 并行派单或独立高阶审计环路，就完全不必照搬四层转录去噪管线、7 类缺陷聚类引擎和 WAL 游标状态机。在这种轻量工作流里，一份干净的 Git 提交前钩子加上基础测试套件已经能拦下绝大多数失误；过早建设复杂的遥测与熔断框架，反而会带来额外的解析器维护成本。工程治理设施应当永远紧跟真实账本里暴露出来的痛点生长，先量准真问题，再为它编写最小充分的确定性防线。
