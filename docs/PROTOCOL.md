# Assay 验证协议 v0.1

## 目标

对一篇论文项目给出一个**可核查的 verdict**：每一步都记录跑了什么、结果如何、跳过的原因。

## 阶段

| 阶段 | 组件 | 检查什么 | 输入 |
| --- | --- | --- | --- |
| `numbers` | claimforge | 正文每个小数是否由命名槽位从 manifest 渲染 | `spec.md` + `manifest.json` |
| `claims` | sciagent | 数字溯源 + claim 规则（如未说明切分方式的 AUC） | 手稿 + `results/` |
| `bench` | geoveribench | 所用模型在地学微任务上的确定性得分 | 模型适配器（v0.2 接入） |
| `pipeline` | op1-pipeline | 研究阶段状态是否完整 | `pipeline/state.json` + `pipeline/verdict.json` |

v0.1 实现 `numbers`、`claims` 与 `pipeline`；`bench` 是独立命令（`assay bench`）。

## 状态

| status | 含义 |
| --- | --- |
| `pass` | 命令退出码 0 |
| `fail` | 命令退出码非 0，或超时 |
| `skip` | 未运行，**必须**有 `reason` |

## Verdict 聚合

- 任一阶段 `fail` → **REJECT**
- 无 `fail`、全部 `pass` → **PASS**
- 无 `fail`、至少一个 `pass`、其余 `skip` → **PARTIAL**
- 全部 `skip` → **EMPTY**

## 规则

1. 不使用 LLM 裁判；每个阶段的结果来自确定性命令的退出码。
2. 失败调用不得从记录中消失；时间与输出尾部都保留。
3. `skip` 必须写明原因和补救方法。
4. 输出里不得出现密钥；命令记录只保留可公开的部分。
5. verdict 文件写进项目目录，随项目一起归档。
6. CLI 退出码：`0` 无失败（`PASS` / `PARTIAL`），`1` 有 `REJECT`，`2` 用法错误，`3` 全部 `skip`（`EMPTY`）。`PARTIAL` 与 `PASS` 的区分见 verdict JSON 中的 `verdict` 字段。
