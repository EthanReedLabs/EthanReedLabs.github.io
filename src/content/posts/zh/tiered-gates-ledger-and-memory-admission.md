---
title: "分级门禁、诚实 NO-GO 与三态记忆准入：369 单版本化质量台账上的系统瘦身与防漂移实证"
subtitle: "当多 Agent 工程控制面跨过 L4 自编译起步期，我如何用 T0–T3 分级门禁与版本化质量台账把单任务非缓存成本再降 22.3%，在 229 历史回放与路线 B 两段式红审里守住两次诚实 NO-GO 底线，再把外部开源架构拆解进三端分工，通过三态记忆准入把待嵌入积压从 3,708 压至 100（-97.3%）并实现 4/4 零强杀热升"
description: "当多 Agent 工程控制面跨过 L4 自编译起步期，我如何用 T0–T3 分级门禁与版本化质量台账把单任务非缓存成本再降 22.3%，在 229 历史回放与路线 B 两段式红审里守住两次诚实 NO-GO 底线，再把外部开源架构拆解进三端分工，通过三态记忆准入把待嵌入积压从 3,708 压至 100（-97.3%）并实现 4/4 零强杀热升"
lang: "zh"
slug: "tiered-gates-ledger-and-memory-admission"
translationKey: "sulde-series-11"
pubDate: 2027-01-02
series: "三层写隔离控制面与 Sulde 工程实录"
seriesOrder: 11
tags:
  - "分级门禁"
  - "版本化台账"
  - "诚实NO-GO"
  - "三态记忆准入"
  - "Windows热升"
author: "EthanReedLabs"
readingTimeMinutes: 19
draft: false
heroImage: "/images/posts/p11-fig1-tiered-gates-and-route-b-ceiling-styleC.png"
---

> **公开抽象与实证基线**：延续本系列脱敏规范，我将本地私有控制面目录统一抽象为 `.harness/`，所有跨仓数据均通过离线只读脚本零口算汇总自封存版本台账（`cp-v0.0.0` 至 `cp-v0.6.0` 共 `7` 个版本、`353` 单封存结案与 `cp-v0.6.0` 首段 `26` 小时实跑 `16` 单，总遥测截至 `#369` 行）、Stage 3 分级门禁 `229` 历史对抗回放与 `14` 至 `17` 例诱饵归档、路线 B 两段式级联红审 `44` 次零历史真模型盲测轨迹、三系统架构方案（`58` 处源码锚点）以及现网只读 SQLite 记忆库（`2027-01-01 22:01` 落盘前封签快照 `45,084` 条与现网实态）。前序 L3 到 L4 自编译闭环与 `5.5` 天前后对照见[第 10 篇（从 L3 工程控制系统到 L4 自编译工程操作系统）](/zh/posts/l3-to-l4-empirical-before-after/)，本文不再重复展开。

---

## 一、为什么把所有任务都送进全量红审，反而会拖垮质量台账

完成 L4 自编译闭环后，我的控制面确实稳住了流式断流，但把 `cp-v0.0.0` 到 `cp-v0.5.0` 的 `353` 单封存台账连同 `2026-12-30` 上线的 `cp-v0.5.0` 窗口摊开一查，两股新的结构摩擦立刻浮出水面。一方面，全量任务“一刀切”走最高档 `T3` 独立盲审带来了沉重的固定摩擦：在 `cp-v0.5.0` 封存窗口的 `19` 单里，首轮直过率（`FPY`）仅 **`47.4%`**（`9/19`），单任务均摊非缓存消耗仍停在 **`1.58M`**（精确值 `1,583,870.9`，KV 缓存命中 `93.28%`，结构化 `EOF` `9` 次）；即便是零改码只读盘点或本地纯文档微改，也要背着 `10,615 B` 完整协议头跑完数百秒全套审查，总控派前准备中位耗时高达 `127.11 s`。另一方面，旁路插件侧的本地记忆库 `memory.db` 对每一轮过程对话无差别排队计算向量，自 `2026-12-29 12:01` 首次突破 `2,500` 阈值（`2,537` 条）后，连续 `21` 个 `4` 小时巡检窗口持续红灯告警，一路爬升到 `2027-01-01 20:01` 的 `3,675` 条与落盘前封签快照的 **`3,708`** 条。

