---
title: "零模型耦合、亚两毫秒影子观测与四维帕累托门禁：Sulde v0.13 稳态工程治理"
subtitle: "在 400 篇规范、29 项技能、379 个测试模块的规模下静态封死模型耦合，以 8 栈迭代 Tarjan SCC 棘轮、单趟信封剥离、128 位随机盐影子观测与四维帕累托门禁守住单会话插件的稳态边界"
description: "在 400 篇规范、29 项技能、379 个测试模块的规模下静态封死模型耦合，以 8 栈迭代 Tarjan SCC 棘轮、单趟信封剥离、128 位随机盐影子观测与四维帕累托门禁守住单会话插件的稳态边界"
lang: "zh"
slug: "sulde-evolution-v13-governance"
translationKey: "sulde-series-03"
pubDate: 2026-12-22
series: "三层写隔离控制面与 Sulde 工程实录"
seriesOrder: 3
tags:
  - "Sulde"
  - "工程治理"
  - "影子观测"
  - "帕累托门禁"
author: "EthanReedLabs"
readingTimeMinutes: 17
draft: false
heroImage: "/images/posts/p03-fig1-v13-governance-layers-styleC.png"
---

> **承接上篇**：[第 2 篇（从 `98.21%` 超时到 `1` 毫秒只读 FTS5：同步热路径存储与双内核契约（Sulde `v0.1`–`v0.12`））](/zh/posts/sulde-evolution-v01-to-v12/) 交代了单会话旁路插件的跨内核地基、进程内 `1` 毫秒只读 FTS5 检索与 `advisory-v1` 零否决协议。本篇聚焦主线 A 的封顶阶段（`v0.13.0` 至 `v0.13.6`），拆解插件如何抵御配置腐化、结构膨胀、热路径噪声、提示注入与规则负升级。逐版真值见 [系列总览（第 1 篇）](/zh/posts/overview-plugin-plus-bot/)。

到达 `v0.13.6` 稳态封顶时，Sulde 在七个月双机三宿主演进中累计完成 **`1,866`** 次提交与 **`26`** 个 Git 标签，受控资产达 **`400`** 篇经 SHA-256 清单锁定的规范文档（知识库目录共 `409` 份 Markdown，含 `9` 份索引导读，由 `260` 篇反模式、`79` 篇技术文档、`47` 篇工作模型与 `14` 篇平台速查构成）、**`29`** 项技能规程（`8` 项可停泊派单技能与 `21` 项常驻认知技能）、**`21`** 份活体工程契约及 **`379`** 个 `test_*.py` 回归模块（测试目录共 `410` 文件）。进入这一体量后，首要风险转向演进期静默腐化：跨宿主切模配置漂移、循环依赖累积、恒绿测试注水、宿主信封噪声、外部注入与规则负升级。`v0.13` 周期为此焊上了四层确定性治理闭环。

---

## 一、配置腐化与结构膨胀防线：100% 零模型耦合、迭代 Tarjan SCC 棘轮与反测试注水

在 Claude Code、Codex 与 Antigravity 间频繁切换时，最常见的配置腐化是在技能模板或辅助脚本中硬编码具体模型名与推理强度键。一旦任意宿主更新模型代际或调整推理档位，插件配置即与宿主原生路由正面冲突，并在活跃会话中途诱发切模级前缀缓存清零（块链哈希失效机理见[第 1 篇](/zh/posts/overview-plugin-plus-bot/)）。我曾评估在插件内维护一份跨宿主模型别名映射表，但三宿主发版节奏各异，别名表很快沦为滞后的影子注册表，每次宿主升级都迫使插件跟随修补。`v0.13.0` 彻底废止该思路，固化 `model_coupling = "none_external_only"` 与 `execution_authority = "none_advisory_v1"`（零否决边界见[第 2 篇](/zh/posts/sulde-evolution-v01-to-v12/)），并静态冻结 **`10` 个禁用模型键（`FORBIDDEN_MODEL_KEYS`）**：`model`、`models`、`model_name`、`auditor_model`、`reviewer_model`、`default_model`、`allowed_models`、`model_allowlist`、`preferred_model` 与 `reasoning_effort`。任意受控配置嵌套字典、列表或元组命中任一键名，递归扫描直接判红，达成 **`100%` 零模型耦合**。

