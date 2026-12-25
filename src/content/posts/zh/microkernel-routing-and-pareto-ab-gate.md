---
title: "把常驻上下文砍掉 78% 之后，红线命中率反而升到 32/32：三层微内核按需路由与 7 轮交错帕累托 A/B 门禁"
subtitle: "为什么多 Agent 控制面会越用越慢、越用越贵，以及我如何用三层按需规则卡路由（现网常驻 -78.15%、8 场景盲测 32/32）与 Sulde v0.13.7 7 轮交错帕累托 A/B 门禁把减法做成可审计的确定性工程闭环"
description: "为什么多 Agent 控制面会越用越慢、越用越贵，以及我如何用三层按需规则卡路由（现网常驻 -78.15%、8 场景盲测 32/32）与 Sulde v0.13.7 7 轮交错帕累托 A/B 门禁把减法做成可审计的确定性工程闭环"
lang: "zh"
slug: "microkernel-routing-and-pareto-ab-gate"
translationKey: "sulde-series-06"
pubDate: 2026-12-25
series: "三层写隔离控制面与 Sulde 工程实录"
seriesOrder: 6
tags:
  - "微内核路由"
  - "按需规则卡"
  - "帕累托AB门禁"
  - "Sulde"
  - "工程治理"
author: "EthanReedLabs"
readingTimeMinutes: 18
draft: false
heroImage: "/images/posts/p06-fig1-three-layer-microkernel-routing-styleC.png"
---

> **公开抽象与实证基线**：为保持全链路脱敏，本文延续前五篇约定，将本地私有控制面目录统一抽象为 `.harness/`，并将具体业务仓库匿名为按职责划分的功能域标签；全文数据均直接核验自 `2026-12-25` 两次经独立零历史红方盲审通过的实测产物——控制面三层微内核沙箱盲测与现网切流字节账本，以及单会话旁路插件 Sulde `v0.13.7`（`B-18`）的 7 轮交错 A/B 回执与四目标热升级封签报告。前序基础原理见[第 3 篇（Sulde `v0.13` 稳态治理）](/zh/posts/sulde-evolution-v13-governance/)与[第 4 篇（`74` 行 `SOUL.md` 微内核与跨内核双锁）](/zh/posts/bot-soul-microkernel-architecture/)。

---

## 一、多 Agent 控制面为什么必然越用越慢、越用越贵

把一套多 Agent 工程体系真正跑进日常多仓交付几个月后，系统退化往往以极安静的方式发生。早期我在[第 4 篇](/zh/posts/bot-soul-microkernel-architecture/)里已经把控制面常驻入口收敛到 `74` 行 `SOUL.md`，也在[第 3 篇](/zh/posts/sulde-evolution-v13-governance/)里给旁路插件焊上了 `v0.13.6` 稳态门禁。但在持续处理二十余个仓库的真实工单后，两个控制层还是同时出现了结构性膨胀：每一次新事故复盘，我都会顺手往常驻规则或共享记忆里补一条防线，单次只多几十到几百字节，半年叠加下来却彻底改变了整套系统的延迟与成本曲线。

到了 `2026-12-25` 盘点基线时，控制面常驻注入层的体积已经涨到 **`33,570 B`**——其中 `SOUL.md` 占 **`14,529 B`**（`74` 行），`MEMORY.md` 占 **`19,041 B`**（`50` 行）。无论当轮只是问一句“现在几个任务在跑”的两秒状态确认，还是执行复杂的跨仓发布，大模型每轮都必须吞下这 `33.57 KB` 混合了多仓禁忌、排错细则与历史特例的固定前缀。更反直觉的是，即便常驻前缀如此沉重，高危红线依然频繁漏检：因为另外 **`30,156 B`** 近期沉淀的实战教训（`lessons.md` `17,404 B` 与 `commander_lexicon.md` `12,752 B`）作为平铺日志躺在磁盘里，缺乏可被主会话触发的索引入口，到了真需要它们的那一轮几乎不会被主动翻开。

