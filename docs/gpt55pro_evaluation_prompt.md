# Prompt for GPT-5.5 Pro Evaluation

你是一位严格的 biomedical NLP / medical informatics 方法学顾问，也熟悉小型语言模型训练、自动机器学习实验、agent benchmark、PubMedQA、BioBERT/SciBERT/PubMedBERT/BioGPT、lm-evaluation-harness、MLAgentBench/MLE-bench 这类工作。

请评估这个本地项目压缩包中的当前研究状态，并给出下一步最可行、最容易形成医学相关论文的建议。请不要只给泛泛建议，要基于压缩包里的代码、结果表、日志和文档做判断。

## 项目背景

这个项目基于 `miolini/autoresearch-macos` / Karpathy autoresearch 思路：让 agent 在单机 Apple Silicon / MPS 上修改训练脚本，每次固定 5 分钟训练预算，记录 keep/discard，比较手工调参、随机搜索和 agent 实验。

我们把它改造成 PubMedQA 低资源生物医学文献证据问答小模型实验平台。

核心研究问题不是追求 SOTA，而是：

> 在个人 Mac 级别算力和固定 5 分钟训练预算下，自动实验 agent 是否能发现比 manual/random 更有效的小型 biomedical LM 训练策略？语言模型验证损失 `val_bpb` 能否作为 PubMedQA yes/no/maybe 医学文献问答能力的代理指标？

## 重要文件

请优先阅读：

- `docs/pubmedqa_autoresearch_feasibility_plan.md`
- `docs/random_search_protocol.md`
- `docs/random_search_pilot_notes.md`
- `docs/phase2_random_search_summary.md`
- `docs/agent_experiment_protocol.md`
- `docs/agent_vs_random_manual_summary.md`
- `docs/locked_seed_test_protocol.md`
- `docs/locked_seed_test_results.md`
- `results_biomed.tsv`
- `results_locked_replicates.tsv`
- `prepare_biomed.py`
- `eval_pubmedqa.py`
- `train_biomed.py`
- `run_locked_replicates.py`

训练日志在：

- `run_biomed*.log`

## 当前实验设计

数据：

- PubMedQA PQA-L expert-labeled 1000 examples
- stratified train/val/test split = 700/150/150
- labels: yes/no/maybe
- tokenizer 和 splits 已锁定
- final test split 已经在最后阶段打开，之后不能再用于调参

评估：

- `val_bpb`: locked biomedical validation token stream
- PubMedQA accuracy
- PubMedQA macro-F1
- PubMedQA Brier score
- label scoring 使用 decoder LM 对 `yes/no/maybe` 的 normalized log-prob，不加分类头

对照：

- manual: 6 runs
- random: 24 runs
- agent: 4 runs
- locked repeated seeds: 42, 43, 44

## 主要结果

manual best:

```text
val_bpb=2.305425
acc=0.500000
macro-F1=0.296806
Brier=0.671487
```

random best:

```text
val_bpb=1.802148
acc=0.560000
macro-F1=0.251326
Brier=0.566909
```

single-run agent best:

```text
val_bpb=1.763899
acc=0.540000
macro-F1=0.402165
Brier=0.596773
```

agent 发现的策略：

```python
QA_AUX_WEIGHT = 0.05
QA_AUX_BATCH_SIZE = 4
QA_AUX_START_PROGRESS = 0.5
```

即训练后半段加入弱的 class-balanced answer-label auxiliary loss。

但 3-seed validation 复验显示这个单次高点不稳定：

```text
validation val_bpb:           1.865927 ± 0.025063
validation accuracy:          0.455556 ± 0.010184
validation macro-F1:          0.324431 ± 0.021295
validation Brier:             0.655712 ± 0.025079
```

最终 test split 3 seeds：

```text
test val_bpb:                 1.916655 ± 0.026390
test accuracy:                0.466667 ± 0.043716
test macro-F1:                0.361929 ± 0.039643
test Brier:                   0.645190 ± 0.017116
```

test majority baseline:

```text
majority label: yes
majority accuracy: 0.553333
majority macro-F1: 0.237482
```

因此当前最诚实的解读是：

- agent 策略没有超过 majority accuracy
- 但 test macro-F1 明显高于 majority macro-F1，说明它改善了 minority-class / balanced label behavior
- calibration 仍弱
- seed sensitivity 很明显
- `val_bpb` 与 PubMedQA downstream metrics 存在代理指标不一致

## 请你重点回答

请给出一个严格、可执行的评估报告，至少包含：

1. 这个课题目前是否还有发表价值？更像投医学信息学方法论文、workshop、JMIR Formative Research、BMC Medical Informatics and Decision Making，还是不建议继续？
2. 当前结果中，哪些可以作为论文贡献，哪些只能作为 pilot/negative finding？
3. 最大的方法学漏洞是什么？例如 PubMedQA PQA-L 太小、test 已打开、random best 没有 repeated seeds、缺少传统 baseline、没有 per-class F1/confusion matrix、缺少 bootstrap CI 等。
4. 下一步最应该做的 5 个实验是什么？请按“投入产出比”和“投稿说服力”排序。
5. 是否应该继续围绕 PubMedQA 做，还是转向 SciFact / Evidence Inference / MedMCQA / PMC OA 扩展？
6. 如何补一个更强但不昂贵的 baseline？例如 TF-IDF + Logistic Regression、PubMedBERT/SciBERT reference、majority/per-class baseline。
7. 既然 test split 已经打开，后面该如何避免继续 test leakage？是否需要把 SciFact 或新的 PubMedQA split 当作新的外部验证？
8. 论文题目、摘要核心 claim、目标期刊/会议路线应该怎么改得更稳？
9. 如果你认为当前路线不够强，请提出一个最小改造方案，让它在 4-8 周内更像可投论文。
10. 请给出一个 “Go / Conditional Go / No-Go” 判断，并说明触发条件。

## 约束

- 不要建议大规模 GPU 训练或商业 API 大量标注。
- 优先考虑个人 Mac / 低成本 / 公开数据 / 可复现。
- 不要把结果包装成临床决策模型；应定位为 biomedical literature evidence QA / evidence triage / methodology study。
- 请特别关注医学期刊审稿人会如何质疑这个工作。
- 请给出具体下一步命令、分析表格和图表建议。

请用中文回答，风格直接、严格、可操作。
