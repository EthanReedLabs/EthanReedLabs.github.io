---
title: "74 行微内核、跨内核双锁与红方盲审：23 仓单写者控制面实录"
subtitle: "从 13,708 字重模板与 37.50% 流式断流，到 .harness/ 单写者控制面、跨内核二级收割双锁与 98.54% 终局盲审"
description: "从 13,708 字重模板与 37.50% 流式断流，到 .harness/ 单写者控制面、跨内核二级收割双锁与 98.54% 终局盲审"
lang: "zh"
slug: "bot-soul-microkernel-architecture"
translationKey: "sulde-series-04"
pubDate: 2026-12-23
series: "三层写隔离控制面与 Sulde 工程实录"
seriesOrder: 4
tags:
  - "微内核"
  - "单写者控制面"
  - "跨内核双锁"
  - "红方盲审"
author: "EthanReedLabs"
readingTimeMinutes: 19
draft: false
heroImage: "/images/posts/p04-fig1-soul-microkernel-role-matrix-styleC.png"
---

> **实证基线**：本文承接 [第 2 篇](/zh/posts/sulde-evolution-v01-to-v12/) 与 [第 3 篇](/zh/posts/sulde-evolution-v13-governance/) 稳态封顶的单会话旁路插件 Sulde（`v0.13.6`），完整拆解跨项目单写者控制面 `Gen 0 -> Gen 2`（含 `Gen 4` 双锁与编译契约收口）的底层机理与实盘账本。全部遥测核验自 `.harness/telemetry.tsv`（`2026-12-06T12:36:22Z` 至 `2026-12-23T12:39:43Z`，`10` 个活跃交付日，覆盖 `23` 个脱敏代码仓与工作区，共 **`N = 137`** 场生产编排、**`397`** 个子代理实例）。真值索引见 [系列总览（第 1 篇）](/zh/posts/overview-plugin-plus-bot/)。

---

## 一、`74` 行 `SOUL.md` 微内核与 `.harness/` 单写者编译链路

### 1.1 Gen 0 调度兼编码失控与 `74` 行 `SOUL.md` 行空间预算

单仓场景下，单一会话既拆需求又改源码尚可勉强运转；但并行交付扩至 `23` 个脱敏代码仓后，Gen 0“调度兼编码”在注意力与上下文两端同步失控。主控一边拆任务、一边直读源码并跑单测，窗口迅速被构建日志填满，复合需求后半句的验收条件频频丢失。我曾试过两条折衷路线：其一是把各仓禁忌与发版检查表持续塞进常驻提示词，结果前缀体积膨胀且稀释核心禁令权重；其二是在主控内临时切角色兼写代码，却与插件派单技能撞出双轨冲突，直至 Sulde `v0.13.3` 在 Antigravity 上停泊 `8` 项派单技能、仅留 `21` 项认知技能才彻底切断。

彻底止血的做法是将常驻主控压为 **`74` 行 `SOUL.md` 微内核**，剔除一切单仓细则与长示例。这 `74` 行按调用频次与风险等级切分为五块核心原语：第一块划定硬性职责禁区，控制面只做拆单、编译派单、状态推进与终局收口，严禁直读大源码、改业务文件或跑长构建；第二块固化三元组防塌缩拆单与并发硬护栏；第三块声明触及软硬双水位时的锚点落盘与换舱边界（四态排水换舱见 [第 5 篇](/zh/posts/bot-anti-burn-deterministic-ops/)）；第四块锚定 `.harness/` 单写者写权；第五块锁定所有改动合入前必过零历史红方盲审。

在五块原语中，直接决定并行交付下限的是**防塌缩拆单规程**。真实开发需求通常以口语复合句给出，例如要求“修好接口解析报错，顺带补齐回归用例并核对打包配置”。在单轮上下文压力下，执行节点极易做完第一项便顺势宣称完工，把后半句静默丢弃。`SOUL.md` 强制规定每条子任务必须写成完整的三元组——**“动词 + 对象 + 验收产物”**，并在编译派单前固定执行一项自检反问：“如果只完成第 1 项，原需求里的哪半句会被遗漏？”凡能检出漏项，均拆分为独立可验收子任务并独立分配干净执行窗口。配合单终端活跃并发上限，过去 **`N = 137`** 场生产编排累计拉起 **`397`** 个子代理实例，单场均值 **`2.90`**、中位数 **`3`**、分布区间 **`[1, 6]`**，**`100%`** 守住并发 `<= 6` 的物理护栏。