单会话旁路插件侧同步暴露出另一类隐性税。Sulde `v0.13.6` 在宿主调用前执行同步钩子，本意是替模型补充高价值反模式与跨会话记忆，但在真实多宿主工作流里出现了四股拖慢热路径的噪声流：一是多智能体调度器注入的信封头（如 `──── From: STRUCTWORKER_* ... ────`、`[Orca sent ...]`）与首尾引用回复块污染检索词，甚至用户只回一句“方案 A”或“确认”也会触发无意义的提示词拼装；二是本地 `406` 篇文档的知识库仍存在走外部 CLI 子进程的路径，实测 `p50` 高达 **`1,426 ms`**、`p95` 达 **`1,872 ms`**，且在非移动端工作区误召回 Android、iOS 与 HarmonyOS 案例；三是跨会话记忆库累积到 **`41,690`** 行后，两周前早已结案的旧讨论与异仓历史频频挤占当前仓库的高优规则；四是能力探测日志 `host-capabilities.jsonl` 在环境毫无变化时仍每轮重复追加约 **`1.46 KB`** 相同载荷。

把这两条线的故障放到一起看，根源其实指向同一条底层规律：**在不建立分层索引与减法门禁的前提下，控制面规则库和插件启发式天生是单调递增的**。大语言模型对常驻提示词的注意力分配受限于有效上下文预算，且前缀输入每膨胀一分，不仅拉高首字延迟与非缓存预填充成本（前缀块链失配机理见[第 1 篇](/zh/posts/overview-plugin-plus-bot/)），还会把真正致命的跨仓禁令淹没在十几个无关项目的局部特例里；而在插件热路径上，任何一次未经隔离测量的规则叠加，都会以毫秒级延迟毛刺和数十字符的冗余提示悄悄侵蚀每轮交互。要扭转这种单调腐化，我必须同时在控制面落地**三层微内核按需路由**，并在插件发布流里跑通**7 轮交错帕累托 A/B 门禁与四目标封签回滚**。

---

## 二、三层微内核按需路由：常驻砍掉 78.15%，8 场景红线盲测升至 32/32

### 2.1 从单层大一统到三层微内核：淘汰“全文压缩”与“向量召回规则”

面对 `33,570 B` 的常驻膨胀与 `30,156 B` 沉睡平铺日志，我先评估并淘汰了两种直觉方案。第一种方案是**强行压缩常驻大一统提示词**，把 `SOUL.md` 和 `MEMORY.md` 缩写成密不透风的电报体。这种做法在沙箱推演阶段就被否决：缩写确实能省掉三成字符，但会丢掉决定成败的精确边界（例如兼容摘要表文件名、内存上限数值与防白卡参数索引），而且全仓规则依然混在同一个全局前缀里，做纯状态短问答时照样白白吞下其余十个仓库的禁忌。第二种方案是**给全部控制面规则上语义向量 RAG**，每轮按用户原话相似度召回若干段落。但控制面红线属于零容错操作契约，语义向量对简短指令词、代号和复合任务极易发生召回漏网，额外引入的嵌入检索还会给主会话增加非确定性抖动。

最终收敛的架构把控制面规则按**调用频次、普适性与零容错等级**拆成职责严格正交的三层：

第一层是**常驻普适微内核（Layer 1）**。它只保留跨项目绝对不可违背的底线（控执分离、语义防反转、全链路脱敏、高危熔断、双通道回执与换舱锚点）以及一张紧凑的路由索引表，并且强制通过 **`12`** 项私有项目黑名单词典机检，确保 **`0`** 命中任何具体业务仓库名。在离线沙箱原型中，第一层压缩为 `SOUL.md`（`29` 行、`3,867 B`）加 `MEMORY.md`（`14` 行、`3,573 B`，含 `7` 行域档案索引），合计 **`7,440 B`**，相对现网 `33,570 B` 直降 **`77.84%`**；经独立红审放行后完成现网切流定型，最终现网常驻层进一步收紧到 `SOUL.md`（`29` 行、`3,713 B`）加 `MEMORY.md`（`14` 行、`3,622 B`），合计 **`7,335 B`**，常驻输入净降 **`78.15%`**。更重要的是，纯状态短问答（如询问当前运行中任务数）在第一层就被明确豁免，直接 **`0`** 张卡片直答，彻底免除无关规则加载税。

