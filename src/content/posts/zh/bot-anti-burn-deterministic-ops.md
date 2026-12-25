---
title: "25 分钟耗掉 8,464 万 Token 后：零 Token 预检、双维哨兵与热换舱运维"
subtitle: "从 123 个积压定时会话的配额重置惊群，到跨调用共享退避、双维非缓存哨兵、四态排水换舱与全五篇收官总账"
description: "从 123 个积压定时会话的配额重置惊群，到跨调用共享退避、双维非缓存哨兵、四态排水换舱与全五篇收官总账"
lang: "zh"
slug: "bot-anti-burn-deterministic-ops"
translationKey: "sulde-series-05"
pubDate: 2026-12-24
series: "三层写隔离控制面与 Sulde 工程实录"
seriesOrder: 5
tags:
  - "防空烧"
  - "确定性运维"
  - "共享退避"
  - "热换舱"
author: "EthanReedLabs"
readingTimeMinutes: 17
draft: false
heroImage: "/images/posts/p05-fig1-antiburn-defense-pipeline-styleC.png"
---

> **实证基线**：本篇为五篇工程手记的收官篇，承接 [第 4 篇（`74` 行 `SOUL.md` 微内核、`.harness/` 单写者双锁与 `Gate 2` 红方盲审）](/zh/posts/bot-soul-microkernel-architecture/)，记录多仓控制面从 `Gen 3` 到 `Gen 4` 进入 7×24 无人值守运行后收敛出的确定性防空烧管线与会话生命周期经济学。统一口径与全版本真值见 [系列总览（第 1 篇）](/zh/posts/overview-plugin-plus-bot/)。

---

## 一、配额重置惊群动力学、零 Token `--precheck` 与跨调用共享退避熔断

### 1. 调度器 `catch-up` 积压重放：`123` 个定时会话的 `25` 分钟空烧

第 4 篇收口单写者控制面与红方盲审后，单次跨仓交付的断流与回归已稳定受控，但 7×24 无人值守运行很快暴露了另一类成本放大链路。`Gen 3` 早期，我为二十余个代码仓配置了构建状态、依赖漂移与遗留告警的定时巡检，由宿主机定时器直接拉起 Agent 会话执行检查、读日志并判定是否上报。配额充裕时，单次巡检只耗几万 Token，开销隐藏在日常账单里；直到某次上游配额触顶，调度器内置的 `catch-up` 积压队列在冷却窗口内持续囤积漏触发任务，为恢复后的并发重放埋下引信。

配额窗口恢复的瞬间，调度器按积压队列一口气放行了 **`123`** 个滞留定时会话。这批会话在同一秒内并发冷启动，各自载入完整系统指令、工具定义与冗长构建日志发起推理，随即把共享配额池再次压入限流，陷入“回退重试 → 满载重发完整前缀 → 再撞限流”的负反馈风暴，短短 **`25` 分钟耗掉 `8,464` 万（`84.64M`）Token**，而整场风暴期间没有任何仓库发生真实故障。判断“仓库当前是否存在异常”本是输入输出可枚举的确定性布尔判定，在证实异常前先唤醒大模型，等于拿高单价前缀预填充算力执行本该毫秒落盘的本地条件分支。

### 2. 纯标准库 `--precheck`、淘汰“单任务退避”与跨调用共享熔断

压住巡检空烧的第一步，是将所有周期任务入口前置为纯标准库零 Token 探针 `--precheck`。定时器优先执行零依赖本地 Python 脚本，直接核对退出码、清单哈希与日志增量。仓库健康时探针直接返回 `exit 1`，全程消耗 **`0` Token、拉起 `0` 个会话**；唯有检出已证实的结构化异常才返回 `exit 0`，把压缩后的最小载荷交给执行面。控制面 `30` 项自动化回归单测专门分配了 **`21` 项零 Token 预检单测**，覆盖损坏状态自愈、锁冲突、时钟边界与零副作用退出（另 `9` 项覆盖核心门禁）。