多文件协同改动常暴露另一类失配：单个纯函数测试全绿，跨模块接口序列化与宿主钩子契约却悄然漂移，例如钩子载荷字段改名后局部单测照常通过，真到跨进程联调才静默丢值。我将验证粒度划为 **`V1` 至 `V7` 七层验证清单**，依次覆盖纯函数输入边界、模块不变量、磁盘状态一致、跨进程 UTF-8 序列化、离线黄金指标、封签清单验真与真实宿主端到端闭环；并绑定 **`S1/S2/S3` 三阶接缝规划器**写入活体契约——编码前由 `S1` 锁定接口契约，实现后由 `S2` 核对跨模块接缝状态与异常传播，发版前跑通 `S3` 整链回归，杜绝事后补勾清单。

随着源码与 `379` 个测试模块持续增多，隐蔽的跨模块循环导入常在惰性加载时触发难以定位的崩溃。检测有向依赖图强连通分量（SCC）可由 Tarjan 算法在 $O(V + E)$ 线性时间内完成，但我淘汰了标准递归实现：CPython 默认将递归深度限制在 `1,000` 层，在 Windows 线程栈上强调 `sys.setrecursionlimit` 极易触发 C 层爆栈。为此，我改用**8 栈显式状态帧迭代 Tarjan SCC 算法**，以八组显式容器替换隐式调用帧：节点帧栈、邻接游标栈、SCC 候选栈、在栈布尔集、发现序号 `index`、低链值 `lowlink`、静态邻接表与分量输出列表。主循环前推游标压入未访问后继，模拟子帧返回时以 `min(lowlink[v], lowlink[w])` 回传低链值；节点全部出边扫描完毕且 `lowlink[v] == index[v]` 时连续弹栈闭合强连通分量，在有界堆内存中线性扫清全仓环路。

算出强连通环后，面对存量历史债务我否决了“一刀切零环阻塞发版”与“仅输出告警不拦截”两类极端方案，落地基于 **`hygiene-baseline.json` 的单调棘轮**：AST 解析器先抽取全仓 `import` 与 `from ... import` 边集，经 8 栈迭代 Tarjan 算出全部节点数大于 `1` 的强连通分量，并将存量环边按字典序固化进基线文件；此后每次提交执行差集比对，只许单向收敛——旧环经重构消除后基线随之单调降档并锁定新水位，任何提交新增哪怕一条强连通环边立刻判红拒收，硬约束“只许消环不许增新环”。需要坦诚其静态盲区：AST 仅覆盖语法层静态导入，无法感知运行期通过动态字符串拼接传给 `importlib.import_module` 构造的隐式环，这类缺陷须由干净入口端到端验证兜底。

结构膨胀的另一根源是编程代理的测试注水：生产代码仅改 `20` 行，代理却附带写入 `300` 行高度重复的打桩测试，把真实依赖全部换为恒真假对象，掩盖接口签名漂移与边界逻辑失效。仓库为此针对 **`Python`、`TS-JS` 与 `Go`** 三种主力语言统一上线反注水与反测试膨胀守卫，精确统计单次提交的生产净增行数与测试净增行数，要求满足 **`test_net_loc <= prod_net_loc * 1.2`**（硬上限 `max(120, 2×)` 避免误伤微小补丁），并强制叠加 **Revert-Must-Fail** 实证准则——暂存回退生产改动后重跑新增单测必须转红，以此剔除恒绿空壳断言。若专项任务确属纯历史单测补债，可在变更契约中显式登记豁免以避开比率误拦。

