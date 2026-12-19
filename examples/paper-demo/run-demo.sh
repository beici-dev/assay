#!/usr/bin/env bash
# 协议演示：用桩命令（true / false）展示 verdict 聚合。
# 这里没有进行任何真实审计；真实审计需要安装 claimforge 与 sciagent。
set -euo pipefail
cd "$(dirname "$0")"

echo "=== 1) 闸门与审计都通过 → 期望 PASS ==="
ASSAY_CLAIMFORGE_CMD="true" ASSAY_SCIAGENT_CMD="true" ../../assay verify .
echo
echo "=== 2) 闸门失败 → 期望 REJECT（退出码 1）==="
ASSAY_CLAIMFORGE_CMD="false" ASSAY_SCIAGENT_CMD="true" ../../assay verify . || true