然而仅靠 `--precheck` 拦不住上游故障或配额恢复后的第 2 波重放风暴。收敛阶段我首先评估并淘汰了常规的“单任务独立内存或单仓文件退避”——每个巡检脚本各自在失败后从 `300` 秒起步等待，按自身失败次数独立递增冷却。这种设计放在单仓库脚本里看似自洽，放到 `20` 个以上代码仓共享同一上游配额池的宿主机环境中却必然失效：一旦配额耗尽或上游网关抖动，同一时间窗口内触发的二十余个巡检会集体失败，并同步把各自独立的计时器对齐到 `t + 300s`。五分钟窗口一到，这批脚本仍会在同一秒内同步齐射，把刚恢复一点余量的配额池瞬间压回限流态，演变为周而复始的同步振荡。

为在物理上打散同步齐射，我将退避水位升级为**跨调用共享的本地原子熔断状态文件**，指数冷却区间锁定 **`[300s, 21600s]`**（从 `5` 分钟起步，每次连续失败翻倍，封顶 `6` 小时）。所有周期任务启动前统一读取同一份共享状态文件中的 `failures` 与 `next_allowed_ts`，写盘必经同目录临时文件执行 `flush`、`os.fsync` 与 `os.replace` 原子替换，避免定时进程中途被杀留下半截损坏 JSON。如此一来，只要任意一个首探任务撞上上游失败并原子落盘，全局冷却水位立刻抬升；紧随其后到点的其余十余个巡检在毫秒级本地时间戳比对阶段就直接短路退出，将多仓并发惊群压成单次零成本文件读取。

与跨调用共享熔断配套收口的还有执行止损与日志约束。一方面，**`Fail-2` 两败止损**写进控制面硬规程：同一检查连续失败或流式断流满 `2` 次立刻停手、落盘现场并释放租约锁；在 `.harness/telemetry.tsv` 的 `N = 137` 场实盘记录中，任务内返工峰值严格锁死 `2` 次，**`0` 例突破 `Fail-2` 上限**。另一方面，测试与构建输出强制重定向至本地日志，模型仅通过有界尾读拉取末尾 **`<= 50` 行**关键报错，切断上下文被数千行堆栈撑爆的路径。

![从 84.64M 重试风暴到 Gen 4 四阶防空烧确定性管线](/images/posts/p05-fig1-antiburn-defense-pipeline-styleC.png)

---

## 二、从单维总量误报到缓存等价费率拐点：双维非缓存哨兵设计

压住定时惊群后，监控侧暴露了第二处度量失真。我最初接入了一条按 `total_tokens` 绝对值触发的单维预算告警，上线数日便连续发出 **`3` 次误报**——三次均为 Prefix KV Cache 命中率超过 `90%` 的正常大任务，输入总量虽高，绝大部分走低折扣缓存读路径，折算费用很低。与此同时，中等体量的冷重算支出却被彻底漏掉：如 [第 1 篇](/zh/posts/overview-plugin-plus-bot/) 核验的缓存倍率，前缀失效（`cr = 0`）会使单轮有效计费放大 `6.8×` 至 `7.9×`；回溯账本后确认，历史 **`46.6%`** 的非缓存输入费用耗在 `cr = 0` 冷重算上，而这类任务总量远未触及单维总量上限。

我随后测试并淘汰了第二套备选方案——“按单轮输入突增告警”，只要相邻两轮非缓存输入跃升倍数超标即拦截。这套方案在实盘中频频误杀合法冷启动大任务：干净上下文执行节点启动复杂扫描或跨模块重构时，首轮必然载入 `40K–80K` 未缓存协议与源码，随后在次轮起稳步回到 `95%` 以上高缓存复用。单轮突增判据分不清“正常首轮建仓”与“长会话反复击穿前缀的持续冷重算”，告警必须锚定累计非缓存支出与缓存命中率的联合分布。

双维非缓存哨兵的阈值直接源自缓存等价单价斜率的翻倍拐点。按主流推理接口的计费权重核算（缓存命中读折扣 `0.1×`，未命中按隐式接口 `1.0×` 或显式 `5` 分钟写缓存 `1.25×` 计费），当会话维持 `95%` 稳态缓存命中时，每处理 `1` 个真实输入 Token 的等价计费仅为 `0.95 × 0.1 + 0.05 × (1.0..1.25) = 0.145×–0.158×`；一旦命中率跌破 **`80%`**，等价单价立即翻倍至 **`> 0.28×–0.33×`**（`0.80 × 0.1 + 0.20 × (1.0..1.25)`），在线上轨迹中几乎必然对应至少一次上游前缀断裂、定时重放或旧窗冷唤醒。由此锁定两条互补判据：无论命中率高低，累计非缓存输入达到 **`noncache >= 25M`** 触发 **`HARD_NONCACHE_BURST`** 兜底绝对上限；达到 **`noncache >= 10M`** 且 **`cache_hit < 80%`** 触发 **`CACHE_COLLAPSE_BURN`**，精准截停中等体量缓存雪崩。