### 1.2 `.harness/` 单写者账本收口、`Protocol V3.0` 瘦身与按仓编译注入

主控微内核压缩至 `74` 行后，下一个并发冲突点出现在全局运行态存储上。Gen 2 之前，任务进度、排查摘要与临时锁清单分散在各个业务仓内，多个并行 Worker 同时向同一仓库写进度时极易互相覆盖，甚至把过程文件误带进业务提交历史。为此我将全部跨仓可变状态收拢至业务仓之外的独立目录 **`<CONTROL_PLANE>/.harness/`**，实行严格的**单写者隔离**：全局推进态 `state.md`、已核实教训 `lessons.md`、锁目录 `locks/`、全量编排账本 `telemetry.tsv` 以及结构化规则表 `repo_guardrails.json`、`cross_repo_contracts.json`，写权限全部收归控制面独占；执行面 Worker 对账本保持只读，或仅经受控脚本交互，从目录写权限层彻底消除多写者覆写竞态。

账本与仓级细则迁出后，初代跨仓协议 `Protocol V2.0` 的载荷膨胀立刻暴露：全套规程达 `23` 节，正文 **`7,791`** 字符、全模板 **`13,708`** 字符。逐节审计后，我在 `V2.0 -> V3.0` 重构中合计砍掉 **`8,699`** 个全模板字符，其中正文净减 **`58.00%`**（`7,791 -> 3,272`）、全模板净减 **`63.46%`**（`13,708 -> 5,009`，含 `12/22` 去重再减 `19.9%` 正文与 `24.0%` 全模板）。被砍掉的 `8,699` 字符集中在三类负收益载荷：要求 Worker 逐工具调用追写事件流的条款（单场仅过程复述便耗 **`15K–35K` Token**）、每单复读的全局工程常识，以及角色扮演修辞与重复提示。

仓级红线脱离常驻提示词后，改由控制面在派单编译期按目标仓键静态注入，当前维护 **`6`** 个高频核心仓的专属护栏与 **`3`** 组跨仓接口契约。线上一次典型事故证实了编译期静态注入的不可替代性：某有状态接口服务在重构运行期模块时顺带改动了参与摘要计算的内部字段，导致服务端计算的 **`executor_digest`** 发生变化；由于当次执行节点未在跨仓兼容映射表中保留旧摘要过渡项，新版本上线后全部存量在途会话在下一轮续传请求中全线返回 **HTTP `409 Conflict`**。跨仓兼容约束无法寄望模型凭记忆遵守，将这类零容错契约登记到 `cross_repo_contracts.json` 并在每次派单编译阶段按仓自动拼入任务包后，同类破坏性变更再未越过编译门禁。

![74 行 SOUL.md 微内核、.harness/ 静态编译注入与三档 role_matrix 分工](/images/posts/p04-fig1-soul-microkernel-role-matrix-styleC.png)

派单编译器本身必须做到确定性、零外部依赖且拒绝一切畸形输入。下面的 `54` 行纯标准库 Python 实现对应 `compile_dispatch_brief` 的核心逻辑：它在拼装 `Protocol V3.0` 任务包前硬性校验目标仓键、任务编号与契约正文非空，封死布尔值伪装并发上限，严格检查活跃 Worker 数量落在 `[1, 6]` 区间且全部命名唯一、非空并不超过 `20` 字符（规避超长标识被宿主截断引发等待死锁），最后只把命中当前 `repo_key` 的仓级护栏与关联跨仓契约静态编译进任务包，并锁定不可变执行边界与 `.harness/` 单写者纪律。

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

---

## 二、零 Token `.harness/scripts/gate.py`：跨内核双锁线性化协议与 Hunk 增量反作弊

### 2.1 外部 `base_sha`、Git Blob SHA-1 建议锁与跨内核二级收割双锁协议

多仓并行进入合并验证阶段时，两类绕过行为单靠提示词拦不住：一是执行节点在仓内用 `git commit --amend` 或变基改写历史，使基于仓内基准的差异核查失真；二是执行节点直接改动既有基准测试以凑齐通过。为此 `gate.py pre` 将派前基线哈希 **`base_sha`** 落盘到业务仓外的单写者目录 `<CONTROL_PLANE>/.harness/`，执行面无权改写，彻底封堵改史绕过。保护测试文件时，早期我曾尝试给文件加操作系统只读位，在 macOS 下正常，迁到 Windows NTFS 后却在 `git checkout` 与构建清理中频报 **`WinError 5`**，反复锁死测试目录。

