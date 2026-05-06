# GPT-5.5 Pro Review Prompt: IJMI-Oriented Audit Manuscript

请你作为一个非常严苛的 **medical informatics / biomedical NLP / autonomous ML experimentation** 审稿顾问，审查我上传的压缩包，并给出下一步写 **International Journal of Medical Informatics (IJMI)** 风格初稿的详细建议。

请不要泛泛鼓励。请把它当作一个准备投稿的单作者、0 版面费、subscription-route 目标项目来审。

## 目标期刊与作者约束

目标优先级：

```text
1. International Journal of Medical Informatics (IJMI), subscription route, 0 APC
2. Journal of Biomedical Informatics (JBI), subscription route, 0 APC, more difficult
3. Methods of Information in Medicine, fallback
```

作者约束：

```text
Only one human author.
First author = corresponding author = myself.
AI tools are not authors.
```

请特别判断：单作者 + AI 工具辅助 + author-adjudicated illustrative error audit 这种设定，在 IJMI 投稿中最大的风险是什么，应该如何披露和措辞。

## 当前论文定位

不要把这篇文章理解为 PubMedQA 性能论文。当前最稳定位是：

```text
A biomedical informatics audit/reproducibility study of low-resource autonomous ML experimentation.
```

核心题目候选：

```text
A Reproducibility Audit of Low-Resource Autonomous Experimentation for Biomedical Evidence Question Answering
```

核心贡献不是 “agent 训练出了更好的模型”，而是：

```text
在个人 Apple Silicon / 固定 5 分钟预算 / PubMedQA evidence QA 场景下，
建立并审计一个低资源 autonomous biomedical NLP 实验流程，
揭示 single-run optimism、seed instability、lm_val_bpb proxy-metric mismatch、
class-behavior trade-off、context-use artifact 和 calibration trade-off。
```

新增的协议级贡献：

```text
hypothesis-first autonomous experimentation protocol
agent prior knowledge
experiment cards
volatility/repeated-seed gate
proxy-metric gate
context-use gate
calibration gate
claim-safety matrix
retrospective alignment audit
```

请重点判断：这个协议级贡献是否足以让 IJMI 认为它是 medical informatics methods/audit paper，而不是小模型调参报告。

## 必读文件

请优先阅读这些文件：

```text
docs/manuscript_methods_results_draft.md
docs/manuscript_results_synthesis.md
docs/current_review_package_manifest.md
docs/gpt55pro_review_implementation_log.md
docs/agent_prior_knowledge.md
docs/hypothesis_first_autoresearch_protocol.md
docs/hypothesis_first_upgrade_plan.md
docs/related_work_agent_audit_sources.md
docs/ai_use_disclosure_draft.md
docs/test_split_freeze_notice.md
docs/manual_error_analysis_results.md
```

请重点查看这些表：

```text
outputs/manuscript_tables/table1_dataset_splits.tsv
outputs/manuscript_tables/table2_repeated_seed_comparison.tsv
outputs/manuscript_tables/table3_pubmedqa_reference_baselines.tsv
outputs/manuscript_tables/table4_pubmedqa_per_class_audit.tsv
outputs/manuscript_tables/table5_scifact_external_validation.tsv
outputs/manuscript_tables/table7_full_pairwise_validation_audit.tsv
outputs/manuscript_tables/table13_context_use_sanity.tsv
outputs/manuscript_tables/table14_calibration_sanity.tsv
outputs/manuscript_tables/table15_claim_safety_matrix.tsv
outputs/manuscript_tables/table16_protocol_guardrail_checklist.tsv
outputs/manuscript_tables/table17_retrospective_alignment_audit.tsv
```

请重点查看这些图：

```text
outputs/figures/hypothesis_first_workflow/hypothesis_first_workflow.png
outputs/figures/proxy_metric_mismatch/proxy_metric_mismatch.png
outputs/figures/prediction_audit/prediction_audit_figure_package.png
outputs/figures/context_use_sanity/context_use_sanity.png
outputs/figures/calibration_sanity/calibration_sanity.png
```

## 关键结果摘要

### PubMedQA 数据

使用 PubMedQA PQA-L expert-labeled 1000 条，自定义 locked split：

```text
train: 700
validation: 150
test: 150
```

重要限制：

```text
PubMedQA test split 已在早期 audit 阶段打开。
后续方法选择不再使用 test。
test 只能写成 post-freeze confirmatory/audit-only，不是 untouched blind test。
```

请判断这种处理对 IJMI 是否可接受，以及如何写最安全。

### Repeated-seed comparison

关键 5-seed validation 结果：

```text
random_primary_best_7147e14:
  lm_val_bpb = 2.1403
  accuracy = 0.5547
  macro-F1 = 0.2573
  Brier = 0.5651

agent_aux_a20f5b7:
  lm_val_bpb = 2.3770
  accuracy = 0.4960
  macro-F1 = 0.3291
  Brier = 0.6532
```

解释：

```text
Agent auxiliary improves macro-F1 relative to BPB-selected random primary,
mainly through no-class recovery, but worsens accuracy and Brier.
```

### Full pairwise audit

Agent auxiliary minus comparator：

```text
vs random primary:
  macro-F1 +0.0718, 95% CI +0.0316 to +0.1090
  F1-no +0.2925, 95% CI +0.2025 to +0.3716
  Brier +0.0881, 95% CI +0.0488 to +0.1286  # worse

vs random_macro_f1_best:
  macro-F1 +0.0179, 95% CI -0.0207 to +0.0549

vs manual_baseline:
  macro-F1 +0.0186, 95% CI -0.0187 to +0.0563

vs Frozen BiomedBERT:
  macro-F1 -0.1075, 95% CI -0.1938 to -0.0235
```

