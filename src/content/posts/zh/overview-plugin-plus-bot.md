---
title: "137 场多 Agent 生产交付复盘：拆掉单层长 Prompt，改用三层写权限隔离控制面"
subtitle: "从前缀缓存断裂引发的 6.8×–7.9× 计费放大到流式断流率降 86.7%：74 行控制微内核、零 Token 脚本与 1 毫秒只读旁路的七个月双机账本"
description: "从前缀缓存断裂引发的 6.8×–7.9× 计费放大到流式断流率降 86.7%：74 行控制微内核、零 Token 脚本与 1 毫秒只读旁路的七个月双机账本"
lang: "zh"
slug: "overview-plugin-plus-bot"
translationKey: "sulde-series-01"
pubDate: 2026-12-20
series: "三层写隔离控制面与 Sulde 工程实录"
seriesOrder: 1
tags:
  - "多Agent"
  - "控制面"
  - "前缀缓存"
  - "系统架构"
  - "Sulde"
author: "EthanReedLabs"
readingTimeMinutes: 17
draft: false
heroImage: "/images/posts/p01-fig1-before-after-3plane-styleC.png"
---

> **实证基线**：全系列记录我过去 `7` 个月在 Mac mini（macOS）与 Windows 双机环境运行的现役底座——旁路插件 **Sulde**（`v0.1.0 -> v0.13.6`，`1,866` 次提交、`26` 个标签，覆盖 Claude Code、Codex、Antigravity，托管 `400` 篇 SHA-256 锁定规范）与单写者控制面（`74` 行 `SOUL.md` + `.harness/`，跨 `23` 仓采集 `N = 137` 场编排、`397` 个子代理实例）。真值见 [系列总览（第 1 篇）](/zh/posts/overview-plugin-plus-bot/)。

---

## 一、单层长会话的三重系统级崩塌与三层写权限隔离拓扑

单仓局部补全靠几段提示词即可运转，但在 `23` 个代码仓、macOS 与 Windows 双内核及三类宿主间连续运行七个月后，把规则、工具变更、代码读写、自我复查与定时轮询塞进同一单层长会话，很快在成本、连接与质量三端同时失控。线上账本记录了三组耦合故障：会话中途开关写工具或原地切模击穿 Prefix KV Cache（`cr = 0`），单轮计费放大 `6.8×` 至 `7.9×`，占历史非缓存输入支出的 `46.6%`；`23` 节、`13,708` 字符的初代模板 `Protocol V2.0` 叠加滚至 `508.7K` 才被动压缩的长窗口，将多仓并行初期流式断流率推至 `37.50%`（`12 / 32`），且 OS 只读位在 NTFS 下报 `WinError 5`、插件写锁与宿主沙箱互相锁死；同上下文自审屡漏隐蔽回归，而直接唤醒模型的周期轮询更在配额重置瞬间引发 `123` 个积压会话并发启动，`25` 分钟耗掉 `8,464` 万（`84.64M`）Token。

三类故障的共同病根，在于让自然语言上下文同时充当静态缓存前缀、可变全局账本与并发锁。我将单层长提示词拆为**写权限物理隔离的三层结构**：**控制面**仅常驻 `74` 行 `SOUL.md` 负责拆单与终局收口，不直读大源码、不改业务文件，可变账本收口至单写者目录 `.harness/`，协议精简 `63.46%` 至 `5,009` 字符的 `Protocol V3.0` 并按仓编译注入红线，达 `180K/260K` 水位主动换舱；**执行面**为每任务分配 `< 100K` 短命 Worker，由进程内只读 SQLite FTS5 旁路插件 `Sulde` 在 `p50 = 1 ms`（连续 `2,709` 次零超时）内提供只读经验且严守 `advisory-v1` 零否决；**验收面**先跑零 Token `.harness/scripts/gate.py` 双锁校验，再进剥离作者辩词的干净上下文 `Gate 2` 红方盲审。`137` 场实盘交付中，流式断流率降至 `5.00%`（场次降 `86.7%`、单实例降 `73.7%`），终局盲审通过率 `98.54%`（`135 / 137`，拦下 `#63` 与 `#76` 两起 P1 回归）。