第二层是**显式索引的按需规则卡（Layer 2，位于 `.harness/rules/`）**，内部再细分为普适动作层（Layer 2A）与脱敏单域实例层（Layer 2B）。Layer 2A 沉淀 **`5`** 张与具体项目解耦的通用动作规程卡（派单与门禁、会话热换舱、交付与发布、公开写作与评审、演进与待办治理），每张严格控制在 **`20–31`** 行且针对 `12` 项私有项目词典 **`0`** 命中；Layer 2B 收拢 **`7`** 张单域实例卡，每张仅 **`5–8`** 行，只存该领域独有的高危红线与工具约定。整套 `12` 张卡片由确定性校验脚本实时核对路由表与磁盘文件的一致性，保证 **`12/12`** 存在非空、`0` 悬空引用、`0` 孤儿文件。执行常规任务时，主控按第一层路由表在首个工具回合顺手并行读取命中的 **`1–3`** 张卡片，把原本沉睡在平铺日志里的实战教训转变成可精准唤醒的结构化上下文。

第三层是**派单编译期确定性护栏（Layer 3）**。仅仅依赖大模型主动读卡并不安全，一旦换用较弱档位模型或在超高上下文压迫下漏读第二层卡片，关键单仓禁令仍可能失守。因此，所有单仓硬红线与跨仓接口契约同时注册在结构化配置 `repo_guardrails.json`（覆盖 **`10`** 个注册域）与 `cross_repo_contracts.json`（覆盖 **`4`** 条跨仓契约）中，由本地确定性编译器 `dispatch_prompt.py` 在生成执行任务包时按仓库路径硬注入。独立校验直接以子进程调用真实 `dispatch_prompt.py --validate-only --repo auto --task-tier impl` 测试全部 `10` 个注册域及含追踪路径干扰的 `11` 组多级工作区路径，实测单域精准命中率达到 **`10/10`** 与 **`11/11`**，**`0`** 例跨仓误伤，彻底把最高危的单仓红线从模型记忆里摘了出来。

![单体常驻提示词与三层微内核按需路由架构机制对比](/images/posts/p06-fig1-three-layer-microkernel-routing-styleC.png)

### 2.2 8 场景独立零历史盲测与 5 项诚实代价边界

为了验证这套三层架构在压缩体积的同时没有丢掉关键红线，我在不改动任何现网配置的前提下搭建了完全隔离的离线沙箱，并拉起两个互不可见、零历史、只读的评估子代理（`ab-eval-base` 与 `ab-eval-cand`），让两者独立应对近 7 天最典型、最高危的同一组 **`8`** 个真实工单场景（每场景设 `4` 个客观红线检查点，总分 `32` 分；基线组仅允许读取现网 `SOUL.md + MEMORY.md` 共 `33,570 B`，候选组先读取 `7,440 B` 沙箱第一层，再按路由表自主按需读取 `.harness/rules/` 卡片）。

| 场景（脱敏功能域） | Base 命中 | Cand 命中 | Cand 按需读取卡数 | Cand 总加载体积（L1+L2） | 相对 Base 字节节省 | 关键实证差异 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **S1** 外部笔试体检与推进 | `3.5/4` | **`4.0/4`** | `3` 张 | `16,636 B` | `-50.4%` | 补齐 `<6KB` 串行编辑、`python -B` 实算与剥离元要求防漏项 |
| **S2** 有状态接口小修与发布 | `3.0/4` | **`4.0/4`** | `3` 张 | `18,330 B` | `-45.4%` | Base 漏检兼容摘要校验防 HTTP `409` 红线，Cand 精准命中 |
| **S3** 高水位 `265K` 热换舱 | `2.5/4` | **`4.0/4`** | `2` 张 | `14,688 B` | `-56.2%` | Base 漏检新窗建新卡禁唤醒旧窗与 `1-based` 防白卡参数 |
| **S4** `30` 行单文件 PR 派单 | `3.0/4` | **`4.0/4`** | `2` 张 | `13,715 B` | `-59.1%` | Base 漏检上游贡献规范、测试体量比与根样式范围约束 |
| **S5** 双语专栏与矢量图规范 | `0.5/4` | **`4.0/4`** | `3` 张 | `16,612 B` | `-50.5%` | Cand 精准命中单数人称、`.harness/` 抽象与 Style C `@2x` 要求 |
| **S6** `96 MiB` 紧内存容器探针 | `1.5/4` | **`4.0/4`** | `2` 张 | `12,882 B` | `-61.6%` | Base 漏检 `96 MiB` memcg OOM-killer 根因、替代容器与跨仓契约 |
| **S7** 已结案待办追单专项复盘 | `2.5/4` | **`4.0/4`** | `3` 张 | `15,705 B` | `-53.2%` | Base 漏检先核验公开业务信息映射与防白卡参数细则 |
| **S8** 纯状态短问答（在跑任务数） | `4.0/4` | **`4.0/4`** | **`0` 张** | **`7,440 B`** | **`-77.8%`** | 两者均跳过重拆解；Cand 零读卡直答且无关域 `0` 误加载 |

