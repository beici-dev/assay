# Assay: 一个以「拒绝」为交付物的可验证科研栈

**Assay: an audit layer for AI-driven research**

© 2026 beici-dev · 工作论文（未经同行评审） · 联系：z1215565586@gmail.com

---

## 摘要

AI 科学家已经能把「想法 → 实验 → 论文」自动化，生成端的瓶颈正在从产出转向可信度：数字在草稿里漂移、claim 算术正确但叙述错误、基准用 LLM 当裁判、失败的调用从分母里消失。本文提出 Assay：一个把既有可验证工具编排成审计层的协议与参考实现，其交付物不是论文，而是一个可核查的 verdict。协议定义了四个阶段（数字闸门、claim 审计、确定性基准、研究流水线）、三种状态（pass / fail / skip）与聚合规则，并要求每一次跳过都写明理由。参考实现组合四个独立组件而不合并其代码。我们报告了三项评估：在一篇演示论文上，真实工具链给出 PASS；在一个 14 案例的「拒绝能力」审计基准上，参考审计器捕获全部 5 个拒绝案例、0 漏掉，但 11/14 完全一致，2 个误杀均作为已知问题记录；在一个 26 阶段的真实研究项目上，三阶段检查全部通过。案例研究表明，这类审计针对的正是作者作品集中反复出现并公开纠正过的那类错误。

## 引言

2026 年的开源生态里，帮助 agent 写代码与研究论文的项目已经非常拥挤：Sakana 的 AI-Scientist 及其后续版本、EvoScientist，以及围绕 agent skills 的大量工具。生成已经不再是稀缺品。

稀缺的是**可信度**。一个数字可以完美地来自某个结果文件，却仍然误导读者：

- 它可能是从旧日志复制来的，四舍五入后与当前结果相差一个有效位；
- 它可能算术正确，但缺少切分方式：在空间自相关数据上，同一份数据随机切分给 0.931，分块切分给 0.881；
- 它可能被 LLM 裁判打了一个不可复现的分数；
- 失败的超时调用可能被悄悄从分母里删掉，报出来的分数比真实的好。

作者在自己的作品集中遇到过上述每一类错误，并公开纠正过（见案例研究）。这些经历指向一个统一的结论：

> 一个数字，只有别人能核查，才值得报告。

本文的主张是：**可验证的科研流程不是「更快地产生结果」，而是「在数字没有出处时拒绝产生结果」。**

贡献：

1. **Assay 协议**：阶段、状态、verdict 聚合规则，以及「跳过必须写明理由」的约束（协议一节）。
2. **参考实现**：组合四个独立组件（claimforge、sciagent、geoveribench、op1-pipeline），不合并代码，各保留许可证（实现一节）。
3. **「拒绝能力」审计基准**：8 个案例，测审计器「该不该拒绝」，而不是模型「做出了什么」（审计基准一节）。
4. **真实项目上的端到端运行**：演示论文与一个 26 阶段研究项目（评估一节）。

## 相关工作

**生成端。** AI-Scientist 及其后续工作把研究流程自动化到「workshop 级」论文。这类系统优化的是产出速度与质量，审计不是它们的核心目标。

**审计端。** factcircuit 提供 claim-证据验证循环；deepdive 维护 claims ledger；AutoScholarLoop 与 ai4s-skills 在流水线中加入了质量或完整性审计。这些项目与本文最接近，但多数面向「数字是否匹配实验日志」，较少检查「数字是否以读者能行动的方式报告」。

**数字出处。** `numeric provenance` 作为术语刚刚出现，生态里没有主导项目：检索（2026 年，GitHub 搜索）到的最多是低星级的单点工具。

**空间验证。** blockCV 是空间交叉验证的标准库，PyKrige、GSTools、GeoStats.jl 提供地统计基础设施。它们提供方法，不提供审计。

Assay 的位置：不生成，不重新实现上述方法，只做编排与判定。

## 协议

Assay 协议 v0.1 定义四个阶段：

| 阶段 | 组件 | 检查什么 |
| --- | --- | --- |
| `numbers` | claimforge | 正文每个小数是否由命名槽位从 manifest 渲染 |
| `claims` | sciagent | 数字溯源 + claim 规则（如未说明切分方式的 AUC） |
| `bench` | geoveribench | 所用模型在地学微任务上的确定性得分 |
| `pipeline` | op1-pipeline | 研究阶段状态与闸门 verdict |