淘汰操作系统只读位后，我改用按 **`(repo, task_id)`** 命名空间隔离的 **Git Blob SHA-1 建议锁**。`gate.py pre` 沿着受保护文件清单逐个计算 Git 对象原生格式指纹——即对 `b"blob " + str(len(raw)).encode() + b"\0" + raw` 取 SHA-1——将只读指纹表存放在 `.harness/locks/`；合并前由 `gate.py post` 在 `< 1 s` 内重算并比对，任何未经授权的测试篡改都会被立刻拦截，且在 macOS 与 Windows 上零权限冲突。此外，在 Windows NTFS 上读取受保护文件前必须逐级调用 `os.lstat` 检查符号链接与 **`0x400` 重解析点（Junction）**，并显式封堵绝对路径与 `..` 路径逃逸（双内核 NTFS 重解析点机制详见 [第 2 篇](/zh/posts/sulde-evolution-v01-to-v12/)），防止异常目录链接将哈希校验偷偷重定向到仓外替身文件。

第一道建议锁管住了测试篡改，第二道原子租约锁则保护 `.harness/` 全局账本与共享仓的单机互斥写权，并允许在持锁进程崩溃后经 **`7200s`（2 小时）TTL** 接管。早期直觉方案是先用 `O_CREAT | O_EXCL` 建锁，遇 `FileExistsError` 读见超期后写临时文件再裸调 `os.replace` 覆盖旧锁。按并发时序推演即可确认这会诱发**双主裂脑**：`os.replace` 只消除读者半写空窗，**缺乏比较并交换（CAS）语义**。当旧锁 A 刚过 `7200s`，Worker B 与 C 同时见其超期；快路径 B 先完成 `os.replace` 持新锁进入临界区，慢路径 C 随后发出 `os.replace` 无条件覆盖 B 的合法新锁，双主随即并发写坏单写者账本。

要在缺乏 CAS 的本地文件系统上补出线性化互斥，须把过期接管与释放串行化到第二个内核原子屏障上。正常快路径直接调 `O_CREAT | O_EXCL` 独占建锁；遇原锁已存在时先读取校验过期时间，同时对修改时间在 `10 s` 内的空文件或截断 JSON 施加**半写宽限期（`corrupt_grace_sec = 10.0`）**，防止正在刷盘的快路径触发并发 `JSONDecodeError` 被误抢。确认旧锁超期或损坏超宽限后，接管者须以 `O_CREAT | O_EXCL` 独占创建二级收割锁 **`<lock>.reap`**；若 `.reap` 因前任崩溃滞留超 `30 s`（`reap_stale_sec = 30.0`），则触发**僵尸 `.reap` 超时自愈**，清理滞留锁后重争以防永久死锁。

唯一抢到 `.reap` 的胜出者在临界区内**二次复核**原锁：若原锁已被快路径续租则退出；若原锁已被前任释放消失，则严禁调 `os.replace`，须退回 `O_CREAT | O_EXCL` 独占创建以防覆写新进场的快路径持锁者；唯有过期原锁仍在盘（此时快路径会被内核 `FileExistsError` 挡住），才经同目录临时文件 `fsync` 后 `os.replace` 原子接管。主动释放同样进入 `.reap` 屏障，核对 `lease_id` 一致才删锁并返回 `True`，避免慢进程误删后任新锁。以下 `83` 行纯标准库实现完整收口了防重解析点 `git_blob_sha1`、`acquire_lease` 与 `release_lease`：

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

### 2.2 `gate.py post` 的 Hunk 增量反作弊扫描与零豁免凭据防线

合入前的另一道确定性门禁是 `gate.py post` 的静态反作弊扫描，专门在零 Token 预算内拦截两类高频提交污染：执行节点遗留的待办占位符，以及误写入代码库的硬编码凭据密钥（API Key、私钥凭据模式与带鉴权连接串）。最初版本沿用朴素的逐行正则策略，只要 Unified Diff 中的 `+` 新增行命中待办占位符即直接阻断。这套规则在普通源码文件上准确无误，但很快在包含前端构建产物或压缩配置 bundle 的仓库里遭遇成片误报：这类压缩单行包的单行长度动辄达到 **`>= 2048` 字符**，开发者哪怕只改动了其中几个字节，Unified Diff 也会把整条旧行输出为 `-` 行、把整条新行输出为 `+` 行，上游构建产物原本自带的存量待办占位符词串随之全部进入 `+` 行，朴素扫描因此频繁误杀正常发布。