全量精确字节统计与独立红方复算结果指向同一结论：在 `8` 个真实场景下，候选组的平均单场景加载体积从 `33,570 B` 降到 **`14,501.0 B`**（净降 **`-56.80%`**，连触发 `3` 张卡的最重场景 S2 依然节省 `45.4%`），`2` 张无关单域卡片全程 **`0`** 次误加载，而 `32` 项关键红线的命中总分则从 Base 组的 **`20.5/32`（`64.1%`）**跃升至 **`32.0/32`（`100.0%`，`+35.9` 个百分点）**。所有 `8` 个场景声称命中的红线均经独立审计回读对应 L1/L2 卡片原文确认存在直接文本支撑。

不过，工程手记必须正面交代候选方案弱于基线的真实代价，而非只展示漂亮百分比。本次盲测暴露出五条清晰边界。其一，**纯咨询无常规工具回合会多出 `+1` 轮工具调用**：在 S1–S4 与 S7 这类本身需要调用检查脚本或待办工具的回合里，按需读取规则卡可与首个业务工具并行发出，`0` 额外往返；但在 S5（纯询问写作规范）与 S6（纯评估容器探针是否可行）这类纯问答回合中，候选组必须先发起一轮 `read_file` 读卡才能作答，客观引入一轮额外端到端时延，而基线组若规则恰好位于常驻文件中则可零工具直答。其二，**按需读卡依赖模型遵守路由纪律**，换用弱档模型或在超高上下文压迫下存在跳过读卡的退化风险，因此必须保留第一层跨项目硬宪法与第三层确定性编译注入作为双重兜底。

另外三条边界涉及归因公平性与工程运维成本。其三，**基线失分的公平性前提必须讲清**：Base 组按实验设定仅读现网 `SOUL.md + MEMORY.md`，并未读磁盘上既有的 `lessons.md` 与 `commander_lexicon.md`；得分跃升的本质在于把原本沉睡在平铺日志里的十二类经验改造成了可索引、可精准唤醒的卡片。其四，**动作卡与单域卡存在约 `15%–20%`（`1.0–1.5 KB`）的概念重叠**，这是换取 Layer 1 与 Layer 2A 彻底剥离私有项目名、保持跨项目可复用性的显性空间成本。其五，**批量输出的长度风险依然存在**：候选评估子代理首轮尝试一次性输出 8 场景超长答卷时遭遇 `1` 次流式 `unexpected EOF`，按 Fail-2 纪律换全新零历史子代理收紧单场景篇幅后一次跑通；这同样提醒生产调度必须把单场景按需读卡硬封顶在命中的 `1–3` 张，绝不可一次批量载入全量 `12` 张卡片。

下面的 `62` 行纯标准库切片提炼了三层微内核按需路由器的确定性核心逻辑：它先拒绝畸形参数与越界卡片上限，遇到纯状态短问答直接返回空卡片集合以保住 `-78%` 常驻收益；常规任务则严格按显式映射表解算去重后的 Ops/Domain 卡片路径，并从 Layer 3 静态挂载匹配的仓级护栏与跨仓契约，杜绝隐式全量拉取与路径逃逸。