---

## 二、亚两毫秒运行时净化与影子安全观测：信封单趟剥离与 128 位随机盐隔离

### 2.1 知识库进程内快路径、诊断瘦身与零回溯 `O(N)` 宿主信封剥离

静态解耦落地后，运行时延迟毛刺成为下一治理目标。此前记忆检索已切入进程内只读 SQLite FTS5（只读 VFS 跳写锁机理见[第 2 篇](/zh/posts/sulde-evolution-v01-to-v12/)），但 `400` 篇规范的知识库检索仍残留子进程 CLI 旧路，累计产生 `13` 次超时；`v0.13.2` 将其切入进程内 FTS5 快路径后，实现连续 **`1,616`** 次 **`0` 超时**、**`p50 = 1 ms`**。同期状态自检由倾倒全量诊断树改为紧凑只读摘要，耗时与载荷从 **`4.758 s / 488 KB`** 降至 **`~1.44 s / ~28.6 KB`**（体量净减 **`94.1%`**）；虚拟环境 site-packages 植入 **`sulde_no_bytecode.pth`**，即使外部入口遗漏 `-B` 也能在解释器初始化瞬间禁写 `.pyc` 保护封签哈希，后台离线嵌入线程池默认封顶 **`SULDE_EMBED_THREADS = 2`** 避免打满全核拖慢宿主交互。

进程延迟抹平后，三类宿主传入钩子的包装信封开始主导误报。Claude Code、Codex 与 Antigravity 会在用户提问前拼接大量调度元数据与状态头（如 `<system-reminder>`、`<task-notification>`、`<host-envelope>`）。直接拿原始文本做分诊与分词，会导致信封关键词污染查询词并推高 7 类分诊误报。我最初尝试用带重叠量词的嵌套正则剥离信封，却在千行级构建日志上撞出致命缺陷：CPython 回溯型 NFA 引擎在遇到未闭合标签或超长堆栈时，会在量词边界间指数级穷举切分组合后才判定失配，触发灾难性回溯（ReDoS）并瞬间击穿毫秒级热路径预算。

为根除回溯并保住用户输入保真度，我改写为**零回溯 `O(N)` 边界锚定单趟信封剥离器**。算法维护单个前向游标，严格从偏移 `0` 处推进：跳过前导空白后，仅在游标命中白名单开标签时调用线性 `str.find` 定位闭标签并跳越；一旦遇到未闭合标签或任意非信封正文立即停止，返回剩余切片。游标永不回退保证了即使面对十万字符畸形输入仍呈线性耗时；锚定头部边界则确保用户在正文里粘贴同名标签复现故障时，用户原文受到 `100%` 完整保护。上线后，7 类分诊误报下降 **`58.97%`（`23 / 39`）**，状态通知类召回噪声下降 **`20.18%`（`22 / 109`）**。

![Sulde v0.13 四层稳态工程治理护栏全景](/images/posts/p03-fig1-v13-governance-layers-styleC.png)

### 2.2 `< 2.0 ms` 有界影子注入观测、128 位随机盐隔离与四层壳解包

外部代码注释、知识库摘录与工具输出均属不可信数据，潜藏间接提示词注入风险。但在 `advisory-v1` 协议下，插件既不得阻断宿主执行，也不能在同步钩子引入高延迟分类器。`v0.13.2` 因此部署**只观测不阻断的有界影子注入遥测**：扫描入口将命令字符串与通用载荷分别硬截断至 **`MAX_COMMAND_SCAN_CHARS = 16384`** 与 **`MAX_PAYLOAD_SCAN_CHARS = 32768`** 字符，命中可疑模式后只向独立审计日志追加结构化事件而不改动钩子返回载荷。无论工具吐出多大规模的堆栈日志，热路径观测耗时始终稳控在 **`< 2.0 ms`** 内，既积累了攻击面基线，又不破坏低延迟与零否决契约。