摆在面前的诱惑极其明显：最快的“降本提速”办法是给审查开大口子、给低危任务统一降级到轻量模型、再顺手引入一套开源后台调度循环接管记忆与工单。然而在连续 `72` 小时的隔离沙盒对抗验证里，我亲眼看着三类看似漂亮的“捷径”接连撞墙——分级门禁的初版放行逻辑在 `229` 历史回放里漏掉了真实 `P0` 缺陷，两段式级联红审哪怕把哨兵准确率拉到 `100.0%` 依然撞上不可压缩的数学帕累托上界，而激进的记忆蒸馏规则把普通散文误判成可静态化规则导致缩减率虚高近一倍。这篇手记完整复盘这轮迭代：如何靠版本化质量台账、冻结准入阈值与两次诚实 `NO-GO` 挡住伪优化，再用三端边界分工与三态记忆准入拿到可复现的真实收益。

---

## 二、分级门禁与两次诚实 NO-GO：229 回放、17 诱饵与路线 B 的数学上界

### 2.1 `T0–T3` 分级门禁为何在 Baton 2 主动判 `NO-GO`，又如何用 `-155` 行净减法收口到 `10/10 GO`

故障现场暴露在隔离沙盒的严格对抗回放里。我原本为控制面设计了四档分级通道：`T0` 零改码冻结发布快通道、`T1` 纯只读盘点快通道、`T2` 本地非代码文档快通道，以及锁死独立零历史 `gemini-4-neon-xhigh` 盲审的 `T3` 完整通道；同时把主会话热换舱升级为 2.0 版本，将常驻 `state.md` 瘦身 **`-93.89%`** 至 `2,493 B`，冷启动首轮交接水位压到实测 `22,750` Token（按现网系统基座折算 `32,490` Token，距 `260K` 净容量扩大至 `1.66x` 到 `1.74x`）。在 Stage 3 Baton 2 的真机基准里，提速与省流数字非常亮眼：`T1` 基准耗时跌至 **`107.0 s`**（`-84.31%`）、非缓存消耗跌至 **`109,193`**（`-78.03%`）；`T2` 基准耗时跌至 **`92.0 s`**（`-82.55%`）、非缓存消耗跌至 **`120,728`**（`-64.14%`）、静态协议头从 `10,615 B` 压到 **`1,810 B`**（`-82.95%`）；既定的 **`14/14`** 对抗诱饵全部 `100.0%` 拦截，代码复杂度棘轮更是净减 `-217` 行。

如果只看传统原档回放，旧追踪目录因为缺少 `facts.json` 会顺带把 `41/41` 历史缺陷单全部拦住，极易制造虚假安全感。但我故意在回放器里为全部 **`229`** 条历史追踪（含 **`41`** 条真实阻断缺陷单、累计 `20` 个 `P0` 与 `109` 个 `P1`）注入了格式合规的 `facts.json` 做严格对抗压测，结果瞬间暴露出 `T1` 资格判别器的盲区：它只锁住了 **`38/41`**，漏放了 **`3`** 条真实缺陷单（累计 **`1` 个 `P0` + `7` 个 `P1`**）。其中两例零工作区改动、零生产锁的真机探针——开源上游取证与回复草案（`1` 个 `P0` + `2` 个 `P1`）以及引用 `86` 处源码行号的公开外发 Issue 草案（`3` 个 `P1`）——竟一路通过 `pre -> post --tier T1 -> verify-evidence` 返回 `0/0/0 PASS`；第三例远程生产 SSH 运维处置（`2` 个 `P1`）在漏传生产锁标志时同样滑过 `T1`。按“十项准入门禁任一不达标即停机”的冻结契约，Baton 2 在 `8/10` 通过、`G-04` 与 `G-06` 两项失败时诚实签发了 **`NO-GO`**，拒绝把带洞版本推向现网。