| 监控方案 | 判别依据 | 高缓存正常大任务（`> 90%` 命中） | 合法冷启动大任务（首轮建仓） | 中等体量 `cr = 0` 冷重算（占 `46.6%` 支出） |
| :--- | :--- | :--- | :--- | :--- |
| **单维总量告警（已废止）** | 仅看 `total_tokens` 绝对上限 | 频繁误报（历史连续误报 `3` 次） | 偶发误报 | 总量未触顶，长期漏报 |
| **单轮突增告警（已淘汰）** | 仅看相邻轮次非缓存跳变倍数 | 静默放行 | 频繁误杀首轮冷启动扫描 | 易被拆碎的重试掩盖 |
| **双维非缓存哨兵（现役）** | `noncache >= 25M`，或 `noncache >= 10M` 且 `cache_hit < 80%` | 非缓存占比极低，静默放行 | 单轮冷启远低于 `10M`，静默放行 | 命中率跌破 `80%` 拐点立刻拦截 |

为了在无人值守环境里彻底摆脱第三方依赖与配置漂移，我将第一节的跨调用共享指数退避状态机、本节的双维非缓存哨兵以及 `record_probe_outcome` 落盘闭环收敛进同一纯标准库模块，形成以下 **`74` 行**硬化切片，负责 `[300s, 21600s]` 防溢出移位退避、双维阈值判定、同目录临时文件 `fsync + os.replace` 原子替换以及损坏 JSON 自动回落安全初态：

```python
import json, math, os
from pathlib import Path

def _check_nonneg_int(val: object, name: str) -> int:
    if isinstance(val, bool) or not isinstance(val, int) or val < 0:
        raise ValueError(f"{name} must be a non-negative int")
    return val

def _check_finite_nonneg(val: object, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val) or val < 0:
        raise ValueError(f"{name} must be a finite non-negative float")
    return float(val)

def next_backoff_sec(failures: int, base: int = 300, cap: int = 21600) -> int:
    fails = _check_nonneg_int(failures, "failures")
    b, c = _check_nonneg_int(base, "base"), _check_nonneg_int(cap, "cap")
    if b == 0 or c == 0 or b > c:
        raise ValueError("base and cap must be positive ints with base <= cap")
    return 0 if fails == 0 else min(c, b << min(fails - 1, c.bit_length()))

def check_noncache_sentinel(noncache_tokens: int, cache_hit_rate: float) -> tuple[bool, str]:
    nc = _check_nonneg_int(noncache_tokens, "noncache_tokens")
    rate = _check_finite_nonneg(cache_hit_rate, "cache_hit_rate")
    if rate > 1.0:
        raise ValueError("cache_hit_rate must be in [0.0, 1.0]")
    if nc >= 25_000_000:
        return True, "HARD_NONCACHE_BURST"
    if nc >= 10_000_000 and rate < 0.80:
        return True, "CACHE_COLLAPSE_BURN"
    return False, "OK"

def load_breaker_state(state_path: Path) -> dict[str, float | int]:
    default: dict[str, float | int] = {"failures": 0, "next_allowed_ts": 0.0}
    try:
        data = json.loads(Path(state_path).read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return default
        return {
            "failures": _check_nonneg_int(data["failures"], "failures"),
            "next_allowed_ts": _check_finite_nonneg(data["next_allowed_ts"], "next_allowed_ts"),
        }
    except (OSError, ValueError, KeyError, TypeError):
        return default

def save_breaker_state(state_path: Path, state: dict[str, float | int]) -> None:
    if not isinstance(state, dict) or "failures" not in state or "next_allowed_ts" not in state:
        raise ValueError("state must contain failures and next_allowed_ts")
    clean = {
        "failures": _check_nonneg_int(state["failures"], "failures"),
        "next_allowed_ts": _check_finite_nonneg(state["next_allowed_ts"], "next_allowed_ts"),
    }
    p = Path(state_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.parent / f".{p.name}.{os.getpid()}.tmp"
    try:
        with tmp.open("wb") as fh:
            fh.write((json.dumps(clean, sort_keys=True) + "\n").encode("utf-8"))
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(str(tmp), str(p))
    finally:
        tmp.unlink(missing_ok=True)

def record_probe_outcome(
    state_path: Path, succeeded: bool, now_ts: float, base: int = 300, cap: int = 21600
) -> dict[str, float | int]:
    if not isinstance(succeeded, bool):
        raise ValueError("succeeded must be a bool")
    now, cur = _check_finite_nonneg(now_ts, "now_ts"), load_breaker_state(state_path)
    fails = 0 if succeeded else int(cur["failures"]) + 1
    delay = next_backoff_sec(fails, base=base, cap=cap)
    nxt = {"failures": fails, "next_allowed_ts": 0.0 if succeeded else now + delay}
    save_breaker_state(state_path, nxt)
    return nxt
```

