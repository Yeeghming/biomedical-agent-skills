# 医学科研智能体工具套件 · A/B 联动

B 工作台可独立离线使用。联动需另行解压 A 冻结的 Scientific Research Toolkit V0.5.1，并准备 Python。目录记录 12 项 Skill 和 8 组 CLI。替代子命令通过共用 C02 与 C07 组编号表示。

## 重放已验证流程

1. 打开 B，先导出当前工作区备份。在「多项目管理」导入 integration/demo/issued-workspace.json。这份合成演示工作区包含带 S07 和 C06 的已签发任务。
2. 打开「Agent 反馈」，选择 integration/demo/c06-feedback.json。核对项目、任务、实际产物及证据，再确认登记。
3. 在任务和指令中检查追加的证据。在反馈历史查看实际返回报告。第二次提交同一文件会提示重复。演示包中的 partial 文件是模拟报告，conflict 文件故意携带错误修订号。
4. 如需复跑，导出当前任务的正式反馈模板后，从终端运行下列适配器。使用当前有效版本的模板。脚本执行 A 既有的 C06 合成示例，并保存未经改写的 stdout 与标准反馈文件。

    python integration/audit_feedback.py PATH_TO_TOOLKIT feedback-template.json integration/demo

B 提供 PowerShell 命令字符串。Toolkit 的 figure-atlas 等工具可能需要 A 自己的依赖。本轮实际执行范围是 C06。Benchmark 独立运行，普通指令与联动包均未纳入评测参考答案，模型评测状态为 NOT_RUN。

## 反馈字段

schema 固定 biomedical-workbench/agent-feedback，version 为 1。projectId、stageId、taskId、instructionId 和 projectRevision 由刚签发的模板提供。feedbackId 用于去重。agentRole 与 model 描述执行方，status 为 completed、partial、blocked 或 failed。其余字段是字符串数组，包括 completed、unfinished、deliverables、evidence、tests、verification、blockers、decisions、nextSteps、filesForGPT。仅报告的文件路径不代表文件经过验证。

A 尚未指定项目许可证。联动包用于本地交接，GitHub 公开前需另行确认。