![多 Agent 为何成本失控，以及三层隔离控制面如何收口](/images/posts/p01-fig1-before-after-3plane-styleC.png)

全系列五篇按互不重叠的系统层级递进：本篇深挖 Prefix KV Cache 块链失效物理学、自然语言规则失效边界与三向分流契约；[第 2 篇](/zh/posts/sulde-evolution-v01-to-v12/)拆解 `Sulde v0.1–v0.12` 从 `98.21%` 超时压至 `1 ms` 只读 FTS5 的存储机理、Min-Max 空集拒识失真与双内核四类差异；[第 3 篇](/zh/posts/sulde-evolution-v13-governance/)拆解 `Sulde v0.13` 零模型耦合、`< 2.0 ms` 影子注入观测与奖励删规则的四维帕累托门禁；[第 4 篇](/zh/posts/bot-soul-microkernel-architecture/)拆解 `74` 行 `SOUL.md`、`gate.py` 跨内核双锁协议、`Gate 2` 防火墙与 `137` 场分阶段归因；[第 5 篇](/zh/posts/bot-anti-burn-deterministic-ops/)拆解零 Token 预检、跨调用共享退避熔断与四态排水热换舱。

---

## 二、Prefix KV Cache 滚动块哈希失效物理学与控制面冻结边界

### 1. 块链哈希前驱依赖与因果自注意力预填充放大机制

多仓任务进入中后段时，典型稳态上下文约为 `120K` Token，按序列从头到尾由 `1.5K` 系统指令、`4.5K` 工具定义 Schema、`108K` 历史交互轨迹（合计 `114K` 已缓存前缀，命中率 `95%`）与末尾 `6K` 新增输入拼接而成。推理服务端复用显存 KV 张量的方式，是按固定词元块从序列零偏移处计算链式滚动哈希：第 `i` 块的缓存寻址键同时绑定模型标识、第 `i - 1` 块前驱摘要与当前块字节。由于工具 Schema 紧随系统指令处在偏移量 `t0 ≈ 1.5K` 的极上游，会话中途只要动态显隐一项写工具或微调一处参数描述，第 `1.5K` 处所在块摘要即刻突变并向后级联传染，令偏移 `1.5K` 之后的 `4.5K` 工具定义及下游 `108K` 未改动历史消息（合计 `112.5K` 已缓存后缀）寻址键全链作废，叠加本轮 `6K` 新增输入共 `118.5K` 词元退回未命中重算，缓存命中率从 `95%` 暴跌至 `1.25%`；若原地切换模型，跨权重键值张量不可混用，命中率直接归零（`cr = 0`）。

代入主流推理接口计费方程即可定量还原账单跳变：设非缓存输入单价为 `1.0×`，缓存命中读折扣为 `0.1×`，未命中写缓存乘数在隐式接口下为 `1.0×`、在显式 `5` 分钟 TTL 写缓存接口下为 `1.25×`。前缀冻结时，前 `114K` 按 `0.1×` 折合 `11.4K`，加 `6K` 新增后单轮有效计费仅 `17.4K` 至 `18.9K` 等价 Token。一旦在 `1.5K` 处改 `1` 个工具字段，仅前端 `1.5K` 保持命中（折合 `0.15K`），后方 `118.5K` 全量退回未命中计费，单轮有效计费飙升至 `118.65K`（隐式）至 `148.28K`（显式），放大 `6.82×` 至 `7.85×`；原地切模则达 `120.0K` 至 `150.0K`，放大 `6.90×` 至 `7.94×`（统记 `6.8×` 至 `7.9×`）。这解释了上线双维非缓存哨兵后的回溯结果：历史 `46.6%` 的非缓存输入支出源于 `cr = 0` 冷重算。