若为压低误报而豁免整条长行，往压缩包里夹带新待办占位符或硬编码密钥就会沦为盲区。`gate.py post` 按行长与风险拆为两轨：普通源码行（`< 2048` 字符）只要 `+` 行新增待办占位符即刻拦截；仅对 `>= 2048` 字符的压缩单行包按同一 Hunk 统计增删差值，`add_count > rem_count` 判违规，存量持平或减少则豁免。而对硬编码凭据与私钥凭据模式则实行**跨行长零豁免**——无论行长是否 `>= 2048`，任意 `+` 行命中凭据特征均立刻阻断。这套双锁与增量反作弊机制连同 `base_sha` 锚定，对应控制面 `30` 项自动化单测中的 **`9` 项核心门禁单测**（另 `21` 项零 Token 预检单测见 [第 5 篇](/zh/posts/bot-anti-burn-deterministic-ops/)）。

---

## 三、隔离辩词的干净上下文 `Gate 2` 红方盲审防火墙

零 Token 脚本能卡死历史改写、测试篡改、双主写坏与凭据泄漏，却无法做语义级审查——它判不出改动是否偏离契约，也拦不住异常块里静默掩盖故障的兜底分支。早期我让蓝方在同会话末尾自查并附“作者测试说明”，结果屡放隐蔽回归。根因在于条件生成模型的路径依赖与沉没成本：当蓝方耗费数万 Token 推完方案并看到本地单测全绿时，整条论证链留在自注意力前缀中；此时同窗自审或向审查者转发作者辩词，都会把后续采样强力锚定在既定路径上，诱导模型把边界缺陷合理化为“预期降级”。

为物理切断锚定污染，我将终局验收改为隔离辩词的 **`Gate 2` 红方盲审防火墙**。合入前，控制面拉起**零历史且锁定最高推理档 `xhigh`** 的全新只读会话，绝不为省成本降档守门节点。蓝方对话流水、口头辩词与脏环境假设全部剥离，只向红方投喂四项原始事实：派前锁定的原始任务契约、相对外部 `.harness/` 中 `base_sha` 的真实 `git diff`、门禁与单测实跑的原始退出码及证据摘要，以及全量脱敏复扫报告。红方在干净语境中逆向重构改动语义并逐条对照契约，独立裁决 `PASS` 或 `REJECT`。

![零历史锁定 xhigh 的 Gate 2 红方盲审防火墙与两起终局拦截](/images/posts/p04-fig2-gate2-blind-audit-firewall-styleC.png)

在覆盖 `23` 个代码仓的 **`N = 137`** 场实盘交付中，经任务内测试与首轮红审返工修复后，终局 `Gate 2` 盲审通过率为 **`98.54%`（`135 / 137`）**，依然在终局精准拦下 **`2`** 起作者侧呈现“测试全绿”的真实 P1 回归（终局拦截率 `1.46%`）。第一起发生在第 **`#63`** 场：执行节点重构结果生成链路时，为避免动态分支报错中断整体流程，在异常捕获块里悄悄回退为静态模板覆盖输出，既未向上抛出错误，也未在日志中留下任何异常标记。由于既有自动化单测只断言了正常输入路径与最终输出非空，作者侧回归套件全部通过；红方在剥离辩词后的零历史上下文中对照原始契约逐行读完 `git diff`，立刻识破该异常分支将真实运行故障静默伪装成成功结果，判定为掩盖缺陷的 P1 回归并直接否决合入。

第二起终局拦截发生在第 **`#76`** 场，暴露的则是本地脏环境掩盖的路径依赖回归：执行节点在 Sulde 发行入口中沿用进程内 `load_module()` 直接加载目标模块，该方式悄然剥离了 `scripts/kb` 搜索目录，使脚本内部惰性导入 `sulde_paths` 在干净宿主机环境中直接抛出 `ModuleNotFoundError`，同时遗漏了对封签 `runtime_root` 的自动解析。由于作者开发机长期残留旧目录缓存与历史环境变量，蓝方自测一路绿灯；彻底隔离了作者本地假设的 `Gate 2` 红方仅凭干净导入路径推演与 `git diff` 便精准击落该隐患。这起终局拦截直接推动主线 A 废弃进程内 `load_module()`，改为 `python -B` 子进程转发并读取 `deployment-generation.json` 自动解析封签 `runtime_root`，最终促成 Sulde **`v0.13.6`** 稳态封顶（具体子进程转发与封顶细节见 [第 3 篇](/zh/posts/sulde-evolution-v13-governance/)）。

---