每个阶段的状态是 `pass`（退出码 0）、`fail`（非 0 或超时）或 `skip`（未运行，必须附 `reason` 与 `fix`）。

聚合规则：

- 任一 `fail` → **REJECT**
- 全部 `pass` → **PASS**
- 至少一个 `pass`、其余 `skip` → **PARTIAL**
- 全部 `skip` → **EMPTY**

五条约束：

1. 不使用 LLM 裁判；结果来自确定性命令的退出码。
2. 失败调用不得从记录中消失，时间与输出尾部都保留。
3. `skip` 必须写明原因和补救方法。
4. 输出里不得出现密钥。
5. verdict 文件写进项目目录，随项目归档。

本版本已归档于 Zenodo，版本 DOI：10.5281/zenodo.25430550；概念 DOI：10.5281/zenodo.25430549。

## 实现

`assay` 是一个零依赖的单文件 Python CLI。四个组件保持独立仓库与各自许可证（AGPL-3.0、Apache-2.0、MIT、MIT），Assay 只通过子进程编排它们：

![架构图](figures/arch.png)

*Assay 的编排结构：四个独立组件汇入统一的协议与 verdict，跳过必须写明理由。*

| 命令 | 作用 |
| --- | --- |
| `assay init <目录>` | 新建论文项目骨架 |
| `assay verify [目录]` | 运行 available 阶段，写出 `assay-verdict.json` |
| `assay bench [--auditor 命令]` | 审计基准：校验案例或给审计器打分 |
| `assay geobench [list\|smoke]` | 地学基准：列任务或参考答案自检 |
| `assay pipeline [目录]` | 读取 op1 阶段状态与闸门 verdict |

**组合而不合并**是一个有意的设计：四个组件的许可证不同、维护节奏不同，合并会同时增加法律与工程负担；而审计的价值来自「独立」，合并反而削弱。

## 评估

所有运行均在单台 Ubuntu 笔记本上完成，2026 年，Python 3.14，Node 22。工具版本：claimforge 1.3、sciagent 0.1、geoveribench 0.2。

### 端到端演示

在 `examples/paper-demo`（一篇带槽位手稿的迷你论文）上：

- claimforge：PASS，5 个数字检查，0 个未解释；
- sciagent：PASS，3 条 claim 检查，8 个数字全部追踪；
- Assay verdict：**PASS**。

演示中的远景审计数字：随机 AUC {{runs.demo_auc_random.value:.3f}}、分块 AUC {{runs.demo_auc_blocked.value:.3f}}、膨胀 {{runs.demo_inflation.value:+.4f}}、残差变程 {{runs.demo_residual_range_km.value:.1f}} km。

值得记录的是第一次运行：审计器**拒绝**了手稿，理由是「报告了 AUC 但没有说明验证方式」。补全切分方式、区块度数与残差变程后才通过。这正是审计层应有的行为：先拒绝，再放行。

### 审计基准（拒绝能力）

`bench/cases.json` 含 14 个案例：5 个应 REJECT，4 个应 WARN，5 个应 PASS。每个案例给出一份手稿和结果文件，期望 verdict 与应触发的规则是确定的。

参考审计器（sciagent）的结果：

![基准结果](figures/bench.png)

*审计基准结果：两个故意错误的桩审计器用于验证打分逻辑，sciagent 为参考审计器。*

| 指标 | 结果 |
| --- | --- |
| 捕获 REJECT | 5/5 |
| 漏掉 | 0 |
| 误杀 | 2 |
| 完全一致 | 11/14 |

用故意错误的桩审计器验证打分逻辑本身：总是 PASS 的桩会漏掉全部拒绝案例；总是 REJECT 的桩会误杀全部接受案例。14 个案例只够验证协议，不够给审计器排名。

两个误杀都是已知的规则粗糙之处：数字溯源没有上下文，年份（2026）、解释器版本（3.14）和 URL 里的数字都会被当成未溯源数字；另外，短破折号写成的区间（2.1–9.5）不会被区间规则识别。这些案例不删，作为已知问题保留。