与此同时，GPU 预填充（Prefill）算力与首字延迟承受着二次方反弹。在带下三角因果掩码（Causal Mask）的自注意力层中，全序列冷重算须计算 `T(T + 1) / 2` 次词元对交互，而 `T_hit` 命中、`ΔT` 新增的稳态预填充仅计算 `ΔT · T_hit + ΔT(ΔT + 1) / 2` 次交叉注意力。在 `T = 120K`、`ΔT = 6K` 下，冷重算自注意力计算量是稳态的 `10.26×`，位置无关的前馈层（FFN）算力则按未缓存长度放大 `120K / 6K = 20.0×`，总预填充算力激增 `10×` 至 `20×`；微交互轮次（`ΔT = 2K`）下更激增 `30.25×` 与 `60.0×`。首字延迟随之跌入十秒区间，若撞上单轮超长静默生成（早期单回合并发改写约 `66KB` 文档曾触发 `76` 次流式 API 错误与 `9` 次冷重算，单场耗 `2.78M` 非缓存 Token），极易诱发连接断流。

![Prefix KV Cache 雪崩心智模型：为什么改 1 个工具定义账单翻近 8 倍](/images/posts/p01-fig2-kv-cache-avalanche-styleC.png)

### 2. 两条淘汰路线的实测代价、硬化检测切片与缓存冻结边界

收敛前我曾淘汰两条高代价备选路线。其一是**动态工具门控插件**：按“只读探索 → 挂载写工具 → 恢复只读”显隐 Schema，单任务仅来回切换两次，两轮即耗费 `237.3K` 至 `296.55K` 等价 Token，扣除两轮稳态基准（`34.8K` / `37.8K`）后净浪费 `202.5K` 至 `258.75K`（白烧 `11.6` 至 `13.7` 轮稳态预算），且在 `v0.8.0` 与宿主沙箱频发双重死锁，遂于 `v0.8.13` 废止并锁定会话期工具冻结与 `advisory-v1`。其二是**原地切模与回复末尾重绘 Markdown 状态看板**：同窗切模直接清零缓存，末尾看板既耗高价输出又加速历史前缀触顶；撤回看板改用宿主 `0`-Token 原生视图，并将高推理编码与 `Gate 2` 盲审隔入独立短命新会话后，主控才稳住 `95%` 命中率。

为在协议迭代与离线轨迹审计中确定性捕获前端前缀漂移，我将定长域分离链式分块哈希构建、双向三元组结构校验、首个断裂阶段定位，以及显式/隐式缓存有效计费倍率与因果自注意力、FFN 预填充算力倍率收敛为以下 `80` 行纯标准库检测模块（显式拦截分隔符拼接碰撞、布尔伪装整数、`NaN/Inf` 非有限浮点数与畸形序列结构）：