这段切片重点兜住三处无人值守边缘故障：一是 `next_backoff_sec` 将左移位数钳位至 `cap.bit_length()`，防止极端连败次数触发超大整数移位；二是 `save_breaker_state` 先校验再经同目录临时文件 `fsync + os.replace` 原子替换并在 `finally` 清理残留，避免定时任务被强杀时截断原 JSON；三是入口统一拦截 `bool`、`NaN/Inf` 与负值，`load_breaker_state` 遇损坏文件安全回落初态，确保预检通道持续自愈。

---

## 三、会话空间生命周期与流式传输边界：四态排水换舱、`#78814` 悬垂卡与静默断流治理

### 1. 从 `508.7K` 被动压缩与 `25` 字符命名死锁，到 `180K/260K` 四态排水换舱

后台空烧与告警失真收口后，`Gen 4` 交付现场暴露出两类会话空间与命名边界故障。早期复用主控窗滚至 **`508.7K`** Token 才触发被动压缩，单轮维护与中段注意力衰减均已失控；几场冲至 **`325K–461K`** 的超长架构会话更反复卡死在流式 `EOF` 或 HTTP `503` 重试循环。另一起事故源自标识截断：一次派单使用了 **`25` 字符**的 Worker 名称，触发宿主对内部标识的 **`24` 字符**截断，导致派单注册名与 `SwarmWait` 订阅名永久失配而死锁。执行面遂锁定两项硬约束：单任务 Worker 上下文严控 **`< 100K`**（日常 `< 80K`），Worker 命名严格 **`<= 20` 字符**。

针对主控换舱，我淘汰了到达硬阈值直接强清会话的粗暴做法——强截调度窗会把在途子代理变成孤儿并撕裂交接态。我在 `session_watermark.py` 中收敛出 **`180K` 软阈 / `260K` 硬阈**四态排水热换舱状态机：低于 `180K` 处于 **`OK`** 态，维持前缀冻结；跨过 `180K` 进入 **`SOFT_ROTATE`**，停止接新需求并将各仓起点哈希、在途锚点与未决验收写入单写者 `.harness/`；到达 `260K` 时严查 **`active_swarms > 0`**——存在在途子代理即进入 **`DRAIN_THEN_ROTATE`** 排水态，绝不强杀半成品，待在途数归零再执行 **`HARD_ROTATE`** 换舱。长期事实全沉淀在 `.harness/`，新窗从极短锚点冷启动即可无损接续。

### 2. `#78814` 旧卡悬垂指针、`~66KB` 静默断流与看板减法核算

热换舱上线初期，宿主机侧栏交互暴露了一处极易被忽略的悬垂指针陷阱。主控按规程切入新窗后，侧栏中尚未结案的旧待办卡片仍把底层会话句柄 **`Item.chatId`** 绑定在退役的巨型旧窗口上；操作者在侧栏连续误点 **`2` 次**旧卡按钮，竟直接把显存 KV 缓存早已被服务端逐出的退役窗重新拉起，两次全量冷重算瞬间耗掉 **`820K`** Token。根因在于换舱动作只切换了对话窗口，未同步切断外部 UI 索引对退役会话句柄的引用。当天我将热换舱清单固化为成对原子动作——**新窗创建后立刻建新卡，旧卡当场结案封存**——并将最小复现提交上游 Issue **`#78814`**。

