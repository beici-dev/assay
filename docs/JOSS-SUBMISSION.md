# JOSS 投稿准备（assay）

状态：材料已备好，**尚未也不能在 2027-06-20 之前提交**。

## 为什么不能现在投

JOSS 官方预审要求（`joss.readthedocs.io/en/latest/submitting.html`）：

- 仓库必须已公开 **超过 6 个月**，并有持续的迭代历史；
- 必须有软件被用于研究的证据；
- 必须有良好的开源实践（许可证、文档、测试、CI、发布、贡献指南）。

assay 的首次提交是 **2026-12-19**，因此最早可投日期约为 **2027-06-20**。现在提交会被 desk reject。

## 已满足

- MIT 许可证、公开仓库、issue tracker；
- 测试（15 个）与 CI；
- `CONTRIBUTING.md`、`CHANGELOG.md`、`CITATION.cff`、`.zenodo.json`；
- 带标签的发布与 Zenodo DOI（版本 `10.5281/zenodo.25430550`，概念 `10.5281/zenodo.25430549`）；
- 论文草稿：`paper/joss/paper.md` + `paper/joss/paper.bib`。

## 提交前还要做（到 2027-06）

- [ ] 更新论文里的版本号、测试数与 DOI 到当时的 release；
- [ ] 核对 AI usage disclosure（列出实际用过的工具与版本）；
- [ ] 确认作者署名与单位（当前为 `beici-dev` / Independent researcher，可改）；
- [ ] 准备 ORCID（JOSS 用 ORCID 登录提交）；
- [ ] 确认有研究使用证据（自己的论文/预印本/外部使用均可加强）；
- [ ] 打最终 tag 并归档 Zenodo。

## 提交入口

- 表单：<https://joss.theoj.org/papers/new>
- 需要：ORCID 账号 + GitHub 账号（beici-dev）
- 建议填写的仓库：<https://github.com/beici-dev/assay>
- 论文路径：`paper/joss/paper.md`

## 注意

JOSS 的 AI 政策允许用 AI 辅助准备材料，但**作者与编辑/审稿人的对话必须由本人进行**（翻译除外）。审稿期间的回复可以由我起草，但发送必须由你完成。