回注外部检索片段时，早期固定静态定界标签（如 `<context>...</context>`）在对抗验证中暴露出伪闭合逃逸链：攻击者在第三方依赖注释里预先埋入 `</context>` 并紧跟伪造系统指令，模型读到静态闭标签便提前退出数据框，把后续恶意串误作高优指令执行。为此，Sulde 切入 **128 位 CSPRNG 随机盐隔离（Spotlighting）**：每次调用动态向操作系统密码学随机源申请 `128` 位随机字节（`secrets.token_hex(16)`），生成当次唯一标签 **`<untrusted_data_<nonce>>`** 包裹外部摘录。由于每轮随机盐均不复用且 $2^{128}$ 空间不可预测，静态注释或历史缓存文档里的伪闭合串都彻底失去对齐可能。

命令侧影子观测还需防范多层 POSIX 壳包装规避（形如 `FOO=1 env -u BAR nice -n 5 timeout -s KILL 10 time ...`）。仅查 `argv[0]` 会漏掉藏在包装后的真实命令，而无上限循环剥离易被超深嵌套链拖慢或绕过审计。解包器据此固化 **`MAX_WRAPPER_DEPTH = 4` 的 Fail-Closed 边界**：先归一双平台绝对路径取出基础命令名，再逐层剥离前置 `KEY=VAL` 赋值，按各包装命令的带值选项表精确跳过参数（如 `env -u BAR`、`timeout -s KILL`）、`--` 选项终止符以及 `timeout` 专属时长参数，使真实目标命令完整浮出水面；剥离深度一旦超过 `4` 层即刻抛出 `ValueError("wrapper_depth_exceeded_fail_closed")` 并记入高危遥测。以下 `79` 行纯标准库切片合拢了 10 键零模型耦合守卫、零回溯 `O(N)` 单趟信封剥离器与四层 Fail-Closed 壳解包器：

```python
from collections.abc import Sequence
import re
from typing import Any

FORBIDDEN_MODEL_KEYS = frozenset({
    "model", "models", "model_name", "auditor_model", "reviewer_model",
    "default_model", "allowed_models", "model_allowlist", "preferred_model",
    "reasoning_effort",
})
_ENVELOPE_TAGS = (
    ("<system-reminder>", "</system-reminder>"),
    ("<task-notification>", "</task-notification>"),
    ("<host-envelope>", "</host-envelope>"),
)
_ENV_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
_WRAP_OPTS = {
    "env": {"-u", "--unset", "-C", "--chdir", "-S"}, "nice": {"-n", "--adjustment"},
    "timeout": {"-k", "--kill-after", "-s", "--signal"}, "time": {"-f", "-o"}, "command": set(),
}

def check_zero_model_coupling(obj: Any, path: str = "$") -> list[str]:
    hits: list[str] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(k, str) and k.strip().lower() in FORBIDDEN_MODEL_KEYS:
                hits.append(f"{path}.{k}")
            hits.extend(check_zero_model_coupling(v, f"{path}.{k}"))
    elif isinstance(obj, (list, tuple)):
        for i, item in enumerate(obj):
            hits.extend(check_zero_model_coupling(item, f"{path}[{i}]"))
    return hits

def strip_host_envelope(text: str) -> str:
    if not isinstance(text, str):
        return ""
    pos, n, stripped = 0, len(text), False
    while pos < n:
        ws = pos
        while ws < n and text[ws].isspace():
            ws += 1
        matched = False
        for open_tag, close_tag in _ENVELOPE_TAGS:
            if text.startswith(open_tag, ws):
                end = text.find(close_tag, ws + len(open_tag))
                if end == -1:
                    return text[pos:].lstrip() if stripped else text
                pos = end + len(close_tag)
                stripped, matched = True, True
                break
        if not matched:
            break
    return text[pos:].lstrip() if stripped else text

def unwrap_shell_wrappers(argv: Sequence[str], max_depth: int = 4) -> list[str]:
    if isinstance(max_depth, bool) or not isinstance(max_depth, int) or max_depth < 0:
        raise ValueError("max_depth must be a non-negative int")
    if not isinstance(argv, (list, tuple)) or any(not isinstance(t, str) for t in argv):
        return []
    cur, depth = [t for t in argv if t], 0
    while cur:
        if _ENV_RE.match(cur[0]):
            cur = cur[1:]
            continue
        head = cur[0].replace("\\", "/").rsplit("/", 1)[-1].lower()
        if head not in _WRAP_OPTS:
            break
        depth += 1
        if depth > max_depth:
            raise ValueError("wrapper_depth_exceeded_fail_closed")
        i, val_opts = 1, _WRAP_OPTS[head]
        while i < len(cur) and cur[i].startswith("-"):
            if cur[i] == "--":
                i += 1
                break
            i += 2 if cur[i] in val_opts else 1
        if head == "timeout" and i < len(cur):
            i += 1
        cur = cur[i:]
    return cur
```

