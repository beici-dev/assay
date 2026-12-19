# Assay 审计基准（“拒绝能力”）

## 目的

现有基准测模型**做出了什么**（题目 → 答案）。这个基准测**该不该拒绝**：给一份手稿和结果文件，审计器要判断它能否被接受，并指出触发了哪条规则。

## 案例格式

`bench/cases.json` 里每个案例：

```json
{
  "id": "unpaired-random",
  "title": "只报随机切分，没有分块对照",
  "manuscript": "# 模型评估\n\n5 折随机交叉验证的 AUC 为 0.922……",
  "results": { "cv.csv": "metric,value\nauc_random,0.922\n" },
  "expected": { "verdict": "REJECT", "rules": ["unpaired_random_score"] },
  "source": "sciagent 规则 unpaired_random_score",
  "rationale": "为什么这个案例应该被拒绝"
}
```

- `manuscript`：手稿全文（Markdown）。
- `results`：文件名 → 内容，运行时写入 `results/`。
- `expected.verdict`：`REJECT` / `WARN` / `PASS`。
- `expected.rules`：应触发的规则 id（可空）。

## 审计器契约

```
auditor <case-dir>
```

`case-dir` 里含 `manuscript.md` 与 `results/`。审计器向 stdout 输出：

```json
{ "verdict": "REJECT", "rules": ["unpaired_random_score"] }
```

退出码不参与评分；输出不可解析时记为 `ERROR`。

## 指标

| 指标 | 含义 |
| --- | --- |
| 捕获 REJECT | 期望拒绝的案例中被拒绝的比例 |
| 漏掉 | 期望拒绝但没拒绝 |
| 误杀 | 期望接受（PASS / WARN）却被拒绝 |
| 完全一致 | verdict 与期望完全相同 |

规则命中数单独显示，不参与主判定。

## 诚实规则

1. 案例来自真实错误：公开纠错与既有规则，而不是凭空构造。
2. 这不是模型能力排行榜：它测审计决策，不测解题能力。
3. 案例数少是已知局限：8 个案例只够验证协议，不够排名。
4. 规则集是自定义的：`sciagent` 六条规则加 `claimforge` 的 `unbound_number`。
5. 已知漏网要记录：审计器没抓到的案例不删，作为已知 misses 保留。

## 新增案例

1. 在 `bench/cases.json` 追加一项。
2. 运行 `./assay bench` 校验格式。
3. 有审计器时运行 `./assay bench --auditor "命令"` 看结果。

## 参考审计器

`bench/auditors/sciagent.sh` 是 sciagent 的适配器：

```bash
SCIAGENT_DIR=~/sciagent ./assay bench --auditor "bench/auditors/sciagent.sh"
```

2026-12-19 实测（sciagent 0.1.0，14 个案例）：5/5 REJECT 捕获，0 漏掉，2 误杀，11/14 完全一致。

## 已知问题（记录，不删案例）

- `year-and-version`：年份 2026 与 Python 3.14 被当作未溯源数字（`unexplained_number`）。
- `url-number`：URL 中的数字被当作未溯源数字（`unexplained_number`）。
- `en-dash-interval`：`2.1–9.5` 这种短破折号区间不被识别（`proportion_without_interval`）。

已知限制：sciagent 的 claim 规则只匹配英文措辞，中文手稿里的 random/blocked 不会被识别（AUC 规则本身与语言无关）。