```python
from __future__ import annotations
import hashlib, math
from collections.abc import Sequence
from typing import NamedTuple

class PrefixSegment(NamedTuple):
    stage: str
    payload: str
    tokens: int

def _require_pos_int(val: object, name: str) -> int:
    if isinstance(val, bool) or not isinstance(val, int) or val <= 0:
        raise ValueError(f"{name} must be a positive int")
    return val

def _require_rate(val: object, name: str, lo: float, hi: float) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val):
        raise ValueError(f"{name} must be a finite float")
    if not (lo <= (f := float(val)) <= hi):
        raise ValueError(f"{name} out of range [{lo}, {hi}]")
    return f

def _validate_chain(chain: object, name: str) -> list[tuple[str, str, int]]:
    if not isinstance(chain, Sequence) or isinstance(chain, (str, bytes, bytearray)) or not chain:
        raise ValueError(f"{name} must be a non-empty sequence of 3-tuples")
    out: list[tuple[str, str, int]] = []
    for item in chain:
        if not isinstance(item, tuple) or len(item) != 3:
            raise ValueError(f"{name} entries must be (stage, digest, tokens) 3-tuples")
        stage, digest, tok = item
        if not isinstance(stage, str) or not stage.strip() or not isinstance(digest, str) or not digest.strip():
            raise ValueError(f"{name} stage and digest must be non-empty strings")
        out.append((stage, digest, _require_pos_int(tok, f"{name}.tokens")))
    return out

def build_prefix_chain(model_id: str, segments: Sequence[PrefixSegment]) -> list[tuple[str, str, int]]:
    if not isinstance(model_id, str) or not model_id.strip():
        raise ValueError("model_id must be a non-empty str")
    if not isinstance(segments, Sequence) or isinstance(segments, (str, bytes, bytearray)) or not segments:
        raise ValueError("segments must be a non-empty sequence of PrefixSegment")
    prev = hashlib.sha256(f"model:{model_id.strip()}".encode("utf-8")).hexdigest()
    chain: list[tuple[str, str, int]] = []
    for seg in segments:
        if not isinstance(seg, PrefixSegment):
            raise ValueError("each segment must be a PrefixSegment instance")
        if not isinstance(seg.stage, str) or not seg.stage.strip() or not isinstance(seg.payload, str):
            raise ValueError("stage must be non-empty str and payload must be str")
        tok = _require_pos_int(seg.tokens, f"tokens[{seg.stage}]")
        sb, pb = seg.stage.encode("utf-8"), seg.payload.encode("utf-8")
        h = hashlib.sha256(f"v1|{prev}|tok={tok}|s={len(sb)}:".encode("utf-8"))
        h.update(sb); h.update(f"|p={len(pb)}:".encode("utf-8")); h.update(pb)
        prev = h.hexdigest()
        chain.append((seg.stage, prev, tok))
    return chain

def audit_prefix_transition(
    cached_chain: Sequence[tuple[str, str, int]], turn_chain: Sequence[tuple[str, str, int]],
    steady_hit_tokens: int, read_discount: float = 0.10, write_multiplier: float = 1.0,
) -> dict[str, float | int | str | None]:
    c_list, t_list = _validate_chain(cached_chain, "cached_chain"), _validate_chain(turn_chain, "turn_chain")
    alpha = _require_rate(read_discount, "read_discount", 0.0, 1.0)
    beta = _require_rate(write_multiplier, "write_multiplier", 1.0, 5.0)
    total_tokens, steady_hit = sum(t for _, _, t in t_list), _require_pos_int(steady_hit_tokens, "steady_hit_tokens")
    if steady_hit >= total_tokens:
        raise ValueError("steady_hit_tokens must be < total_tokens")
    hit_tokens, break_stage = 0, None
    for idx, entry in enumerate(t_list):
        if idx < len(c_list) and c_list[idx] == entry: hit_tokens += entry[2]
        else: break_stage = entry[0]; break
    miss_tokens, steady_miss = total_tokens - hit_tokens, total_tokens - steady_hit
    steady_billed, actual_billed = steady_hit * alpha + steady_miss * beta, hit_tokens * alpha + miss_tokens * beta
    steady_attn = steady_miss * steady_hit + (steady_miss * (steady_miss + 1)) // 2
    actual_attn = miss_tokens * hit_tokens + (miss_tokens * (miss_tokens + 1)) // 2
    return {
        "hit_tokens": hit_tokens, "hit_rate": round(hit_tokens / total_tokens, 6), "break_stage": break_stage,
        "steady_billed_tokens": round(steady_billed, 2), "actual_billed_tokens": round(actual_billed, 2),
        "cost_amplification": round(actual_billed / steady_billed, 2),
        "attn_prefill_amplification": round(actual_attn / steady_attn, 2),
        "ffn_prefill_amplification": round(miss_tokens / steady_miss, 2),
    }
```

工程落地时必须认清客户端前缀冻结的三条物理与场景边界：首先，客户端字节不变拦不住服务端显存 `5–60` 分钟空闲 TTL 过期回收，跨时段挂起或因宿主侧栏交互缺陷误触旧卡片唤醒已逐出显存的退役窗口（第 5 篇专门复盘的 `820K` 冷重算故障），依然会遭遇全额冷启动；其次，高缓存命中只降低输入单价与首字延迟，并不消除超长上下文的中段注意力稀释，单会话越过 `180K` 软水位或 `260K` 硬水位后仍须将任务锚点写入 `.harness/` 账本并主动换舱归零前缀；最后，总输入低于 `10K`、仅往返 `1–2` 轮的一次性轻量脚本或局部问答，工具变动的绝对计费差额不足数千 Token，直接单会话按需调用即可，无需套用重型冻结与派单流程。

---

## 三、自然语言指令在同源审查、周期判死与跨内核互斥上的不可逾越边界

### 1. 条件生成路径依赖下的同会话自审盲区