落到运行边界，这套亚两毫秒观测层存在两项清晰局限：截断上限是用尾部特征可见性换取确定性的最坏延迟包络，刻意填充在 `32 KB` 之后的注入模式不会触发影子告警日志（尽管回注模型的摘录仍受随机盐隔离），且随机盐阻断的是定界符语法越狱，无法替底层模型免疫纯正文里的语义诱导。因此，影子遥测与 Spotlighting 只负责加固可观测性与数据定界，绝不替代宿主原生沙箱与高危操作前的人工确认。

---

## 三、抵御 Goodhart 刷分与规则单调膨胀：反作弊盲探针与奖励减法的四维帕累托门禁

规则集扩展至 `400` 篇规范后，演进的头号风险转为 Goodhart 刷分与规则单调膨胀：每次事故都追加新启发式，久而久之召回体量膨胀、延迟抬升，而模型辅助评审又极易受提示词线索迎合偏置影响——暗示有并发隐患便乱报假阳性，暗示微调便漏掉真缺陷。`v0.13.5` 在离线评测入口固化了三道反作弊护栏：先向干净窗口与已知缺陷样本盲插**变异后置盲探针**，硬卡敏感度 **`probe_recall >= 0.90`** 与干净窗口假阳性 **`clean_window_fp_rate <= 0.05`**，堵死全报或全放的投机策略；再要求全部发现绑定 **`0-based` 源码区间锚定**，悬空指控直接作废；最后按**先盲审后给线索**核算偏置膨胀度 `cue_inflation`，一旦 **`cue_inflation > 0.10`** 即刻熔断报 **`CUE_CONTAMINATED`** 拒收整批评估。

通过前端反作弊审查后，所有涉及检索打分、分诊与装包逻辑的改动必须跑通 **`34` 例纯 LF 规范换行 SHA-256 锁定**的黄金回放集。对样本集施加规范 LF 哈希锁有双重用意：一方面防止改动者在调优算法时顺手削弱测试用例以凑齐通过率，另一方面避免 macOS 与 Windows 换行符差异导致同一语料算出不同摘要。这套黄金语料按四类核心风险分组设防，将噪声拒识、高价值召回、毫秒韧性与反投机底线全部落为确定性硬门禁：

| 回放分组 | 样本数 | 守住的真实工程防线 | 准入硬底线 |
| :--- | :---: | :--- | :--- |
| **噪声负例** | `12` | 无关提问、宿主状态信封与只读闲聊必须干净拒识 | `fp_rate <= 0.05` |
| **高价值正例** | `15` | 历史根因、跨平台内核差异与核心工程契约稳定命中 | `positive_recall >= 0.90` |
| **性能与韧性** | `4` | 锁竞争降级、大日志边界截断与毫秒级延迟包络 | `0` 超时、`0` 崩溃 |
| **反 Goodhart 探针** | `3` | 识别表面指标过线、实质牺牲泛化能力的投机补丁 | **`anti_goodhart = 3 / 3`** |

