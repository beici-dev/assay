# Contributing

谢谢你有兴趣。这个项目很小，规则也简单。

## 报告问题

用 issue 模板，附上复现命令、期望与实际输出。

## 修改代码

1. 先跑测试：`python3 -m unittest discover -s tests -v`
2. 保持零依赖：CLI 只用 Python 标准库。
3. 新行为要带测试；修 bug 先写一个会失败的测试。
4. 不把 agent 的代码合并进本仓库：Assay 只做编排。

## 提交信息

一句话说清楚改了什么、为什么。