## 四、`N = 137`（`397` 实例）实盘遥测唯一完整拆解与单机控制面物理边界

控制面、双锁与盲审三道防线落盘后，多仓高频并发面对的下一个现实问题在于算力配比。若将代码搜索、格式校验与常规编码全部固定在最高推理档 `xhigh`，单场交付延迟与 Token 开销会成倍膨胀；若为了省钱把全部节点统一下调至轻中档，复杂故障排查与终局盲审又会丢失深层边界推理能力。因此在 Phase 1 完成 `16` 场单一 `xhigh` 基线后，我切入**三档异构 `role_matrix`** 矩阵：探索检索与只读核对分配轻中档，主力编码按仓库风险分档，唯独终局 `Gate 2` 盲审硬性锁死最高档 `xhigh`。截至 `2026-12-23`，`.harness/telemetry.tsv` 在 `10` 个活跃交付日内累计记录 **`N = 137`** 场编排、**`397`** 个子代理实例（均值 `2.90`、中位数 `3`、峰值 `6`），前置返工 `67` 次（涉及 `62/137 = 45.26%` 场次，单场最高 `2` 次、`0` 例突破 Fail-2 上限），流式断流（`unexpected EOF`）`23` 次（涉及 `22/137 = 16.06%` 场次），终局 `Gate 2` 裁决 `135 / 2`（`98.54%`）。全量数据按调度策略（`effort_mode`）汇总如下表：

| 调度策略 | 场次（`N`） | 占比 | 实例数（总计 / 均值 / 峰值） | 前置返工（总次数 / 场次率） | 流式 EOF（总次数 / 场次率） | Gate 2 终局裁决（PASS / REJECT） |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`xhigh`**（早期单一高推理档） | `16` | `11.68%` | `59` / `3.69` / `6` | `4` / `25.00%`（`4/16`） | `1` / `6.25%`（`1/16`） | `16 / 0`（`100.00%`） |
| **`role_matrix`**（三档异构矩阵） | `118` | `86.13%` | `332` / `2.81` / `5` | `62` / `48.31%`（`57/118`） | `22` / `17.80%`（`21/118`） | `116 / 2`（`98.31%`） |
| **`high`**（窄域文档复核单次覆盖） | `3` | `2.19%` | `6` / `2.00` / `2` | `1` / `33.33%`（`1/3`） | `0` / `0.00%`（`0/3`） | `3 / 0`（`100.00%`） |
| **全样本合计** | **`137`** | **`100%`** | **`397` / `2.90` / `6`** | **`67` / `45.26%`（`62/137`）** | **`23` / `16.06%`（`22/137`）** | **`135 / 2`（`98.54%`）** |

直接横向对比上表中的 `xhigh` 与 `role_matrix` 汇总行极易得出误判——表面上看，切入三档矩阵后返工场次率从 `25.00%` 升至 `48.31%`，流式断流率从 `6.25%` 升至 `17.80%`。这种静态切片把完全不同量级的任务混进了同一分母：早期 `16` 场 `xhigh` 几乎全部是单仓库局部修补，并发度与上下文体积均处低位；切入 `role_matrix` 时则恰逢 `23` 仓并行全面铺开，同时叠加了 `13,708` 字符 `Protocol V2.0` 重模板与长会话复用。只有按控制面演进的四个阶段（Phase 1 至 Phase 4，另单列 `12/21` 的 `3` 场窄域只读文档复核）做纵向拆解，才能把协议瘦身、拆单粒度与审查标准收紧三个混杂变量清晰剥离：

| 控制面演进阶段 | 场次（`N`） | 单场均值实例 | 返工场次率（`retries >= 1`） | EOF 场次率（`eofs >= 1`） | 真实变化与混杂变量拆解 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Phase 1**：单一 `xhigh` 基线（`12/06–07`） | `16` | `3.69` | `25.00%`（`4/16`） | `6.25%`（`1/16`） | 早期多为单仓局部改动，协议载荷与并发度偏低 |
| **Phase 2**：`role_matrix` + `V2.0` 模板（`12/07–13`） | `32` | `3.91` | `50.00%`（`16/32`） | **`37.50%`（`12/32`）** | 铺开多仓并行；`13,708` 字重模板叠加持久复用会话，断流冲至峰值 |
| **Phase 3**：`role_matrix` + `V3.0` 压缩（`12/14–15`） | `26` | `3.38` | **`65.38%`（`17/26`）** | `23.08%`（`6/26`） | 模板瘦身先压低断流；同期收紧系统性缺陷 P0 否决且密集多分支发版，隐性债显性化 |
| **Phase 4**：`role_matrix` + `V3.0` + `.harness/` 全护栏（`12/21–23`） | `60` | **`1.98`** | **`40.00%`（`24/60`）** | **`5.00%`（`3/60`）** | 实例均值缩减 **`49.2%`**；归一化返工比持平（`0.193 -> 0.202`）；断流场次率降 **`86.7%`**、单实例降 **`73.7%`** |
| **窄域 `high` 单次覆盖**（`12/21`） | `3` | `2.00` | `33.33%`（`1/3`） | `0.00%`（`0/3`） | 独立单文件只读文档复核，不混入编码阶段对比 |

