# 发布与 DOI

## 1. 打标签

```bash
git tag -a v0.2.0 -m "v0.2.0"
git push origin v0.2.0
```

## 2. Zenodo 归档（需要你的账号，网页操作）

1. 登录 https://zenodo.org ，进入 Settings → GitHub，把账号连接到 Zenodo。
2. 在 Zenodo 的 GitHub 列表里找到 `beici-dev/assay`，打开开关。
3. 在 GitHub 上创建 Release（或让 Zenodo 抓取已推送的 tag）。
4. Zenodo 会生成 DOI（概念 DOI + 版本 DOI），在 Release 页面可见。

## 3. 回填

- 把 DOI 写进 `CITATION.cff` 的 `doi:` 字段。
- 论文里加一行引用（`paper/spec.md` 与 `spec.en.md`）。
- 重新构建论文并跑 `assay verify paper`。

## 4. arXiv（可选）

arXiv 提交需要账号，部分分类还需要 endorsement。准备好英文手稿的 PDF 后再做。