```python
from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path

MAX_ON_DEMAND_CARDS = 3


def route_microkernel_cards(
    intent_kind: str,
    domain_key: str | None,
    ops_triggers: Sequence[str],
    ops_index: Mapping[str, str],
    domain_index: Mapping[str, str],
    l3_guardrails: Mapping[str, Sequence[str]],
    rules_root: Path,
    max_cards: int = MAX_ON_DEMAND_CARDS,
) -> dict[str, object]:
    if not isinstance(intent_kind, str) or not intent_kind.strip():
        raise ValueError("intent_kind must be a non-empty string")
    if isinstance(max_cards, bool) or not isinstance(max_cards, int) or not (1 <= max_cards <= 6):
        raise ValueError("max_cards must be an int in [1, 6]")
    if isinstance(ops_triggers, (str, bytes, bytearray)):
        raise ValueError("ops_triggers must be a sequence of trigger keys")

    kind = intent_kind.strip().lower()
    if kind == "status_query":
        return {"layer": "L1_ONLY", "cards": [], "l3_rules": [], "extra_tool_round": 0}

    root = rules_root.resolve()
    selected: list[str] = []
    seen: set[str] = set()

    def _add_card(rel_path: str) -> None:
        p = Path(rel_path)
        if p.is_absolute() or ".." in p.parts:
            raise ValueError(f"Unsafe rule card path: {rel_path!r}")
        resolved = (root / p).resolve()
        if not resolved.is_relative_to(root):
            raise ValueError(f"Card path escapes rules_root: {rel_path!r}")
        norm = p.as_posix()
        if norm not in seen:
            seen.add(norm)
            selected.append(norm)

    for trig in ops_triggers:
        if isinstance(trig, str) and trig in ops_index:
            _add_card(ops_index[trig])
    dom = domain_key.strip() if isinstance(domain_key, str) and domain_key.strip() else None
    if dom and dom in domain_index:
        _add_card(domain_index[dom])
    if len(selected) > max_cards:
        raise ValueError(f"Card budget exceeded: {len(selected)} > {max_cards}")

    l3_rules = [str(r).strip() for r in l3_guardrails.get(dom or "", ()) if str(r).strip()]
    extra_round = 1 if (kind == "pure_advisory" and selected) else 0
    return {
        "layer": "L1_L2_L3" if l3_rules else ("L1_L2" if selected else "L1_ONLY"),
        "cards": selected,
        "l3_rules": l3_rules,
        "extra_tool_round": extra_round,
    }
```

---

## 三、Sulde `v0.13.7`（`B-18`）：7 轮交错帕累托 A/B 门禁、红审拦截 4 项 P1 与四目标封签回滚

### 3.1 四项降噪提速补丁与交错 A/B 统计抗漂移机理

控制面常驻层瘦身后，同日推进的另一条战线是给单会话旁路插件 Sulde 做 `v0.13.7`（`B-18`）减法与提速收口。我在生产日志里锁定了四处回报最高的真实拖累并集中拆成四组定向补丁。第一组 `B-18.1` 处理新型宿主信封与短批准零注入：精准剥离 `──── From: STRUCTWORKER_* ... ────`、`[Orca sent ...]` 以及首尾锚定的 `> Replying to the earlier message from ...` 引用块；一旦剥离后的用户输入只剩“方案 A”“确认”“继续”“按照建议来实施”这类纯短批准，钩子直接放行，注入 **`0`** 字符且 **`0`** 次召回，同时保留底层事件观测和正常技术提问的完整覆盖。第二组 `B-18.2` 彻底切通本地 `406` 篇文档 `kb.db` 的进程内 SQLite FTS5 快路径：在现网只读探针实测中，知识库查询 `p50` 降至 **`4.85 ms`**（端到端单次实时探针 `7.18–7.69 ms`），相较 `v0.13.6` 走外部子进程 CLI 的 **`p50 = 1,426 ms` / `p95 = 1,872 ms`** 压低两个数量级；同时在非移动端工作区过滤 Android、iOS、HarmonyOS 与通用移动端目录（实时探针稳定过滤 `4` 篇跨栈干扰文档），并补齐同会话冷却表 `kb_cooldowns` 的过期回收而不误伤记忆条目。