安全结论：

```text
Agent auxiliary is a class-behavior intervention, not global superiority.
```

### Reference baselines

PubMedQA validation macro-F1：

```text
Majority: 0.2375
Random primary: 0.2573
Agent aux: 0.3291
TF-IDF LR: 0.3771
Frozen BiomedBERT: 0.4365
```

SciFact dev：

```text
Majority macro-F1: 0.1929
Frozen BiomedBERT macro-F1: 0.4381
```

注意：SciFact 当前是 external stress test for reference baseline，不是 small autoresearch LM 的外部验证。

### Context-use sanity check

PubMedQA validation macro-F1：

```text
TF-IDF LR:
  question+context: 0.3886
  question-only: 0.3925
  context-only: 0.3546
  shuffled-context: 0.3002

Frozen BiomedBERT:
  question+context: 0.4365
  question-only: 0.4441
  context-only: 0.4290
  shuffled-context: 0.2895
```

解释：

```text
Question-only baselines are unexpectedly strong.
Shuffled-context hurts performance.
Therefore PubMedQA macro-F1 should not be presented as proof of abstract-grounded biomedical reasoning.
```

### Calibration sanity check

关键 PubMedQA validation 指标：

```text
Random primary:
  Brier = 0.5651
  ECE = 0.0321
  high-confidence wrong rate = 0.0000

Agent auxiliary:
  Brier = 0.6532
  ECE = 0.1614
  high-confidence wrong rate = 0.0747

Frozen BiomedBERT:
  macro-F1 strongest
  ECE = 0.3559
  high-confidence wrong rate = 0.3200
```

解释：

```text
Macro-F1 and reliability tell different stories.
Agent auxiliary trades calibration for no-class recovery.
Frozen BiomedBERT is stronger by macro-F1 but overconfident on this small split.
```

### Claim-safety matrix

Allowed：

```text
Agent auxiliary produced a no-class recovery / class-behavior shift relative to BPB-selected random primary.
Frozen BiomedBERT is a stronger macro-F1 reference baseline.
```

Forbidden：

```text
Agent outperformed random/manual search.
Agent improved calibration.
Lower lm_val_bpb is sufficient downstream proxy.
Higher PubMedQA macro-F1 proves abstract-grounded reasoning.
SciFact validates the autoresearch-trained small LM.
The system is clinically useful.
The hypothesis-first protocol prospectively governed the original search.
The opened PubMedQA test split is blind held-out confirmation.
Calibration diagnostics are clinical reliability estimates.
The fixed 5-minute budget estimates the best possible low-resource model.
```

Conditional：

```text
Manual error analysis can be described only as author-adjudicated illustrative audit unless a second human reviewer is added.
```

### Retrospective alignment

重要说明：

```text
The hypothesis-first protocol was formalized after the original PubMedQA single-run search.
It does not change any numeric results.
It retrospectively grades the current evidence and prospectively constrains future agent runs.
Current manuscript-facing reruns should use run_config_replicates.py with explicit JSON configs.
The legacy run_locked_replicates.py wrapper is deprecated for new evidence because it does not load agent_aux_a20f5b7 explicitly.
```

请判断这种 retrospective/prospective 区分是否足够诚实，IJMI 审稿人是否会接受。

## 请你输出的内容

请严格按以下结构输出。

### 1. Overall verdict

请给出：

```text
Go
Conditional Go
No-Go
```

并分别判断：

```text
IJMI direct submission
JBI direct submission
Methods of Information in Medicine fallback
workshop/short-paper route
```

### 2. IJMI fit

请判断这个项目和 IJMI 的 fit：

- 是否像 medical informatics methods/audit paper？
- 是否仍然太像 ML toy experiment？
- 需要如何改题目、摘要和 Introduction 才能贴近 IJMI？
- 单作者是否会显著影响可信度？

### 3. Most serious remaining weaknesses

请按严重程度排序，至少列出 8 条。

特别关注：

- PubMedQA test opened；
- hypothesis-first protocol 是 retrospective；
- agent runs 原始数量少；
- agent 没有超过 TF-IDF / Frozen BiomedBERT；
- manual error audit 不是双人 review；
- SciFact 不是 autoresearch small LM external validation；
- question-only artifact；
- calibration caveat；
- single-author AI-tool disclosure。

### 4. What must be fixed before IJMI submission

请给出 2-4 周内最小必须完成清单。

请区分：

```text
must do
strongly recommended
optional
do not do
```

### 5. IJMI manuscript blueprint

请给出详细写作方案：

- title；
- structured abstract；
- 5-7 个 keywords；
- Introduction 每段写什么；
- Methods 小节结构；
- Results 小节结构；
- Discussion 小节结构；
- Limitations 必须写什么；
- Declarations / AI-use disclosure 如何写；
- Figure/Table 主文和 supplement 如何分配。

### 6. Claim audit

请审查我现在的 claim-safety matrix：

- 哪些 allowed claim 仍然太强？
- 哪些 forbidden claim 还应增加？
- 哪些 conditional claim 可以通过小补强升级？

### 7. 是否还需要补实验

请判断是否值得再补：

- 10-seed repeated comparison；
- auxiliary weight ablation；
- true prospective hypothesis-first run；
- second human reviewer；
- small autoresearch SciFact adaptation；
- stronger calibration analysis；
- no further experiments, focus manuscript only。

请考虑我的现实约束：单作者、个人 Mac、目标 IJMI subscription route、希望尽快写初稿。

### 8. Final recommendation

请给出一句非常直接的建议：

```text
下一步应该做什么？
是否应该现在开始写 IJMI 初稿？
首投 IJMI 是否合理？
如果被拒，转投哪里？
```
