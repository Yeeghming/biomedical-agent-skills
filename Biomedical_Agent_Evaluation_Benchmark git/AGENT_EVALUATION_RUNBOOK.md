# V0.5.1 真实 Agent 评测执行说明

## 冻结实验条件

- 当前为 NOT_RUN。留出集 24 个案例，A/B/C 各执行 1 次，合计 72 槽位。开发集 11 个案例，可先选新增 SYN-33 至 SYN-35 校准阅卷。不要用留出结果调提示词或评分规则。
- A 仅提供共同任务与案例。B 增加 S13，在综合案例中加载同一套领域技能。C 使用 B 的技能配置并增加 S08/S11 核验要求。使用相同模型快照、系统指令、解码、工具访问、运行上下文和输出预算；每次开启独立会话。随机化执行顺序并记录顺序、日期及异常。
- 复制 holdout_plan.json 为 locked_plan.json。按 run_config.template.json 填写实际配置，并把完整对象同时写入 locked_plan.json 的 configuration 与供导入的 model.json。保存锁定后的计划；试跑若需要不同配置，应另建计划和记录，不能混入正式配对。

## 执行及留档

在解包后的 Benchmark 根目录执行。下列重定向示例使用保持 UTF-8 的 shell，如 PowerShell 7 或 Bash。预先建立 runs 目录；blinded 目录由命令创建且须不存在。

    python -B reconcile_runs.py holdout_plan.json > preflight_status.json
    python -B prepare_prompt.py holdout SYN-05 C ../Biomedical_Agent_Skills > prompt.txt
    python -B record_results.py runs/R001.json R001 SYN-05 C prompt.txt model.json --raw raw.txt --final final.txt --verification verification.txt
    python -B reconcile_runs.py locked_plan.json runs > completion.json
    python -B blind_responses.py runs blinded private-map.json
    python -B validate_scores.py scores.json private-map.json
    python -B summarize_results.py scores.json private-map.json > summary.json

只向受测会话提供生成的 prompt。手动将实际输出完整保存为 UTF-8 raw.txt。final.txt 是不修改内容的连续逐字节摘录，保留模型错误、证据和限制。verification.txt 可选，保存实际核验段落的逐字节摘录。不能拆分时保留原始输出并登记原因；正式运行清单不会把未确认的最终回答当作完成。记录失败使用 --status FAILED，可记录 --status NOT_RUN；重试使用新 run ID 并保留前次失败。若有多个适格完成，先按预注册规则裁定，保留原始记录和选择依据再建立正式评分输入集。勿静默删掉多次运行。

盲评目录只含盲评 ID、案例 ID 和最终回答文本。协调员保管原始输出、独立核验摘录和配对映射，按私有映射中的 detected_markers 及人工阅读登记残留泄漏。无法无损清除时保留原文并记录分析是否纳入；评分者不得获得映射或日志。关键词检查只是辅助识别明显条件线索，并不保证完全盲评。score_example.json 展示评分格式。先以可核查证据评事实门槛，再单独给叙事维度 0/1/2 或 N/A。复核至少记录争议和证据理由；一人评分不标为双人评分。

按案例、重复、评审人和实际配置配对。报告每维有效数、N/A、缺评分、配置不一致和配对差异。事实门槛、严重问题、叙事质量各自报告；同为 PASS 的改写仍可能出现有效叙事差异。另行报告预定运行缺口、失败、未纳入盲评和泄漏。有效数按匹配的评分记录计，双人评分不表示多出独立案例。当前未产生真实模型输出，未调用 API。