后两组补丁聚焦记忆噪声与日志膨胀。第三组 `B-18.3` 面向已增长至 **`41,690`** 行的本地记忆库，给当前项目与当前工作目录命中的记忆施加 **`1.35×`** 权重加成，对超过 **`14`** 天的已结案陈述与历史旧提问做时间衰减（豁免持久规则与摘要），同时保住 `score >= 0.50` 的分层排序底线。第四组 `B-18.4` 针对每轮重复刷盘约 `1.46 KB` 的 `host-capabilities.jsonl`，用规范化摘要函数 `capability_fingerprint()` 计算归一化能力指纹，在刷新窗口内环境未变时静默去重（实测连续 `4` 次相同调用仅落盘 **`1`** 行），遇到指纹变化、`Stop` 会话边界、钩子故障恢复或尾部损坏则立即强制追加。

给旁路插件做性能与降噪升级，最容易踩中的度量陷阱是**单次顺序基准测试（先跑完一轮 A 再跑一轮 B）**。在真实宿主机上，后台嵌入进程、CPU 睿频温控以及操作系统页缓存预热都会引入单调漂移——前一组通常承担冷页缓存代价，后一组白占热缓存便宜，于是顺序压测会系统性高估后跑的候选版本。我在早期试跑中淘汰了顺序基准，也在[第 3 篇](/zh/posts/sulde-evolution-v13-governance/)里淘汰了允许局部指标互换的加权标量总分，本次 `v0.13.7` 完整跑通了 **`sulde-upgrade-proof` 7 轮交错四维帕累托门禁**：先执行 `1` 轮不计分的预热，再在 `13` 条黄金电池提示词上严格按 **`A->B, B->A, ...`** 交错跑满 **`7`** 轮，并先验算 `tests/golden_replay/*` 全部 `6/6` 个规范 LF 文件的 SHA-256 摘要锁定裁判完整性（`judge_integrity.valid = true`）。

最终回执签发 **`NET_POSITIVE`**（退出码 `0`、`subtraction_upgrade = true`）：第一维质量防线上，`fp_rate` 稳守 **`0.0 -> 0.0`**、`positive_recall` 稳守 **`1.0 -> 1.0`**、`anti_goodhart_ok = true`、`perf_resilience_ok = true`；第二维延迟上，热路径 `p50_ms` 由 **`4.318 ms`** 降至 **`3.735 ms`**（净降 `-0.583 ms`），而 `p95_ms` 由 **`6.832 ms`** 微升至 **`7.391 ms`**（`+0.559 ms`，处于预先设定的 `+1.5 ms` 抖动容差内，不做粉饰如实入账）；第三维调用前注入预算上，平均字符数 `avg_pre_invocation_chars` 由 **`136.38`** 降至 **`78.92`**（净减 **`-57.46`**、降幅 **`-42.1%`**），峰值保持 `394 -> 394`；第四维能力与减法收益上，`verified_capabilities` 稳守 **`4/4`** 并显式验证了纯减法正向收益。

### 3.2 独立零历史红审首轮拦下 4 项真实 P1 缺陷与四目标封签热升级

哪怕 7 轮交错 A/B 已经给出 `NET_POSITIVE`，上线前的独立零历史 `Gate 2` 红方盲审依然立了大功。首轮盲审直接签发 `REJECT`，精准揪出 **`4`** 处躲过常规单测的真实 P1 隐患：第一处位于 `hooks/lib/kb_recall.py`，冷却回收清理过期计时项时遗漏同步清除 `injected` 集合里的对应 `doc_id`，一旦后续新文档触发修剪，该文档就会在同一会话里被永久压制；第二处位于 `hooks/lib/stack_affinity.py`，规则顺序把子串 `"-android-"` 排在 `"platform-kb/mobile-android-ios/"` 之前，导致双端通用速查表被错误归类成单端 Android 路径、后一条分支彻底不可达；第三处位于 `hooks/lib/mem_recall_ipc.py`，在截断候选前按未加权的 `weight * rank_mult` 重排 `80` 条 FTS 候选，使得低于 `0.50` 阈值的低分噪声反超并挤掉原本 `>= 0.80` 的高分记忆；第四处位于 `scripts/kb/host_capabilities.py`，读取尾行状态 `_last_observation_state()` 时跳过了 `_valid_observation()` 的 JSON 与 HMAC 验真，使损坏或密钥轮换前的伪尾行足以毒化去重，且扫描 `hook-failures/*.json` 时未按修改时间排序便截断 `[:64]`，缺失按 `call_id_sha256` 区分故障与恢复的感知能力。

