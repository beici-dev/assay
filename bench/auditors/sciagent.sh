#!/usr/bin/env bash
# Assay 审计器适配器：sciagent
# 用法: sciagent.sh <case-dir>
# 需要 node 与 SCIAGENT_DIR（默认 ~/sciagent）。
set -u
dir="$1"
sciagent_dir="${SCIAGENT_DIR:-$HOME/sciagent}"
out=$(node "$sciagent_dir/cli.mjs" audit "$dir/manuscript.md" --results "$dir/results" --json 2>/dev/null)
if [ -z "$out" ]; then
  echo '{"verdict":"ERROR","rules":[]}'
  exit 0
fi
printf '%s' "$out" | python3 -c '
import json, sys
d = json.load(sys.stdin)
rules = []
for issue in d.get("issues") or []:
    r = issue.get("rule")
    if r and r not in rules:
        rules.append(r)
print(json.dumps({"verdict": d.get("severity", "ERROR"), "rules": rules}, ensure_ascii=False))
'