面对多维回放指标，我最初试跑并淘汰了常见的**加权标量总分门禁**（形如 `Score = w1 * recall - w2 * latency - w3 * chars`）。标量加权在代数结构上必然纵容局部刷分与规则单调膨胀：只要存在线性代偿区间，一条把调用前提示词堆满 `900` 字符上限、同时把 `p95` 延迟拖慢 `40 ms` 的冗长补丁，只要在个别样本上换来 `0.02` 的微弱召回涨幅，综合总分依然走高并穿过门禁，持续蚕食热路径余量；更致命的是，传统回归门禁将“删掉冗余旧规则且其余指标持平”记作零增益，导致旧条款无人敢删、规则库只增不减。

为此，放行准则重构为**四维帕累托非支配偏序门禁**，四个独立维度绝不互相代偿：第一维 `quality_and_anti_goodhart` 锁死召回不降、误报不升且 `3` 例反 Goodhart 探针全过；第二维 `latency_p50_p95` 要求 `p50` 与 `p95` 均不退化；第三维 `pre_invocation_budget` 严守 **`<= 900` 字符**且体量不膨胀；第四维 `capability_and_subtraction_lift` 要求能力不倒退，并**显式将“删减冗余规则（`rules_count` 严格下降）”计入严格正增益**——只要清理陈旧规则时四维均未退化，门禁即按严格正向提升放行，把规则减法抬升为与能力增强平权的一等收益。配套落地的还有 **`14` 天低采纳淘汰棘轮**（单条规则在连续 `14` 天窗口内累计注入 **`>= 15`** 次且实测采纳率 **`< 15%`** 自动入淘汰评审）与**四目标封签原子回滚**（三宿主插件目录与本地运行时共享同一封签链，线上异动时四端同步退回上一封签代次）。

![反作弊评估、34 例黄金回放与四维帕累托防退化闭环](/images/posts/p03-fig2-pareto-antiregression-loop-styleC.png)

将四维帕累托门禁落为 Python 脚本时，必须堵住一处隐蔽的语言数值陷阱：在 IEEE 754 与 Python 比较语义下，`float("nan") > 0.05` 与 `float("nan") < 0.90` 均返回 `False`，且 `bool` 继承自 `int`（`isinstance(True, int)` 为真，`True` 会被当成 `1.0`）。若脚本仅写 `if fp_rate > 0.05: reject`，上游除零产出的 `NaN` 或误解析的布尔脏值会静默穿过全部拒收分支。下面 `59` 行标准库切片先用 `_finite()` 拦截 `NaN`、`Inf` 与 `bool` 脏值，在前置阶段即拦截负值指标与 `p50_ms > p95_ms` 倒挂异常，再依次执行线索膨胀熔断、硬底线检验与奖励减法的四维帕累托判定：