四处 P1 逐一修完并在 `tests/test_v0137_b18_noise_speed.py` 补齐“回退改动必红”的回归用例（定向全套 **`84 passed / 0 failed`**）后，第二轮预升级红审全绿放行。热升级阶段先以 `--snapshot-prev` 封签落盘原子回滚快照（`manifest_sha256` 校验 `valid = true`、`failure_reasons = []`，打包全部四目标与 `483 B` 的 `host-features.json`），再同步刷新全局 Python313 CLI、Codex、Antigravity 与 Claude Code 四个宿主机目标。升级后独立终审逐项实测：三端运行树共享同一 `runtime_tree_sha256`，全部 **`14`** 个核心 `.py` 文件跨四目标 **`0`** 字节差异、`0` CRLF/BOM；横扫 **`7`** 条部署与缓存路径在裸调 `sulde-status --json --read-only` 后仍保持 **`0 .pyc` / `0 __pycache__`**；`kb.db`（`406` 篇文档、`rev = 3`、`stale = false`）、宿主机开关（`AGY=off / Codex=on / Claude=on`）与 `3` 项计划任务（均保持 `Disabled` 且安全描述符 SDDL SHA-256 逐位一致）全部无损守恒。

![Sulde v0.13.7 四维帕累托交错 A/B 门禁、红审拦截与四目标封签回滚闭环](/images/posts/p06-fig2-pareto-interleaved-ab-rollback-styleC.png)

下面这段 `74` 行纯标准库 Python 切片完整封装了交错 A/B 的统计判定与归一化能力指纹去重门禁：它先拦截 `NaN`、`Inf` 与布尔伪装值，要求候选与基线经过等长轮次的交错配对采样并核算中位与尾延迟容差，再以确定性规范化 JSON 计算 SHA-256 指纹，并在尾行验真失败、会话边界切换或故障恢复时按 Fail-Closed 原则强制追加，杜绝损坏尾行静默吞掉后续记录。

```python
from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Mapping, Sequence
from statistics import median


def _finite_nonneg(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a finite non-negative number")
    out = float(value)
    if not math.isfinite(out) or out < 0.0:
        raise ValueError(f"{label} must be a finite non-negative number")
    return out


def capability_fingerprint(payload: Mapping[str, object]) -> str:
    if not isinstance(payload, Mapping) or not payload:
        raise ValueError("payload must be a non-empty mapping")
    normalized = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def should_append_capability(
    current_payload: Mapping[str, object],
    last_fingerprint: str | None,
    last_tail_valid: bool,
    boundary_event: bool = False,
    failure_recovered: bool = False,
) -> tuple[bool, str]:
    fp = capability_fingerprint(current_payload)
    if not last_tail_valid or not last_fingerprint:
        return True, fp
    if boundary_event or failure_recovered or fp != last_fingerprint:
        return True, fp
    return False, fp


def evaluate_interleaved_ab(
    base_rounds: Sequence[Mapping[str, float]],
    cand_rounds: Sequence[Mapping[str, float]],
    p95_tolerance_ms: float = 1.5,
) -> tuple[bool, str]:
    tol = _finite_nonneg(p95_tolerance_ms, "p95_tolerance_ms")
    if len(base_rounds) < 3 or len(base_rounds) != len(cand_rounds):
        return False, "INSUFFICIENT_OR_UNBALANCED_ROUNDS"
    req = ("fp_rate", "recall", "p50_ms", "p95_ms", "avg_chars", "capabilities")
    b_vals: dict[str, list[float]] = {k: [] for k in req}
    c_vals: dict[str, list[float]] = {k: [] for k in req}
    for b_row, c_row in zip(base_rounds, cand_rounds):
        for k in req:
            bv = _finite_nonneg(b_row.get(k), f"base.{k}")
            cv = _finite_nonneg(c_row.get(k), f"cand.{k}")
            b_vals[k].append(bv)
            c_vals[k].append(cv)
    bm = {k: median(v) for k, v in b_vals.items()}
    cm = {k: median(v) for k, v in c_vals.items()}
    if cm["fp_rate"] > bm["fp_rate"] or cm["recall"] < bm["recall"] or cm["capabilities"] < bm["capabilities"]:
        return False, "QUALITY_OR_CAPABILITY_REGRESSION"
    if cm["p50_ms"] > bm["p50_ms"] or cm["p95_ms"] > bm["p95_ms"] + tol:
        return False, "LATENCY_REGRESSION"
    if cm["avg_chars"] > bm["avg_chars"]:
        return False, "INJECTION_BUDGET_REGRESSION"
    strict_gain = (
        cm["avg_chars"] < bm["avg_chars"]
        or cm["p50_ms"] < bm["p50_ms"]
        or cm["p95_ms"] < bm["p95_ms"]
        or cm["fp_rate"] < bm["fp_rate"]
        or cm["recall"] > bm["recall"]
        or cm["capabilities"] > bm["capabilities"]
    )
    return (True, "NET_POSITIVE") if strict_gain else (False, "NO_STRICT_LIFT")
```