另一类大额非缓存损耗发生在执行面流式写入链路上。我曾让执行节点在一轮对话内并发改写跨多份文档的约 **`~66KB`** 内容，试图减少往返轮次，实测结果却适得其反：模型在单个 Tool Call 内连续生成 `~66KB` 巨型参数 JSON 的漫长静默期里，SSE 流式通道与上游反向代理由于迟迟收不到可落地的结构帧，频繁触发空闲读超时并直接断连；客户端自动重连回滚半截工具调用后又连撞服务端冷重算，单场级联放大出 **`76` 次 API 错误**、**`9` 次冷重算**与 **`2.78M`** 非缓存损耗。此后执行面读写 I/O 纪律永久锁定为两项小块约束：**读取大文件单次切片 `<= 120` 行，写入一律单文件串行小块落盘**，把单次生成的静默耗时压在网关超时线以内，整体完成耗时反而更低且连接稳定。

长期运行的缓存经济学同样要求敢于对负收益功能做减法。`Gen 3` 曾为主控每轮回复末尾加上自动重绘的 Markdown 进度状态看板，方便随时查看多仓进展；两周账本核算却证实其净收益严格为负：每轮白耗数百高单价输出 Token，历史旧看板更永久留在对话历史前缀中，持续拉高后续输入计费并加快主控撞上 `180K` 换舱线。`Gen 4` 直接**彻底撤回对话内 Markdown 状态看板**，将任务进度观察全部交还宿主机自带的 **`0`-Token 原生视图**。