真正的修复过程同样受制于复杂度棘轮的反向约束。此时核心脚本 `quality_ledger.py` 距离棘轮封顶（`1,633` 行）仅剩 `6` 行余量。我淘汰了“直接上调巨石文件行数上限”的省事方案，改为把新增的 `T1` 高危信号判别器沉入非巨石模块 `redaction_core.py`，在 `quality_ledger.py` 内仅以 `+3` 行委托调用收口（最终锁定 `1,630 / 1,633` 行），同步覆盖源码 `file:line` 语义引用、公开外发草案、无锁远程 SSH 运维与实机公网隧道服务四类零 diff 逃逸面，并把原二次方正则改成线性有界匹配，将 `2,050` 文件 I/O 炸弹 `D-10` 的进程内预扫耗时从 `450.5 ms` 压低至 **`22.68 ms`**。补齐 `D-15` 至 `D-17` 三条逃逸回归诱饵后，Stage 3 Baton 3 在 `229` 严格对抗回放中锁死 **`41/41`** 缺陷单与 **`176/176`** 高危任务零降级、**`17/17`** 诱饵全过，且全仓同步生产代码仍保持 `25` 个文件 **`23,143`** 行（较基线净减 **`-155`** 行），最终以 **`10/10 GO`** 封版发布为 `cp-v0.6.0`。

### 2.2 路线 B 两段式级联红审为何拿到 `6/7` 仍诚实 `NO-GO`：双跑税与不可突破的帕累托上界

另一场决定性的沙盒裁决发生在红审降本的“路线 B”实验上。既然 `T3` 任务必须走独立盲审，一个自然设想是采用两段式级联：先让更轻快的 `gemini-4-neon-high` 做首轮盲审哨兵，洁净无误则直接放行，一旦疑似发现 `P0`/`P1` 或置信度不足再升档 `gemini-4-neon-xhigh` 复核。为了防止标签泄漏，我从历史真实 `P0` 缺陷的修前提交抽取 `10` 个脱敏切片包（`20` 次零历史子代理实跑），叠加前序 `12` 例共 **`44`** 次真模型双盲运行，并提前冻结了 `C-01` 至 `C-07` 七项准入红线，约定必须 `7/7` 全过才准合入生产。

结果前六项几乎拿到满分：在 `C-01` 与 `C-02` 上，首轮 `neon-high` 哨兵对 **`10/10`（`100.0%`）** 真实 `P0` 全部触发升档拒止且保持 **`0`** 例静默误放，对 `P1` 案件升档率 **`100.0%`**、洁净误升档率 **`0.0%`**；在 `C-03` 上，高危红线、`10/10` 对抗诱饵与 `103/103` 二轮复审全部直锁 `neon-xhigh`；在 `C-04` 与 `C-06` 上，扣除 `T0–T2` 后的 `206` 单净 `T3` 队列有 **`71/206`（`34.47%`）** 安全进入级联（`62` 单洁净、`9` 单缺陷），且核心路由器仅用 **`39`** 行代码（`29` 条 AST 语句）实现、离线耗时低至亚毫秒级。然而到了唯一一项计入全盘双跑税的经济门禁 `C-05`（要求净耗时降幅 `>= 12.0%` 且净非缓存降幅 `>= 10.0%`），实算账本却给出了无法辩驳的红灯：洁净直出毛省非缓存仅 `6.98%`，扣除 `9` 单缺陷升档的 `1.46%` 双跑税后，全盘净非缓存降幅只有 **`5.52%`**（净耗时降幅 **`9.46%`**），双双不达标。