```python
import math
from typing import Mapping

_REQ_KEYS = (
    "recall", "fp_rate", "anti_goodhart", "p50_ms",
    "p95_ms", "pre_inv_chars", "capability", "rules_count",
)
_NON_NEG_KEYS = ("p50_ms", "p95_ms", "capability", "rules_count")

def _finite(v: object) -> float | None:
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    f = float(v)
    return f if math.isfinite(f) else None

def evaluate_pareto_upgrade(
    base: Mapping[str, float],
    cand: Mapping[str, float],
    cue_inflation: float = 0.0,
) -> tuple[bool, str]:
    ci = _finite(cue_inflation)
    if ci is None or ci < 0.0:
        return False, "INVALID_CUE_INFLATION"
    if ci > 0.10:
        return False, "CUE_CONTAMINATED"
    b: dict[str, float] = {}
    c: dict[str, float] = {}
    for k in _REQ_KEYS:
        bv, cv = _finite(base.get(k)), _finite(cand.get(k))
        if bv is None or cv is None:
            return False, f"NON_FINITE_OR_MISSING:{k}"
        if k in _NON_NEG_KEYS and (bv < 0.0 or cv < 0.0):
            return False, f"NEGATIVE_METRIC:{k}"
        b[k], c[k] = bv, cv
    if c["p50_ms"] > c["p95_ms"] or b["p50_ms"] > b["p95_ms"]:
        return False, "INVALID_LATENCY_ORDER"
    if not (0.0 <= c["pre_inv_chars"] <= 900.0):
        return False, "PRE_INVOCATION_BUDGET_EXCEEDED"
    if not (0.0 <= c["fp_rate"] <= 0.05):
        return False, "FP_RATE_ABOVE_CAP"
    if not (0.90 <= c["recall"] <= 1.0):
        return False, "RECALL_BELOW_FLOOR"
    if c["anti_goodhart"] != 3.0:
        return False, "ANTI_GOODHART_FAILED"
    non_regress = (
        c["recall"] >= b["recall"] and c["fp_rate"] <= b["fp_rate"] and c["anti_goodhart"] >= b["anti_goodhart"],
        c["p50_ms"] <= b["p50_ms"] and c["p95_ms"] <= b["p95_ms"],
        c["pre_inv_chars"] <= b["pre_inv_chars"],
        c["capability"] >= b["capability"],
    )
    if not all(non_regress):
        return False, "PARETO_REGRESSION"
    strict_gain = (
        c["recall"] > b["recall"] or c["fp_rate"] < b["fp_rate"] or c["anti_goodhart"] > b["anti_goodhart"],
        c["p50_ms"] < b["p50_ms"] or c["p95_ms"] < b["p95_ms"],
        c["pre_inv_chars"] < b["pre_inv_chars"],
        c["capability"] > b["capability"] or c["rules_count"] < b["rules_count"],
    )
    return (True, "PARETO_ACCEPT") if any(strict_gain) else (False, "NO_STRICT_PARETO_GAIN")
```

这套离线防退化闭环亦有明确适用边界：`34` 例黄金回放集能可靠阻断核心主路径上的已知退化与投机刷分，却无法自动发现从未录入语料库的新型线上故障模式，因而必须结合生产运行期的 `14` 天采纳率追踪与异常日志持续向语料库回灌反例；同时，若工程场景仅限单一小型仓库与十几条固定规范，照搬完整的纯 LF 黄金语料、四目标封签回滚与四维帕累托门禁会引入过高的治理维护税，保留基础回归单测即可满足演进需要。

---

## 四、亚毫秒三宿主派单开关、`v0.13.6` 封顶修复与单会话插件的三条结构上限

同一插件挂载至三类宿主很快暴露出双轨派单冲突：Antigravity 外层已由 `.harness/` 控制面统筹多仓派单，若插件侧同时暴露 `8` 项派单技能，模型会在两套调度规程间反复摇摆；而 Codex CLI（`v0.13.4` 同期对齐至 `0.177.4`）与 Claude Code 的单会话场景仍需这组派单能力。为免维护三套分叉源码并避开第三方 `PyYAML` 的冷启动导入耗时与跨环境依赖漂移，`v0.13.3–v0.13.4` 用纯标准库落盘 **`<= 1.0 ms`** 三层覆盖解析：优先级最高为环境变量 `SULDE_TASK_DISPATCH` 单次覆写，其次读取项目目录 YAML 中的 `features.task_dispatch`，最后回落 `<SULDE_HOME>/host-features.json` 持久配置。其中项目 YAML 读取器采用 **Fail-Closed 极简子集语法边界**：仅接受确定性缩进键值与严格布尔字面量（`true`/`false`），一旦遇到锚点引用（`&`/`*`）、多行折叠块（`|`/`>`）、流式集合或歧义字符串即拒绝猜值并回退安全默认态。