即便前缀冻结并维持 `95%` 缓存命中，让刚写完代码的同一会话在末尾自审，依然会撞上条件生成的路径依赖边界。在因果自回归解码中，审查词元以前序完整轨迹为条件输入，注意力权重天然锚定在既有的设计假设、排错辩护与局部测试摘要上，倾向于把边缘分支合理化，而非证伪隐含前提。生产账本 `137` 场记录中，`45.26%`（`62 / 137`）的场次合入前被测试或首轮盲审打回；两起 P1 回归（`#63` 静默模板覆盖与 `#76` 发行入口惰性导入路径缺失，细节归第 4 篇）都在实现会话自查与本地单测全绿后照样漏出，直至零历史独立红方才将其拦下。

我曾尝试用对抗式审查模板修补同会话自查，在编码结束后追加多条检查清单，并显式要求模型切换为“严苛审计员”角色逐行复盘。实测这条路径很快失效：角色指令贴在 `60K` 至 `100K` 作者轨迹尾部，既无法抹除显存 KV 中已经固化的前序辩词与绿色测试输出，又白白拉高输入长度与生成成本；自注意力依然高权重聚焦于先前的合理化叙事，产出多半退化为礼貌复述。要切断同源确认偏误，只能放弃原窗口加词，改由全新零历史会话仅凭原始契约、代码差异与原始验证证据独立判审。

### 2. 用推理算力做周期布尔判死的成本错配

多仓长周期运行中，大量例行巡检只涉及离散状态的确定性真假判定：检查后台进程退出码、核对清单 SHA-256 摘要、扫描脱敏正则、统计行数或判断队列是否非空。纯标准库 Python 脚本在亚秒内即可得出唯一结果且耗 `0` Token；若交给模型周期轮询，每次触发都要支付前向矩阵推理与网络延迟，用概率引擎模拟简单布尔分支。更危险的是周期会话与配额重置重放深度耦合：配额恢复瞬间，积压的定时会话并发拉起形成惊群，导致我在线上遭遇 `123` 个会话 `25` 分钟耗掉 `8,464` 万 Token 的事故（零 Token 预检与共享退避熔断归第 5 篇）。

在彻底下沉脚本之前，我曾淘汰“拉长轮询间隔并压缩提示词”的折中方案。调慢触发周期、把指令缩到几行字，只线性摊薄了稳态消耗，并未切断概率推理与布尔判死的耦合：每次冷唤醒仍承受 `cr = 0` 全额输入计费，面对异常日志截断时输出仍会漂移，遭遇上游配额中断后积压任务照样在恢复瞬间齐射。凡能由本地文件状态、退出码或结构化账本判死的条件，必须彻底剥离自然语言循环，推理算力仅在脚本确认真实异常后介入。

### 3. POSIX/NTFS 锁语义分裂与宿主原生沙箱的异步双重死锁

多仓并行推进时，写在提示词里的“禁止改动基准测试”或“不得覆盖共享进度账本”不具备任何操作系统内核级的互斥效力。早期我曾用 OS 只读位保护基准测试文件，在 macOS POSIX 下因目录写权限允许直接解链替换而勉强可用，迁至 Windows 后却撞上 NTFS 在删除与重命名系统调用时对只读属性的硬拦截，导致 Git 检出分支与构建清理频报 `WinError 5`（拒绝访问）。下沉至进程间文件锁时，POSIX 建议锁（`fcntl.flock`）与 Win32 强制字节区间锁（`msvcrt.locking`）契约彻底分裂，NTFS 活跃目录句柄占用也会在热更新时触发 `WinError 32`（双内核裂缝弥合归第 2 篇，跨内核双锁协议归第 4 篇）。

更隐蔽的冲突出现在插件拦截层与宿主原生沙箱的边界。`Sulde v0.8.0` 曾试水在旁路钩子内加装跨进程写审批锁，试图硬拦截危险改动。但 Claude Code、Codex 与 Antigravity 各自维护异步原生沙箱与审批状态机，在钩子层叠加第二套有状态写锁后，双边失去统一时钟与协调通道：宿主异步放行或重试时，插件陈旧锁状态将其拒之门外，或钩子死等宿主绝不回传的信号，酿成双重死锁。这次碰撞促成 `v0.8.13` 确立 `advisory-v1` 零执行否决，将最终写权限完整归还宿主沙箱与人类工程师。