我进一步计算了数学上界，发现问题出在任务分布结构，与调参无关：历史净 `T3` 任务里，硬件、控制面、Stage 0 架构与鉴权安全等不可妥协硬红线原本就占掉了 **`61.0%`** 的非缓存消耗与 **`62.2%`** 的审计时长，它们绝不允许降级。哪怕人为打破 `C-03` 撤掉诱饵 `D-07` 到 `D-09`，非缓存净降幅也只到 **`6.95%`**；就算连并发锁诱饵 `D-02` 一并放弃，理论极限依然死锁在 **`8.45%`**，永远触不到 `10.0%` 的门槛。我淘汰了“临时调低 `C-05` 门槛凑出绿灯”与“偷放硬红线进级联”两条自欺路线，最终按冻结契约以 **`6/7` 诚实判 `NO-GO`**，把路线 B 留在沙盒归档，零改动触碰现网。

下面这段 `69` 行纯标准库 Python 切片完整复现了 `T1` 高危零 diff 护栏与路线 B 双跑税全盘净账本校验核心；对非映射输入、布尔冒充整数、负数或非有限浮点以及总基准非正数全部执行 Fail-Closed 拦截。其显式失效边界在于：护栏只能依据结构化信号与固定正则拦住已知四类零 diff 高危特征，无法自动识别全新业务领域中未登记的外部副作用脚本。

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

![分级门禁 T0-T3 对抗闭环与路线 B 两段式红审 6/7 诚实 NO-GO 帕累托上界对照](/images/posts/p11-fig1-tiered-gates-and-route-b-ceiling-styleC.png)

---

## 三、版本化质量台账实跑与外部开源架构的三端分工吸收

### 3.1 `cp-v0.6.0` vs `cp-v0.5.0`：把版本记录跟进仓库，让每次改控制面都留实证账本

在过去，控制面每改完一版脚本，我只能靠手工翻日志去猜“这一版到底有没有变好”。为了堵住这个观测盲区，我在控制面仓库外置了纯只读的版本化质量台账生成器，把 `cp-v0.0.0` 到 `cp-v0.6.0` 共 **`7`** 个版本的封存记录连同索引 `releases/index.json` 一起随仓库演进，并且硬性锁死已封存版本不可篡改。把前 `6` 个已封存版本的 **`353`** 单总账与 `cp-v0.6.0` 上线后首段 `26` 小时实跑窗口（`16` 单，总遥测截至 `#369` 行）放在同一把尺子下对照，改进成效与未竟之处一目了然：

| 对比维度 | 历史封存总账（`cp-v0.0.0..0.5.0`） | `cp-v0.5.0`（封存窗口） | `cp-v0.6.0`（首段 `26` 小时窗口） | 实测变化与定性 |
| :--- | :---: | :---: | :---: | :--- |
| **结案任务与直过率（`FPY`）** | `353` 单 / `53.0%`（`187/353`） | `19` 单 / **`47.4%`**（`9/19`） | `16` 单 / **`50.0%`**（`8/16`） | 小幅回升 `+2.6 pp`，样本尚未满 `20` 单 |
| **单任务均摊非缓存 Token** | 跨版波动 `1.32M–1.71M` | **`1.58M`**（`1,583,870.9`） | **`1.23M`**（`1,230,457.2`） | 显著下降 **`-22.3%`**（精确 `-22.31%`） |
| **KV 缓存命中与 `EOF`** | `91.58%–94.09%` / 遥测 `EOF` `57` 次（`v0.1–v0.5` 结构化 `52` 次） | `93.28%` / 结构化 `9` 次（遥测 `4` 次） | `92.76%` / 结构化 `6` 次 | 缓存稳定，需继续监控冷重算 |
| **分级通道与零逃逸回执** | 尚未上线分级通道 | 全部走旧全量链路 | `T0=5`、`T3=8`、`unknown=3` | 轻通道逃逸 **`0`**、回执校验失败 **`0`** |
| **同步代码规模与日检性能** | 峰值 `35,494` 行 | `25` 文件 / `23,298` 行 | `25` 文件 / **`23,143`** 行（`-155`） | 浅层扫描加速 `138.18x`（`32,049 -> 231.9 ms`） |