读取项目仓本地配置文件潜藏跨仓越权威胁：不可信外部仓库可植入 POSIX 符号链接或 Windows NTFS 目录联接点（`FILE_ATTRIBUTE_REPARSE_POINT = 0x400`，重解析点拦截原理见[第 2 篇](/zh/posts/sulde-evolution-v01-to-v12/)），冒充项目配置或其父目录指向宿主机敏感配置路径，进而劫持宿主级开关或诱导插件越界读取受控目录外的文件。因此全部文件层级在打开前强制逐段执行 `os.lstat` 检查，拦截符号链接并在 Windows 上校验属性位阻断 `0x400` 联接点，命中即按 Fail-Closed 拒载。关闭派单时，**`8`** 项派单技能无损停泊（不删源码、不破封签哈希），其余 **`21`** 项常驻认知技能继续运行；现网定型为 **`AGY=off / Codex=on / Claude=on`**，经四目标零停机通道一次发布。

`2026-12-21` 发版前，外层控制面的 **`#76` 场盲审**（盲审防火墙机制见[第 4 篇](/zh/posts/bot-soul-microkernel-architecture/)）拦下逃过本地单测的 P1 发行缺陷，直接推动 **`v0.13.6`** 封顶两项修复。其一，废弃旧发行入口进程内 `load_module()` 装载方式：该入口会剥离 `scripts/kb` 搜索路径，本地单测进程因先前用例已将公共模块预装载进 `sys.modules` 与 `sys.path` 而掩盖了故障，落到干净独立入口触发惰性导入 `sulde_paths` 即抛 **`ModuleNotFoundError`**，且旧入口未读取 **`deployment-generation.json`** 解析封签 `runtime_root`；新入口改用 **`python -B` 子进程转发**隔离解释器启动并自动解析 `deployment-generation.json` 锁定 `runtime_root`，一并杜绝路径漂移与字节码残留。其二，Windows 检出时 Git 默认 `core.autocrlf` 会把 `34` 例黄金回放的 `\n` 改写为 `\r\n` 破坏 LF 摘要，`v0.13.6` 在 **`.gitattributes`** 锁定 `text eol=lf` 确保双平台验真一致。

![三宿主差异化派单开关与 v0.13.6 封顶交棒边界](/images/posts/p03-fig3-trihost-dispatch-and-v0136-seal-styleC.png)

抵达 `v0.13.6` 后我为主线 A 正式封顶，因为单会话旁路插件存在三条无法靠局部补丁突破的物理上限。其一是**跨仓并发协调**：插件生命周期锁死在单个宿主会话的钩子调用内，既看不到其余 `22` 个仓库的在途状态，也无法仲裁多 Worker 并发上限、租约锁与跨仓契约依赖。其二是**上下文跨窗口状态账本**：当长会话逼近水位须切换新窗或进入无人值守定时巡检时，寄生在旧窗的插件随窗口休眠终止，无法承担跨窗口单写者账本与配额熔断。其三是**独立盲审防火墙**：为避免与宿主沙箱双重死锁并保护前缀缓存，`advisory-v1` 决定了插件只提示不否决，硬拦截契约门禁与剥离作者辩词的零历史对抗审查必须外置。

工程取舍上，若研发场景仅限单一宿主内的单一小型仓库，保留 Sulde 的 `1 ms` 进程内只读知识库检索、10 键零模型耦合静态检查与基础回归单测便已足够，无需额外维护多仓租约锁或外层编排底座。而当交付规模扩展至 `23` 仓并发协作、必须隔离执行上下文并守住合入终局质量时，单会话插件就此正式交棒外层单写者控制面——下一篇 **[第 4 篇（74 行微内核、跨内核双锁与红方盲审：23 仓单写者控制面实录）](/zh/posts/bot-soul-microkernel-architecture/)** 将拆解如何将派单协议压缩 `63.46%`，收敛为 `74` 行常驻微内核 `SOUL.md`、`.harness/` 跨内核双锁脚本与零历史 `Gate 2` 盲审防火墙。