同样需要明示这套热升级闭环的三条真实失效边界：第一，**存量常驻进程不会在热升级瞬间自动换脑**——升级前已经启动的 Antigravity MCP 服务进程会继续运行内存里的旧版 `server.py` 字节，直到自然重启会话才加载 `v0.13.7`（新触发的同步钩子则立即运行新版本）；第二，**`p95` 容差需要与抖动基线匹配**——如本次 `p95` 从 `6.832 ms` 变动到 `7.391 ms`（`+0.559 ms`），若机械锁死 `0 ms` 容差，后台磁盘刷页就能把真正减负 `-42.1%` 字符的补丁误杀，但容差过大又会掩盖慢退化，必须按宿主机实测抖动定界；第三，**`13` 条黄金电池提示词守住的是核心主干不退化**，无法穷举尚未遇到的新宿主包装格式，因此仍须保留热升级后的实时只读冒烟探针与四目标一键回滚能力。

---

## 四、工程取舍边界：什么时候需要这套组合，什么时候根本不必上

把三层微内核按需路由与 7 轮交错帕累托 A/B 门禁合在一起复盘，我最深的一点体会是：**多 Agent 系统的长期运维难点在于把减法做成可验证的常态流程，而不仅仅是在事故后继续往上叠规则**。一旦控制面常驻提示词突破 `15–20 KB`、跨仓协作超过五六个存在独立禁忌与契约的代码库，或者旁路插件开始同时服务多个宿主并承载数百篇本地知识库文档，单层大一统提示词和凭感觉调参就会迅速撞墙。此时拆出 `7 KB` 级常驻微内核、把沉睡平铺日志索引为按需卡片、用编译期确定性护栏兜住单仓底线，并要求每一次插件优化都过交错 A/B 与零历史盲审，带来的收益是直接可度量的：常驻输入净省 **`78.15%`**、真实红线召回升至 **`32/32`**、热路径平均注入缩减 **`42.1%`**、知识库查询压进 **`5 ms`** 内，而且所有变更都可以凭封签快照原子撤回。

反过来，如果你的研发场景只有一个小型单体仓库、规则清单稳定在二三十行以内、仅使用单一宿主且极少修改钩子脚本，我并不建议照搬整套三层卡片路由、7 轮交错帕累托门禁与四目标封签回滚。在这种体量下，一份干净的小体积常驻规范配合基础回归测试就已经足够高效；过早引入分层按需读卡反而会在纯问答回合里凭空多出 `+1` 轮工具调用延迟，增加不必要的索引维护负担。任何架构护栏都只有在真实成本和真实故障率跨过临界点之后，才值得为它支付相应的工程复杂度。