这张版本化对照表同时帮我抓出了两处真实运维隐患。第一处是日检脚本自己的性能暗礁：每晚 `23:00` 跑的 `precheck-overlay` 一度耗时 `31,878 ms`，根因是对全量会话目录做了深层递归扫描（仅扫描就占 `32,049 ms`）；改成浅层目录遍历后，会话扫描骤降至 **`231.9 ms`**（加速 **`138.18x`**），整条日检链路压缩到 **`927.8 ms`**，跨 `6,570` 份转录与 `7` 个版本零指标偏差。第二处则是常驻记忆文件 `MEMORY.md` 在热缓存期间飘到了 `4,996 B`（超出 `4,300 B` 预算红线 `R-04`），由于热窗强改常驻文件会击穿 `93%` 以上的前缀 KV 缓存，系统特意设置 `hot_write_blocked = true`，留到冷空闲换舱窗口再做无损收敛。

### 3.2 借鉴 Poteto 三套开源工程设计时，为什么必须坚持“先监控、再三端分工”

当 `cp-v0.6.0` 进入实网观察后，我系统拆解了社区里颇具启发的三套开源 Agent 工程实践：`pstack` 的按需高信噪比方法论、`noodle` 的确定性状态机与 `mise -> orders-next -> Validator -> orders` 晋升循环，以及 `brainmaxxing` 的极简 Markdown 索引与 `meditate` 定期反思漏斗。如果照单全收硬塞进现有系统，立刻就会酿成灾难：我的控制面全仓非测试 Python 已经走到 `26,961` 行，距离 **`28,200`** 行总封顶仅余 `1,239` 行，且同步生产文件配额 **`25/25`** 余量为零；与此同时，编排宿主本身已经托管了 Worktree 生命周期与父子任务回调，强行再起一套后台订单守护进程只会制造双调度器脑裂，甚至踩中多 Worktree 共享 `git stash` 的丢码雷区。

为此我先落盘了一份 `205` 行、经 **`58`** 处跨仓源码锚点与 `11/11` 加总核对验证的只读三系统架构方案，把吸收清单严格切分到三个互不越界的承载面上，并用显式负向职责（`Anti-jobs`）锁死边界。第一，在 `.harness/` 控制面，坚守“零新增同步文件、先减后加”，只允许在非同步统计工具里增加只读 `mise` 快照投影，在派单模板里做净减法腾挪后拼入 `Anti-jobs` 禁令，绝不重造第二套后台订单循环。第二，在三宿主旁路插件（`406` 篇正式知识库、`29` 份 Skill）上，坚守零执行否决权（`none_advisory_v1`）与零常态注入膨胀，只吸收按需触发的 `sharpen` 等轻方法论，以及真正能治本的双层记忆准入与 `meditate` 预筛器。第三，把需要重型状态机与物理隔离的 `orders-next -> Validator -> orders` 晋升循环、无 `stash` 串行合流与 `tree-sitter` 代码图谱，完整归属给独立的 Rust 运行期底座（`4` 个 Crate、`51` 个生产 Rust 源码文件共 `29,609` 行，含测试总计 `37,092` 行）。三端各司其职之后，最快能带来现网可验证收益的 Phase 1 切入点立刻聚焦到了旁路插件的记忆嵌入积压问题上。

---

## 四、三态记忆准入（-97.3%）、诚实蒸馏校准与 Windows 零强杀热升

### 4.1 从无差别向量化到 `-1 / 0 / 1` 三态准入：`3,708 -> 100` 与 `mem_fts` 100% 守恒

故障现场持续了整整三天多：在 `memory.db`（`322.5 MB`、落盘前封签快照共 `45,084` 条记录与 `41,376` 条向量）里，旧采集管线把每一轮会话的原始对话都标为 `embedded = 0` 等待向量化。自 `2026-12-29 12:01`（`2,537 >= 2,500`）首次触线开始，每 `4` 小时只读监控连续 **`21`** 个窗口告警，待嵌入积压一路滚到 `2027-01-01 20:01` 的 `3,675` 条与落盘前封签快照的 **`3,708`** 条。真正导致积压的根因在于混淆了“全文可检索”与“值得算稠密向量”：绝大多数过程轮次只是短确认词、系统信封和大段日志回显，为它们逐条算 `512` 维向量既拖垮后台队列，又会在语义召回时稀释高价值经验的相似度。

