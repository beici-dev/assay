# Changelog

## 0.2.0 - 2026-12-20

- 审计基准从 8 个案例扩到 14 个（对抗性案例：多语言、年份/版本号、破折号区间、百分比互认、URL 数字、只报分块）。
- 参考审计器实测：5/5 拒绝捕获、0 漏掉、2 误杀、11/14 完全一致；两个误杀已作为已知问题记录。
- sciagent 的两项修复已合并（sciagent#3）：非测量数字上下文屏蔽与短破折号区间。修复后 14 案例基准达到 14/14 完全一致。

## 0.1.0 - 2026-12-19

- `assay verify`：编排 claimforge 数字闸门、sciagent claim 审计、op1-pipeline 阶段状态。
- `assay bench`：8 案例审计基准，可给任意审计器打分（参考审计器 sciagent：8/8 完全一致）。
- `assay geobench`：接入 geoveribench 的 24 个地学微任务（list / smoke）。
- `assay pipeline`：读取 op1 阶段状态与闸门 verdict。
- `assay init`：论文项目骨架。
- 论文工程：中英文双版本，数字全部经过自己的闸门。
- 测试：标准库 unittest 套件；GitHub Actions CI。