### 4. 三条工程路线的五维定量对照

前缀缓存物理规律与上述三类自然语言边界，将多 Agent 工程架构清晰划分为三条演化路线：零前置编排却把规则、改码与审查全塞进单窗口的纯长提示词单体，在同步钩子内叠加冷启重排与写审批拦截的重型插件，以及将控制、执行与验收按写权限物理切分的三层隔离控制面。前两条路线分别在长窗退化与同步阻塞锁死上付出了高昂代价，结合我七个月双机实测账本，三条路线在五个维度上的定量对照如下：

| 对比维度 | 纯长提示词单体（长会话混跑） | 强拦截重型插件（同步冷启 + 动态改权限） | 三层隔离控制面（现役架构） |
| :--- | :--- | :--- | :--- |
| **同步交互延迟** | 本地 `0 ms`，长序列首字延迟随窗口膨胀持续恶化 | 同步冷启子进程 `> 5,000 ms`（实测超时率 **`98.21%`**，`110 / 112`） | 进程内只读 SQLite FTS5 **`p50 = 1 ms`**，连续 `2,709` 次 `0` 超时 |
| **缓存稳定性** | 前缀静态，超限被动压缩（实测 `508.7K`）仍触发全窗重算 | 动态增删写工具击穿前缀（`cr = 0`），单轮计费放大 `6.8×–7.9×` | `74` 行常驻微内核 + 工具 Schema 冻结，单任务 `< 100K` + `180K/260K` 换舱 |
| **多宿主与跨系统** | 文本复制简单，多仓多宿主规则随迭代迅速漂移 | 绑定单一宿主钩子，POSIX 与 Win32/NTFS 锁语义严重分裂 | 纯标准库 Python、零 Shell、100% 零模型耦合，平权运行于三宿主双内核 |
| **并发与防篡改** | 无内核互斥，多会话并发写共享进度必然互相覆盖 | 写审批锁与宿主原生沙箱异步失步引发双重死锁 | 单写者 `.harness/` 账本 + 哈希建议校验 + 内核原子租约（零 `WinError 5`） |
| **缺陷拦截力** | 同会话自审受既有推理轨迹锚定，易放过隐蔽回归 | 仅限静态黑名单表层阻断，难辨系统性局部补丁退化 | `0`-Token 确定性脚本前置 + 干净上下文 `Gate 2` 盲审（终局通过率 `98.54%`） |

---

## 四、Prompt、零 Token 脚本与干净新会话的三向分流契约及系统适用边界

### 1. 六条工程底线向三向日常分流契约的收敛

将缓存物理规律与自然语言边界合拢到日常工程决策中，[系列总览（第 1 篇）](/zh/posts/overview-plugin-plus-bot/)里的六条工程底线可收敛为一条清晰的三向分流契约：新增任意约束或流程前，先在三秒内判定它该留在提示词里、焊进本地脚本，还是必须切出全新会话。留在 **Prompt** 中的内容严格承接零否决权限与前缀缓存冻结两条底线，只保留会话期绝对静态的语义契约，覆盖常驻控制面的 `74` 行 `SOUL.md` 微内核、派单编译期一次性拼入的仓级红线，以及 `Sulde` 在 `p50 = 1 ms` 内按 `advisory-v1` 旁路注入的只读历史经验；只要活跃会话内严禁增删工具 Schema、严禁原地切模，前缀即可稳定守住 `95%` 命中率，封死 `6.8×` 至 `7.9×` 计费放大。

凡输入输出边界明确、可用离散状态精确判死的校验与状态管理，全部承接单写者一致与确定性卸载两条底线，焊进 **`0` Token 本地确定性脚本**。这包括多仓全局账本在 `.harness/` 目录下的单写者落盘、替代操作系统只读位的哈希防篡改校验、规避多线程覆盖的内核级原子租约、脱敏正则扫描、例行健康预检与会话上下文水位监测。全部脚本坚持纯标准库 Python 实现、零外部 Shell 包装与零字节码污染，把原本依赖模型猜测或周期轮询的布尔判定压缩至 `< 1 s` 且消耗 `0` Token，同时把双内核与三宿主间的路径、编码和锁语义差异一次性消化在代码契约层。

