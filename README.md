# Assay · 可验证科研栈

> 一个会拒绝出稿的科研工作流。

[![CI](https://github.com/beici-dev/assay/actions/workflows/ci.yml/badge.svg)](https://github.com/beici-dev/assay/actions/workflows/ci.yml)

Assay 把四个独立的可验证工具编排进同一条流程，对一篇论文项目做一次「化验」，输出统一的 verdict。

## 四个组件

| 组件 | 职责 | 许可证 |
| --- | --- | --- |
| [claimforge](https://github.com/beici-dev/claimforge) | 数字闸门：正文每个小数必须由槽位从结果文件渲染 | AGPL-3.0 |
| [sciagent](https://github.com/beici-dev/sciagent) | 手稿审计：数字溯源 + claim 规则 | Apache-2.0 |
| [geoveribench](https://github.com/beici-dev/geoveribench) | 确定性基准：地学微任务，无 LLM 裁判 | MIT |
| [op1-pipeline](https://github.com/beici-dev/op1-pipeline) | 研究流水线：26 阶段状态机 | MIT |

**组合，不合并。** 四个组件保留各自仓库和许可证，Assay 只做编排与协议。

## 核心原则

1. 数字必须**绑定**，不能只是“碰巧相等”。
2. claim 必须**可审计**，不只是算术正确。
3. 模型必须在**确定性任务**上评测，错误留在分母里。
4. 流程必须**可复现**，每一步有记录。
5. **跳过必须写明理由**，静默成功是可验证性最大的敌人。

完整的定位、创新点与路线，见 [`docs/CHARTER.md`](docs/CHARTER.md)。

## 研究级使用与边界

这个项目为科研使用而设计，但没有任何系统是万无一失的。这里承诺的是三件事：

- **失败可见**：每个阶段记录退出码、耗时与输出尾部；跳过必须写明原因与补救方法。
- **影响有界**：闸门只证明出处，不证明真实性；基准只测拒绝能力，不测模型智能。
- **结果可复现**：版本固定、结果文件入库、测试与 CI 可重跑。

这些是研究级的最低要求，不是保险单。

## 快速开始

两种用法：

1. **直接用检出**（推荐）：数据命令（`bench`、`geobench`、`init`）需要仓库里的 `bench/`、`kit/`，所以最省事的是克隆后直接运行 `./assay`。
2. **pip 安装 CLI**：`pip install .` 之后任意目录都能用 `assay verify`；数据命令用 `ASSAY_HOME=/path/to/assay assay bench`。

```bash
./assay status                 # 看看本机有哪些组件可用

# 在一篇论文项目里运行完整化验
ASSAY_SCIAGENT_DIR=/path/to/sciagent ./assay verify ./my-paper
```

## 命令

| 命令 | 作用 |
| --- | --- |
| `assay init <目录>` | 新建论文项目骨架（spec、results、README） |
| `assay status` | 组件可用性 |
| `assay verify [目录]` | 运行化验，写出 `assay-verdict.json` |
| `assay bench [--auditor "命令"]` | 审计基准：校验案例，或给审计器打分 |
| `assay geobench [list\|smoke]` | 运行 geoveribench：列任务，或用参考答案自检 |
| `assay pipeline [项目目录]` | 读取 op1 阶段状态与闸门 verdict |

`examples/paper-demo/` 是一个可运行的协议演示（用桩命令，不产生真实审计结果）：

```bash
./examples/paper-demo/run-demo.sh
```

输出：终端摘要 + `my-paper/assay-verdict.json`。

```json
{
  "protocol": "assay/0.1",
  "project": "my-paper",
  "finished_at": "2026-12-19T12:00:00Z",
  "verdict": "PARTIAL",
  "stages": [
    { "name": "numbers", "tool": "claimforge", "status": "pass", "exit_code": 0 },
    { "name": "claims", "tool": "sciagent", "status": "skip", "reason": "未设置 ASSAY_SCIAGENT_DIR" }
  ]
}
```

退出码：`0` 无失败（PASS / PARTIAL），`1` 有 REJECT，`2` 用法错误，`3` 没有任何阶段可运行（EMPTY）。

## 它不是什么

- 不是新的 agent 框架
- 不是论文生成器
- 不是把四个仓库的代码合并成一个（许可证不同，也没必要）

## 路线图

- **v0.1（本仓库）**：编排器 + verdict 协议
- **v0.2**：一篇演示论文，完整走一遍 idea → op1 → claimforge → sciagent → geoveribench → verdict
- **v0.3**：方法论文（协议 + 案例）· 草稿：[`docs/paper.md`](docs/paper.md)
- **v1.0**：公开发布

## 版权与许可

© 2026 beici-dev。本仓库的代码与文本以 MIT 许可发布（见 `LICENSE`）；引用的四个组件仍遵循各自许可证。引用信息见 `CITATION.cff`。