![180K/260K 四态排水热换舱、#78814 旧卡悬垂指针与 ~66KB 流式断流治理](/images/posts/p05-fig2-watermark-rotation-and-card-trap-styleC.png)

将四态排水换舱判定与第一节配套的 $O(1)$ 有界日志尾读整合为无外部依赖的纯标准库模块后，形成以下 **`57` 行**硬化代码切片，完整覆盖非法水位顺序与布尔参数拦截、普通文件 `lstat` 核验、从文件末尾反跳 `max_bytes` 的常数内存截断以及跨多字节 UTF-8 字符边界的安全尾读解码：

```python
import os
import stat
from pathlib import Path


def _require_nonneg_int(val: object, name: str) -> int:
    if isinstance(val, bool) or not isinstance(val, int) or val < 0:
        raise ValueError(f"{name} must be a non-negative int")
    return val


def _skip_utf8_continuation(raw: bytes) -> bytes:
    idx = 0
    limit = min(3, len(raw))
    while idx < limit and (raw[idx] & 0xC0) == 0x80:
        idx += 1
    return raw[idx:]


def evaluate_watermark(
    used_tokens: int, active_swarms: int, soft: int = 180_000, hard: int = 260_000
) -> str:
    used = _require_nonneg_int(used_tokens, "used_tokens")
    swarms = _require_nonneg_int(active_swarms, "active_swarms")
    s = _require_nonneg_int(soft, "soft")
    h = _require_nonneg_int(hard, "hard")
    if s == 0 or s >= h:
        raise ValueError("require 0 < soft < hard")
    if used >= h:
        return "DRAIN_THEN_ROTATE" if swarms > 0 else "HARD_ROTATE"
    return "SOFT_ROTATE" if used >= s else "OK"


def read_tail_lines(log_path: Path, max_lines: int = 50, max_bytes: int = 65536) -> list[str]:
    limit = _require_nonneg_int(max_lines, "max_lines")
    budget = _require_nonneg_int(max_bytes, "max_bytes")
    if budget == 0:
        raise ValueError("max_bytes must be > 0")
    if limit == 0:
        return []
    path = Path(log_path)
    try:
        st = path.lstat()
        if not stat.S_ISREG(st.st_mode):
            return []
        with path.open("rb") as fh:
            size = fh.seek(0, os.SEEK_END)
            if size == 0:
                return []
            start = max(0, size - budget)
            fh.seek(start)
            raw = fh.read(budget)
    except OSError:
        return []
    if start > 0:
        raw = raw.split(b"\n", 1)[1] if b"\n" in raw else _skip_utf8_continuation(raw)
    return raw.decode("utf-8", errors="replace").splitlines()[-limit:]
```

在实现细节上，`read_tail_lines` 专门消除了大日志尾读的两个常见缺陷：对于数 GB 的多行构建日志，函数从文件末尾向前反跳 `max_bytes` 字节，仅消耗常数级内存，并在 `start > 0` 且窗口内存在换行符时直接丢弃首段残行，确保不会把半行脏字节或被腰斩的中文字符送入上下文；而对于整份日志不含换行符的极端单行压缩输出，`_skip_utf8_continuation` 最多跳过窗口起首 `3` 个 UTF-8 续字节（`10xxxxxx`），精准对齐到下一个完整码点后再解码，避免把无辜中文日志前缀撕成乱码替换符。同时，`evaluate_watermark` 严格校验 `0 < soft < hard` 与非负整数契约，杜绝配置倒置导致换舱保护静默失效。

---

## 四、全五篇七个月实证总账、三阶段渐进落地标尺与无人值守运维边界

### 1. 主线 A 与主线 B 七个月生产总账与三阶段渐进落地路线

回看全系列五篇工程手记，所有看似分散的护栏其实沿同一条因果链条展开：第 1 篇从 Prefix KV Cache 计费与算力放大出发确立三层写权限隔离；第 2 篇与第 3 篇记录旁路插件 `Sulde` 在 `v0.1.0` 至 `v0.13.6` 之间将同步检索压到 `1 ms` 零超时、磨平双内核差异，并借零模型耦合与帕累托门禁封顶稳态；第 4 篇拆解 `74` 行 `SOUL.md` 微内核、单写者 `.harness/` 双锁与剥离作者辩词的 `Gate 2` 盲审；本篇则补齐 7×24 无人值守下的零 Token 预检、双维哨兵与热换舱收口。截至 `2026-12-23`，两套现役底座跨越七个月的实盘账本如下：

| 现役底座 | 演进跨度与资产规模 | 关键前后对照实测（100% 现役账本） |
| :--- | :--- | :--- |
| **主线 A：Sulde 旁路插件**<br>（第 2–3 篇） | `v0.1.0 -> v0.13.6`，累计 **`1,866`** 次提交、**`26`** 个 Git 标签；**`400`** 篇 SHA-256 锁定规范、`29` 项技能、`379` 个 `test_*.py` | 同步记忆检索由超时率 `98.21%` 降至连续 **`2,709`** 次 **`0`** 超时（`p50 = 1 ms`）；知识库快路径连续 **`1,616`** 次 **`0`** 超时；30 分钟真实采纳率 **`61.35%`**；100% 零模型耦合；信封剥离降误报 `58.97%` |
| **主线 B：跨项目控制面**<br>（第 1、4–5 篇） | `Gen 0 -> Gen 4`，**`74`** 行 `SOUL.md` + `.harness/`；覆盖 **`23`** 个代码仓，实盘 **`N = 137`** 场编排、**`397`** 个子代理实例 | 流式断流率由 `37.50%` 降至 `5.00%`（场次 **`-86.7%`**、单实例 `-73.7%`）；`100%` 守并发 `<= 6` 与 `Fail-2`；终局 `Gate 2` 通过率 **`98.54%`**（`135/137`，拦截 `#63` 与 `#76`）；控制面 **`30`** 项单测（`21` 预检 + `9` 门禁）全绿 |

落地整套机制切忌首日全量铺开，更稳妥的做法是按副作用风险分三阶段渐进落盘并用账本核验。**Day 1（零侵入止血底线）** 先固化单人习惯：活跃会话冻结工具与模型，脚本检查与流式重试套上 `Fail-2`，命令输出落盘且尾读 `<= 50` 行，执行面严守切片读 `<= 120` 行与单文件串行小块写。**Week 1（多仓隔离骨架）** 将常驻提示词裁为 `< 100` 行微内核（如 `74` 行 `SOUL.md`），账本与确定性门禁收口进单写者 `.harness/`，合入前切入零历史干净盲审。**Month 1（零 Token 运维与减法）** 全面前置 `--precheck` 与 `[300s, 21600s]` 共享退避，上线双维哨兵与 `180K/260K` 热换舱（新窗建新卡、旧卡即时结案），并按 `telemetry.tsv` 清理负收益装饰与旧规则。

![五篇工程机制三阶段渐进落地路线图（Day 1 / Week 1 / Month 1）](/images/posts/p05-fig3-five-part-adoption-checklist-styleC.png)

### 2. 无人值守运维自身的三条物理边界与系列收官

确定性管线消灭了已知的结构化浪费，但无人值守运维体系自身仍受三条物理边界约束。第一条是 **`--precheck` 确定性探针的假阴性盲区**：本地纯标准库脚本只覆盖退出码、哈希漂移、日志错误模式与阈值越界等已建模结构化指标，无法察觉尚未编码进探针的新型静默逻辑降级——例如上游接口仍返回 HTTP `200` 且格式合法，但语义载荷已被静默截断或质量持续滑坡。因此 `--precheck` 负责拦截高频空烧，仍须搭配低频端到端金丝雀探活与周期抽检兜底。

第二条是 **全局共享退避熔断的冷却延迟权衡**：二十余个仓的巡检共用一份退避状态文件，从根源上消灭了配额重置时的同步齐射，代价是在异源故障间引入冷却耦合。一旦某条高抖动外部通道或短暂网络波动将共享冷却窗推高至数千秒乃至 `21,600s`，另一仓库同期突发的独立真故障也会被迫等待全局冷却结束。实际部署时应按故障域拆分状态文件（将共享上游配额的模型探测与纯本地构建检查隔离），并保留人工清零状态文件的紧急恢复通道。

第三条是 **固定 `180K/260K` Token 换舱线对不同信息密度任务的静态近似局限**：原始 Token 总量只是衡量有效注意力容量的粗略代理。灌满重复构建日志的 `180K` 窗口与塞满跨模块不变量推演的 `120K` 窗口，对中段注意力的消耗并不等同——高密度推演往往在触及 `180K` 之前便已出现隐蔽遗忘，而 `10K` 以内的轻量小改动又完全不必套用换舱与建卡流程。双水位线只能作为保守上界，须随 `telemetry.tsv` 的返工与断流变化持续校准。

七个月的跨双机、三宿主实盘演进最终收敛为一条朴素的工程纪律：先靠生产账本度量真实损耗，再决定是否增加一条确定性护栏；任何在连续运行中量不出流式断流下降、前置返工收敛或非缓存支出降低的规则与界面装饰，都应当像那块对话内 Markdown 状态看板一样果断撤回。全系列五篇工程手记至此全部收官，完整版本演进脉络、跨篇口径锚点与原始实证数据均汇集于统一真值索引 [系列总览（第 1 篇）](/zh/posts/overview-plugin-plus-bot/)，供按需交叉检索与复现。

| 篇次 | 工程手记标题与直达链接 | 核心深讲层级 |
| :--- | :--- | :--- |
| **总览** | [系列总览（第 1 篇）](/zh/posts/overview-plugin-plus-bot/) | `v0.1.0 -> v0.13.6` 与 `Gen 0 -> Gen 4` 全量实证真值表 |
| **第 1 篇** | [137 场多 Agent 生产交付复盘：拆掉单层长 Prompt，改用三层写权限隔离控制面](/zh/posts/overview-plugin-plus-bot/) | Prefix KV Cache 失效物理学、三层写权限隔离与三向分流 |
| **第 2 篇** | [从 `98.21%` 超时到 `1` 毫秒只读 FTS5：同步热路径存储与双内核契约（Sulde `v0.1`–`v0.12`）](/zh/posts/sulde-evolution-v01-to-v12/) | 进程内只读 FTS5、Min-Max 标尺校准与 POSIX/NTFS 四类裂缝 |
| **第 3 篇** | [零模型耦合、亚两毫秒影子观测与四维帕累托门禁：Sulde `v0.13` 稳态工程治理](/zh/posts/sulde-evolution-v13-governance/) | 零模型耦合、`< 2.0 ms` 影子观测、四维帕累托门禁与 `v0.13.6` 封顶 |
| **第 4 篇** | [74 行微内核、跨内核双锁与红方盲审：23 仓单写者控制面实录](/zh/posts/bot-soul-microkernel-architecture/) | `74` 行 `SOUL.md`、`gate.py` 跨内核双锁、`Gate 2` 盲审与 `N = 137` 归因 |
| **第 5 篇** | 25 分钟耗掉 8,464 万 Token 后：零 Token 预检、双维哨兵与热换舱运维（本篇） | 零 Token `--precheck`、跨调用退避、双维哨兵、四态换舱与运维边界 |