凡需要独立推理视角、承担高风险代码改写或触及长窗退化边界的步骤，全部承接短命隔离熔断与盲审可逆回滚两条底线，必须通过**开启干净新会话**实施物理隔离。执行面为每项子任务派生上下文 `< 100K` 的短命 Worker，严守单终端并发 `<= 6`、大文件切片读 `<= 120` 行、单文件小块串行写盘与连续同错两次即停手的 `Fail-2` 熔断止损；控制面触及 `180K/260K` 水位后将任务锚点落盘 `.harness/` 并切换全新窗口归零前缀；合入主干前则拉起剥离作者对话历史与口头辩词的全新 `Gate 2` 独立红方盲审，规则与技能演进同步过量化回放门禁并留存字节级回滚能力。下图将这三向日常分流准则收束为一页决策速查卡：

![三层架构日常决策速查卡：该放 Prompt、脚本还是干净新会话](/images/posts/p01-fig3-decision-cheatsheet-styleC.png)

### 2. 三层隔离控制面的四条系统级适用与不适用边界

任何工程控制面都有明确的物理包络，越界使用同样会引入隐蔽故障。第一条是**单机本地文件系统边界**：`.harness/` 下的互斥锁完全依托单台 macOS APFS 或 Windows NTFS 内核提供的本地独占原子创建语义（具体双锁协议详见[第 4 篇](/zh/posts/bot-soul-microkernel-architecture/)）。一旦跨越 NFS、SMB 等网络共享挂载点，客户端属性缓存与网络远程调用重放会削弱独占创建的原子保证，这套本地锁也无法仲裁两台物理主机并发改写同一仓库。因此我的 Mac mini 与 Windows 双机协作仍严格依赖显式 Git 提交与清晰分支边界，绝不将本地目录锁当作跨机分布式锁使用。

第二条是**墙钟租约无单调栅栏序号的理论休眠窗口**：单机租约依据墙钟过期时间（默认 `7,200 s`）判活，并未引入外部共识签发的单调递增栅栏序号（Fencing Token）。若持锁 Worker 因系统休眠、合盖挂起或进程冻结而越过 TTL，接管者可合法替换旧锁并继续写入；倘若原冻结进程随后苏醒，并向不校验单调版本号的外部有状态接口发起破坏性写请求，理论上仍存极窄的滞后写竞态窗口。面对不可逆的外部写接口，业务侧必须自备幂等键或服务端乐观锁。

第三条是**同族模型面对未知硬件勘误的共模盲区**：零历史 `Gate 2` 盲审打破了同会话确认偏误，也在实盘中拦下 `#63` 与 `#76` 两起本地单测全绿的 P1 回归，但它只隔离上下文路径依赖，消除不了同一模型家族在预训练分布上的共同盲区。遇到未公开的芯片或驱动勘误、闭源二进制协议边界，或真实高并发流量才暴露的尾延迟与锁竞争时，实现者与盲审者可能同时遗漏。独立盲审抬高的是逻辑完备性下限，不能替代真机集成测试与压力实跑。

第四条是**几十行无副作用脚本的最小充分豁免**：`74` 行微内核、`.harness/` 编译、短命派发与独立盲审是用固定编排成本换取多仓长周期稳定性；若任务只是编写三五十行无外部副作用的本地脚本、做一次只读排查或早期界面探索，硬套整套拆单建锁流程反而让调度开销超过任务本身，直接单会话完成即可。确立了缓存物理学、自然语言上限与三层边界后，[第 2 篇](/zh/posts/sulde-evolution-v01-to-v12/)将下沉至执行面旁路插件 `Sulde`（`v0.1` 至 `v0.12`），从操作系统内核与 SQLite VFS 底层拆解同步钩子如何从 `98.21%` 超时压降至 `1 ms` 只读检索，以及 Min-Max 假命中、`WinError 193` 假空日志与四道跨内核裂缝的根因修补。