底层机制的解法非常克制：彻底保留 `raw-first` 原始原文与 SQLite `mem_fts` 全文索引（精确符号与报错串 `100.0%` 可查），同时把 `embedded` 列升级为三态状态机——`1` 代表已完成向量化、`0` 代表准入待嵌入、`-1` 代表仅走 `FTS5` 免算向量。确定性准入函数 `classify_embedding_admission` 仅对四类高信号记录放行 `0`：宿主压缩摘要（`summary`）、已被图谱边或标注回执引用的里程碑条目（`202` 条引用基线）、长度在 `120` 至 `2,000` 字且不含系统噪音的用户纠偏指令（`user_correction_signal`），以及含明确根因确认与防复发结论的回合（`root_cause_confirmed`）；其余全部标为 `-1`。同时，脱敏扫描与身份迁移脚本同步适配保留 `-1` 三态，防止后台任务把它误重置回 `0`。

在 `2027-01-01 22:01` 现网正式切换前，我先在独立封签备份（`memory.db` `45,084` 行、`embedded = 0` 共 `3,708` 条）上跑完只读干跑与双轨帕累托验证：离线干跑仅耗时 **`209.64 ms`**，精准把 **`3,708`** 条待嵌入压缩为 **`100`** 条（`86` 条用户纠偏 + `14` 条根因确认），将 **`3,608`** 条过程噪音置为 `-1`（`2,301` 条常规过程 + `675` 条过短 + `599` 条日志回显 + `33` 条系统噪音），积压骤降 **`-97.3%`**；双轨帕累托裁判签发 **`NET_POSITIVE`**，常态注入锚点维持 `91` 字（`+0` 膨胀）、峰值维持 `394` 字。正式落盘后，只读核验现网 `memory.db` 证实落盘截点内待嵌入精确落位 `100` 条、已有 `41,376` 条历史向量零改动、`mem_fts` 与 `mem_entries` 行数保持 **`100.0%`** 守恒；次日 `2027-01-02 00:02`、`04:02` 与 `08:02` 连续三个 `4` 小时巡检窗口自动恢复绿灯，待嵌入稳在 **`103`** 至 **`104`** 条（远低于 `2,500` 阈值，截至 `08:02` 监控截点，总数由 `45,084` 增至 `45,095`，新增 `11` 条里仅 `4` 条高信号入队、其余 `7` 条自动走 `-1`）。

### 4.2 诚实校准虚高的 `64.84%` 蒸馏率与根治 Windows `WinError 145` 实现 `4/4` 零强杀热升

与记忆准入同批落地的还有两场极为真实的自我纠偏。第一场发生在 `distill_meditate` 候选预筛器上：初版沙盒在 `91` 条待处理蒸馏卡片里报出了 **`64.84%`**（`59/91`，其中 `34` 条归类为可静态规则化）的漂亮缩减率，超过原定 `60%` 目标。但在第二轮独立红审中，红方直接揪出了规则作弊嫌疑——正则里混入了宽泛的中文散文关键词，把大量本该留给人工沉淀的架构经验误算成了“静态卫生规则”，同时还发现 PostgreSQL 写路径存在事务锁边界漏洞。我没有靠放宽检查糊弄过去，而是清掉了所有宽泛中文散文词，收紧为仅匹配明确 AST、字节序、Windows API 与静态 lint 标记，并把 `10` 张人工核验的散文正例列为负样本禁误判。校准后，静态卫生规则草案从虚高的 `34` 条诚实回落到 **`8`** 条（`8/8` 零误判，`10/10` 负样本零误伤），叠加 `23` 条超期冷归档与 `2` 条离线 Skill 补丁草案，真实缩减率从 **`64.84%`** 诚实校准回 **`36.26%`**（`33/91`，留存 `57` 条待沉淀 + `1` 条待补证），而 `406` 篇正式 `kb.db` 文档字节级未动。