剥离混杂变量后，两组核心指标的因果机制一目了然。先看返工率在 Phase 3 冲高至 `65.38%` 又在 Phase 4 回落 **`25.38`** 个百分点至 `40.00%` 的真实动因：Phase 3 虽已用 `V3.0` 削减模板载荷，但同期我将系统性架构缺陷的局部修补正式纳入红审 P0 否决标准（七类定性分诊标准详见 [第 2 篇](/zh/posts/sulde-evolution-v01-to-v12/)），又恰逢多分支密集发版，把过去容易蒙混过关的隐性债务集中转化为前置返工。进入 Phase 4 后，场次返工率大幅下降，但核算单实例归一化返工比可知，Phase 3 为 **`17 / 88 = 0.193`**，Phase 4 为 **`24 / 119 = 0.202`**，两者几乎持平。这直接排除了“审查标尺放松”的假说——场次级返工率回落的决定性因素，是彻底执行三元组拆单与短命窗口隔离后，单场实例均值从 Phase 2 的 `125 / 32 = 3.91` 缩减 **`49.2%`** 至 Phase 4 的 `119 / 60 = 1.98`，单场变更爆炸半径收缩近半，单场至少触发一次返工的联合概率随之显著下降。

再看流式断流率，其改善同时成立在场次级与单实例级两个维度上：场次级断流率由 Phase 2 峰值的 **`37.50%`（`12 / 32`）** 压降至 Phase 4 的 **`5.00%`（`3 / 60`）**，净降 **`86.7%`**；剔除单场实例数变小的尺度效应后，单实例归一化断流率同样由 **`12 / 125 = 0.096`** 同步降至 **`3 / 119 = 0.025`**，净降 **`73.7%`**。双维度同步大幅下降排除了大任务切小带来的统计幻觉：`Protocol V3.0` 净减 `63.46%` 模板体积、按仓静态编译注入取代常驻膨胀、叠加短命执行窗口与单文件小块串行写盘，共同消除了长静默传输超时，直接推高了连接稳定性。

![.harness/scripts/gate.py 跨内核双锁协议与 Phase 1–4 实盘遥测归因](/images/posts/p04-fig3-advisory-lock-and-phase-telemetry-styleC.png)

收尾前必须诚实标定这套单机控制面的两条物理边界。第一条来自本地文件系统的作用域极限：基于 `O_CREAT | O_EXCL` 与 `.reap` 二级收割的原子租约锁仅保证**单机本地文件系统上的多进程互斥**，不覆盖跨物理机集群，也不能直接跑在缺乏强原子独占创建语义的 NFS 共享卷上（我的 macOS 与 Windows 双机各自运行独立本地控制面，跨机分支冲突仍交由 Git 远端推送校验）；同时，租约依赖本机墙钟 TTL 而未接入外部单调栅栏序号（Fencing Token），若持锁进程在系统休眠或极端调度停顿中跨过 `7200s` 后醒来继续写盘，理论上仍有极窄窗口，故临界区写盘须配幂等覆盖或版本校验兜底。

第二条物理边界在于盲审的验证维度与投入产出比：`Gate 2` 盲审擅长拦截契约偏离、静默回退与脏环境路径耦合，却无法替代线上真实高并发流量压测、长连接内存泄漏观测与灰度监控；且对于几十行无副作用的一次性脚本，在单会话内直接完成即可，不必支付编译派单与 `xhigh` 盲审的固定开销。当单会话旁路（第 2–3 篇）与多仓单写者控制面（本篇）全部定型后，真正威胁 7×24 无人值守运行的新瓶颈转向配额重置惊群、非缓存冷重算误报与超长会话空间退化，下一篇 [第 5 篇](/zh/posts/bot-anti-burn-deterministic-ops/) 将沿着这组无人值守账本展开完整拆解。
