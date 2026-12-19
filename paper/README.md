# Assay 论文工程

论文的两个语言版本，正文数字经过 claimforge 闸门。

- `spec.md`：中文版
- `spec.en.md`：英文版
- `results/runs.csv`：论文中由本装置产生的数字（基准、演示、全栈运行）
- `allowlist.txt`：外部引用、版本号与解释器版本，每行都有理由
- `manifest.json`：由 `claimforge scan` 生成
- `figures.py`：生成 `figures/arch.png` 与 `figures/bench.png`

## 构建

```bash
python3 figures.py
claimforge scan results --key metric -o manifest.json
claimforge build spec.md -m manifest.json --allowlist allowlist.txt -o build
claimforge build spec.en.md -m manifest.json --allowlist allowlist.txt -o build/en

# 统一化验
ASSAY_SCIAGENT_DIR=~/sciagent ../assay verify .
```