第二场纠偏发生在 Windows 四端热升现场。把 Phase 1 推送到本机四端（全局 CLI、Claude、Codex 与 Antigravity）时，两道真实平台陷阱先后拦住了安装器：先是 Codex 插件安装器的盘点探针把超时硬编码成 `10` 秒，面对新版 CLI 实测 `11.31` 秒的盘点响应直接 fail-closed 停机（放宽至 `30` 秒并完成 `26/26` 旧桥接退役后过关）；紧接着 Antigravity 插件目录因活跃进程持有目录句柄抛出 `WinError 145`，更危险的是旧版回滚逻辑采用“先清空目录再拷贝”的破坏性写法，触发二次 `WinError 145` 后竟一度留下 **`777/941`** 个条目缺失，被独立红审第一时间按 `P0` 拦下。我用封签快照无损恢复了 `941/941` 条目（`850` 个文件零缺损），随即彻底废除破坏性清空，改为非破坏性原子覆写与按字节去重的 `in_place_sync`，最终在强杀 **`0`** 个活跃进程的前提下，把全局 CLI、Codex 与 Antigravity 三端密封运行树统一对齐到同一 SHA-256 指纹（`12c4ffb46bce`），连同 Claude 同版插件缓存一并达成 **`4/4`** 全齐零强杀热升。

下面这段 `71` 行纯标准库 Python 切片还原了三态记忆准入分类器、三态迁移保真守护与收紧后的 `meditate` 静态规则预筛核心；对布尔冒充整数状态、未知状态码、超长或高密度日志回显以及企图越界（`..`）或写入 `skills/`、`generation.json` 密封目录的输出路径全部执行 Fail-Closed 拦截。其显式失效边界在于：准入谓词基于规则特征做低延迟分流，对完全不含纠偏或根因关键词的隐含长文经验仍需依赖图谱边引用显式提权。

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

![三端职责分工、三态记忆准入漏斗（-97.3%）与诚实蒸馏校准全景](/images/posts/p11-fig2-three-state-memory-admission-funnel-styleC.png)

---

## 五、诚实边界与下一阶段待验证债务

把这轮覆盖分级门禁、版本化质量台账、外部开源方案拆解与三态记忆准入的完整周期收口后，最值得保留下来的方法论可以压缩成一句话：**先把准入红线和失败条件冻成代码，再在真实历史数据和孤立沙盒里跑出诚实的 `NO-GO`，凡靠改阈值、加宽正则或破坏性回滚换来的“绿灯”一律视作债务而非进展。**

与此同时，当前体系依然存在四条必须公开写明的剩余边界与待验证项。第一，`cp-v0.6.0` 上线观察窗目前只有 `26` 小时与 `16` 单结案，虽然单任务非缓存消耗已经较 `cp-v0.5.0` 下降 `22.3%` 且保持 `0` 逃逸，但样本尚未越过 `20` 至 `30` 单的统计封版门槛，且 `T1`、`T2` 轻通道在现网实跑里的样本数仍为 `0`，真正的长期收益要等完整 `7` 天窗口回填后定案。第二，主会话常驻 `MEMORY.md` 在热缓存期仍为 `4,996 B`，高于 `4,300 B` 预算上限，为了不击穿 `93%` 左右的 KV 缓存必须留待冷空闲换舱窗口收敛。第三，路线 B 两段式级联红审虽然证实了 `neon-high` 具备 `10/10` 真实 `P0` 捕获力，但在硬红线占掉 `61.0%` 非缓存消耗的现行任务结构下无法达标 `C-05`，现阶段继续封存沙盒不做盲目合入。第四，已准入的 `100` 至 `104` 条高价值待嵌入记忆仍停在队列中待按需向量化，且针对旧历史向量载荷的离线瘦身以及 Rust 底座的多阶段订单循环仍处于隔离推进阶段，均须逐项过完独立盲审与帕累托门禁后再谈切换现网。
