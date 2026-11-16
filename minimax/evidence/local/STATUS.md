# 验证状态

2026-11-16：Linux / WSL、Python 3.11.18、PowerContext 1.2.0、pylibseekdb 1.4.0.post2、pytest 8.4.2。

真实端到端证据见 ../live/。修改前 14 failed / 3 passed；修改后同一套业务测试 17 passed。
MiniMax-M2.5 国内 API 实际生成修改，seekdb 实际查询，PowerContext 跨进程状态恢复、规格重新导入和证据检查均已执行成功。

工作流测试命令：python -m pytest tests -q --junitxml=evidence/local/workflow.xml。
最终得分以比赛平台复核为准。