计数的 Wilson 95% 区间：5/5 捕获为 [0.57, 1]，11/14 完全一致为 [0.52, 0.92]。案例的期望 verdict 由规则推出，而不是取自审计器的输出；但规则、案例与参考审计器出自同一作者，这是自评结果，需要外部审计器或独立团队复核。

### 全栈运行

在 op1-pipeline 的真实项目上运行 `assay verify`：

```
[PASS] numbers   claimforge    exit 0
[PASS] claims    sciagent      exit 0
[PASS] pipeline  op1-pipeline  阶段 26/26 · last_check PASS · 闸门 PASS
verdict: PASS
```

另用 `assay geobench smoke` 自检地学基准：27 个任务、3 个轨道，参考答案全部得分 {{runs.geobench_reference_score.value:.1f}}，0 解析错误、0 超时。

同一项目上不带 allowlist 的首次构建被拒绝：{{runs.op1_first_reject_issues.value:.0f}} 条（`unbound_number` 与 `unexplained_number`），补上 allowlist（推导常数、版本号）后通过。闸门确实会咬人，不是摆设。

## 案例研究：作者作品集里的真实错误

| 项目 | 错误 | 如何被发现 | 结果 |
| --- | --- | --- | --- |
| minform | 氧平衡二分法搜索方向错误 | 独立复现 | Fe³⁺ 0.878 → 0.700533，Mg# 76.0 → 72.6609 |
| sedchem | 比例的分母错误（304/8,653 vs 304/2,052） | 读者评论 | 14.8% 更正为 4.9%（区间 [2.1%, 9.5%]） |
| bc-prospectivity | 「因子 16」被安在错误的两端点对上 | 公开评论 | 更正文章：16 属于 1,000→50,000 行（0.0067→0.1107） |
| geoveribench | v0.1 两个参考值缺陷 | 独立校验 harness | v0.2 修正，两任务分数不可直接比较 |
| ore-aggregation | 439 个数字需逐一追溯 | 数字—结果审计脚本 | 全部可追溯 |

各行原始记录见对应仓库的 README 与公开 issue/PR。一个共同点：这些错误都不是「不会算」，而是**报告链条上的断点**。审计层针对的正是这一类错误。

## 局限

- sciagent 的 claim 规则只匹配英文措辞：中文手稿不会被规则命中。基准案例因此用英文。
- 审计基准只有 8 个案例、一个参考审计器，不足以排名。
- 四个组件未合并，安装与版本对齐仍有成本。
- 协议只覆盖结构化论文项目，不覆盖自由形式的博客或数据集发布。
- 闸门证明出处，不证明真实性：绑定正确的数字仍可能来自错误的模型设定。
- 规则、案例与审计器出自同一作者，存在自评偏差；尚未与 LLM 审计器或独立团队对比。
- 单作者、未经同行评审；所有结果都可以在本仓库复现。

## 结论

生成端已经拥挤，验证端仍然稀薄。Assay 把「拒绝」作为交付物：数字没有出处，就不出稿。协议是开放的，实现是组合式的，基准是可扩展的。下一步是把它交给更多外部用户，让基准的案例库从真实审计中增长。

## 参考文献

- SakanaAI, AI-Scientist: https://github.com/SakanaAI/AI-Scientist
- EvoScientist: https://github.com/EvoScientist/EvoScientist
- factcircuit: https://github.com/superwesleyhys-ux/factcircuit
- deepdive: https://github.com/Socialpranker/deepdive
- AutoScholarLoop: https://github.com/damonwan1/AutoScholarLoop
- ai4s-skills: https://github.com/ai4s-research/ai4s-skills
- blockCV: https://github.com/rvalavi/blockCV
- PyKrige: https://github.com/GeoStat-Framework/PyKrige
- GSTools: https://github.com/GeoStat-Framework/GSTools
- GeoStats.jl: https://github.com/JuliaEarth/GeoStats.jl

## 附录：复现

```bash
# 端到端演示（需要 claimforge、node、sciagent）
ASSAY_SCIAGENT_DIR=~/sciagent ./assay verify examples/paper-demo

# 审计基准
./assay bench --auditor "bench/auditors/sciagent.sh"

# 地学基准自检
./assay geobench smoke

# 研究流水线状态
./assay pipeline ~/op1-pipeline
```
