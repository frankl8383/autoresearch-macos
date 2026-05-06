# Prompt for GPT-5.5 Pro Review

请你作为一个严苛的医学信息学 / biomedical NLP / autonomous ML experimentation 审稿顾问，审核我上传的压缩包。请不要只鼓励我，请严格判断这个课题是否还有发表价值、目前最适合投什么层级的期刊、最大漏洞在哪里、下一步 2-6 周该如何补强。

## 项目背景

这个项目基于 `autoresearch-macos` 改造。原始工具的机制是让 AI agent 修改训练脚本、运行固定时间预算的小型语言模型训练实验，并用验证指标决定保留或回滚。我的改造方向是：

```text
低资源 biomedical autonomous experimentation 审计框架：
在个人 Mac / Apple Silicon / 固定 5 分钟训练预算下，
围绕 PubMedQA evidence QA 任务，评估 autonomous agent、random search、
manual tuning 的训练策略是否可靠，以及语言模型验证损失 lm_val_bpb
是否能作为下游医学文献问答能力的代理指标。
```

请注意：我现在不打算把论文写成“agent 训练出了更好的医学问答模型”，而是写成：

```text
Auditing low-resource autonomous experimentation for biomedical evidence QA:
proxy-metric mismatch, seed instability, traceability, and minority-class behavior.
```

## 当前已完成内容

压缩包中包含：

```text
docs/
analysis/
outputs/
baselines/
configs/
prepare_biomed.py
eval_pubmedqa.py
train_biomed.py
prepare_scifact.py
results_biomed.tsv
results_repeated_controls.tsv
results_locked_replicates.tsv
```

关键文档请优先阅读：

```text
docs/manuscript_methods_results_draft.md
docs/innovation_audit_upgrade_plan.md
docs/manual_error_analysis_results.md
docs/manuscript_results_synthesis.md
docs/repeated_seed_control_results.md
docs/scifact_biomedbert_external_validation.md
docs/test_split_freeze_notice.md
docs/agent_prior_knowledge.md
docs/hypothesis_first_autoresearch_protocol.md
docs/hypothesis_first_upgrade_plan.md
docs/related_work_agent_audit_sources.md
docs/ai_use_disclosure_draft.md
```

关键结果表请优先阅读：

```text
outputs/manuscript_tables/table1_dataset_splits.tsv
outputs/manuscript_tables/table2_repeated_seed_comparison.tsv
outputs/manuscript_tables/table3_pubmedqa_reference_baselines.tsv
outputs/manuscript_tables/table4_pubmedqa_per_class_audit.tsv
outputs/manuscript_tables/table5_scifact_external_validation.tsv
outputs/manuscript_tables/table6_key_paired_bootstrap_differences.tsv
outputs/manuscript_tables/table7_full_pairwise_validation_audit.tsv
outputs/manuscript_tables/table8_manual_error_taxonomy_draft.tsv
outputs/manuscript_tables/table13_context_use_sanity.tsv
outputs/manuscript_tables/table14_calibration_sanity.tsv
outputs/manuscript_tables/table15_claim_safety_matrix.tsv
outputs/manuscript_tables/table16_protocol_guardrail_checklist.tsv
outputs/manuscript_tables/table17_retrospective_alignment_audit.tsv
outputs/prediction_level_audit_full/paired_bootstrap_diffs.tsv
outputs/innovation_audit/proxy_metric_mismatch/proxy_metric_mismatch_summary.tsv
outputs/innovation_audit/example_instability/agent_vs_random_example_deltas.tsv
outputs/innovation_audit/agent_trace_taxonomy/trace_family_summary.tsv
outputs/innovation_audit/manual_error_analysis/agent_effect_summary.tsv
outputs/innovation_audit/manual_error_analysis/manual_error_analysis_template.tsv
outputs/hypothesis_audit/claim_safety_matrix.tsv
outputs/hypothesis_audit/protocol_guardrail_checklist.tsv
outputs/hypothesis_audit/retrospective_alignment_audit.tsv
outputs/experiment_cards/agent_aux_a20f5b7.md
```

关键图请查看：

```text
outputs/figures/prediction_audit/prediction_audit_figure_package.png
outputs/figures/proxy_metric_mismatch/proxy_metric_mismatch.png
outputs/figures/context_use_sanity/context_use_sanity.png
outputs/figures/calibration_sanity/calibration_sanity.png
outputs/figures/hypothesis_first_workflow/hypothesis_first_workflow.png
```

## 目前核心结果

### PubMedQA 数据

使用 PubMedQA PQA-L expert-labeled 1000 条，当前 split：

```text
train: 700
val: 150
test: 150
```

PubMedQA test split 已在早期 audit 阶段打开，后续不再用于方法选择。请特别评估这个 test-freeze 处理是否足够，以及如何在投稿中诚实处理。

### Repeated-seed comparison

对关键 manual/random/agent 配置做了 5 seeds validation repeated comparison：

```text
seeds: 42,43,44,45,46
```

关键均值：

```text
random_primary_best_7147e14:
  lm_val_bpb = 2.1403
  acc = 0.5547
  macro-F1 = 0.2573
  Brier = 0.5651

agent_aux_a20f5b7:
  lm_val_bpb = 2.3770
  acc = 0.4960
  macro-F1 = 0.3291
  Brier = 0.6532
```

解释：agent auxiliary 不是全面更好。它牺牲 accuracy 和 calibration，但改善 macro-F1，主要来自 no-class behavior。

### Prediction-level audit

Agent auxiliary vs random primary:

```text
accuracy difference = -0.0587
macro-F1 difference = +0.0718
Brier difference = +0.0881  # worse because lower Brier is better
F1-no difference = +0.2925
F1-maybe difference is small/uncertain
```

Full pairwise validation audit, agent auxiliary minus comparator:

```text
vs random primary:
  macro-F1 +0.0718, 95% CI +0.0316 to +0.1090
  F1-no +0.2925, 95% CI +0.2025 to +0.3716
  Brier +0.0881, 95% CI +0.0488 to +0.1286  # worse

vs random_macro_f1_best_8a1209b:
  macro-F1 +0.0179, 95% CI -0.0207 to +0.0549
  F1-no +0.0899, 95% CI +0.0084 to +0.1693

vs manual_baseline_f1664dd:
  macro-F1 +0.0186, 95% CI -0.0187 to +0.0563
  F1-no +0.0881, 95% CI +0.0115 to +0.1625

vs manual_warmup10_da0044c:
  macro-F1 +0.0192, 95% CI -0.0182 to +0.0564
  F1-no +0.0817, 95% CI +0.0029 to +0.1619

vs TF-IDF LR:
  macro-F1 -0.0481, 95% CI -0.1404 to +0.0305

vs Frozen BiomedBERT:
  macro-F1 -0.1075, 95% CI -0.1938 to -0.0235
```

解释：完整成对审计不支持“agent 普遍优于 random/manual”。它支持更谨慎的说法：
agent auxiliary 主要是一个 no-class behavior intervention；相对 BPB-selected
random primary 的 macro-F1 改善明显，但相对最强 macro-F1 random/manual
controls 的优势很小且不确定。

### Proxy-metric mismatch

`lm_val_bpb` 与下游指标不一致：

```text
seed-level Spearman lm_val_bpb vs accuracy = -0.463
seed-level Spearman lm_val_bpb vs macro-F1 = +0.389
config-mean Spearman lm_val_bpb vs macro-F1 = +0.857
```

也就是说，BPB 越低不一定 macro-F1 越好；对 macro-F1 甚至方向相反。BPB 最好的 random primary 在 macro-F1 中排第 6/7，而 agent aux 在 macro-F1 排第 1/7 但 BPB 排第 5/7。

### Baselines

已经补了：

```text
majority baseline
TF-IDF + Logistic Regression
Frozen BiomedBERT/PubMedBERT embedding + Logistic Regression
SciFact external stress test with frozen BiomedBERT
```

PubMedQA validation:

```text
Majority macro-F1: 0.2375
Random primary macro-F1: 0.2573
Agent aux macro-F1: 0.3291
TF-IDF LR macro-F1: 0.3771
Frozen BiomedBERT macro-F1: 0.4365
```

SciFact dev:

```text
Majority macro-F1: 0.1929
Frozen BiomedBERT macro-F1: 0.4381
```

### Innovation audit modules

我新增了 7 个 audit modules / guardrails：

1. Proxy-Metric Mismatch Audit
2. Per-Example Instability Audit
3. Agent Trace Taxonomy
4. Manual PubMedQA Error Analysis Package
5. Context-Use Sanity Check
6. Calibration Sanity Check
7. Hypothesis-First Claim-Safety Matrix

Manual error analysis 已经过 GPT-5.5 Pro case-by-case confirmation 和 PubMed
full-abstract adjudication；最终定位仍然是 author-adjudicated illustrative
audit，不是 multi-reviewer expert consensus。

目前自动 triage / final review 支持：

```text
agent_corrected_random_yes_collapse / no:
  n = 12
  mean_delta_correct = +0.6833

agent_overcorrected_random_correct / yes:
  n = 8
  mean_delta_correct = -0.7750

agent_increased_instability:
  yes/no/maybe 都存在
  mean agent flip rate roughly around 0.40

final main-text examples:
  n = 6

supplement-only examples:
  n = 18
```

新增 hypothesis-first protocol：

```text
docs/agent_prior_knowledge.md
docs/hypothesis_first_autoresearch_protocol.md
outputs/hypothesis_audit/claim_safety_matrix.tsv
outputs/hypothesis_audit/protocol_guardrail_checklist.tsv
outputs/experiment_cards/agent_aux_a20f5b7.md
```

核心 claim-safety 结果：

```text
Allowed:
  agent auxiliary produced a class-behavior shift / no-class recovery
  relative to BPB-selected random primary.

Forbidden:
  agent outperformed random/manual search.
  agent improved calibration.
  lower lm_val_bpb is a sufficient downstream proxy.
  PubMedQA macro-F1 proves abstract-grounded reasoning.
  SciFact validates the autoresearch small LM.
  the system is clinically useful.
  the hypothesis-first protocol prospectively governed the original search.
  the opened PubMedQA test split is blind held-out confirmation.
  calibration diagnostics are clinical reliability estimates.
  the fixed 5-minute budget estimates the best possible low-resource model.
```

重要说明：

```text
Hypothesis-first protocol 是在原始 PubMedQA single-run search 之后形式化的。
它不改变任何已有数值结果，而是对现有成果做 retrospective evidence grading，
并作为未来 agent runs 的 prospective protocol。
当前 manuscript-facing reruns 应使用 run_config_replicates.py 加显式 JSON configs；
旧的 run_locked_replicates.py 已弃用，因为它不显式加载 agent_aux_a20f5b7 配置。
请特别审核这种 retrospective/prospective 区分是否足够诚实、是否还需要补强。
```

## 请你重点审核的问题

请按以下结构输出，尽量具体，不要泛泛而谈。

### 1. Go / Conditional Go / No-Go

请判断当前项目是否值得继续投稿准备：

```text
Go
Conditional Go
No-Go
```

并说明理由。

### 2. 最合适的论文定位

请判断下面哪种定位最稳：

```text
A. low-resource biomedical QA model paper
B. autonomous ML agent methodology paper
C. biomedical informatics audit / reproducibility / negative finding paper
D. dataset/benchmark paper
E. workshop/tool paper
```

如果你认为需要混合定位，请给出推荐标题和摘要核心 claim。

### 3. 目前最大漏洞

请列出最可能被审稿人质疑的 10 个点，按严重程度排序。尤其请关注：

```text
PubMedQA test split 已打开
PQA-L 样本小
agent 没有超过 random/TF-IDF/BiomedBERT
manual error analysis 目前还不是人工最终标注
SciFact 只做了 frozen BiomedBERT，不是 autoresearch model
val_bpb 与 downstream 指标不一致该如何正面写
```

### 4. 下一步 2-6 周补强路线

请给出最小可行补强路线，要求区分：

```text
必须做
强烈建议做
可选但能提高档次
不建议做，容易跑偏
```

请具体到实验、脚本、表格、图、论文段落。

### 5. 投稿建议

请根据当前结果和补强后潜力，给出：

```text
最稳期刊
较合理期刊
可冲期刊
不建议期刊
```

请说明每类期刊的大致 IF 区间、是否适合 0 APC / 非 OA 路线，以及为什么。

### 6. 论文创新性还能怎么增强

请不要建议“训练更大模型”这种泛泛方向。请围绕当前资产提出创新增强方案，例如：

```text
proxy-metric mismatch index
agent trace reproducibility scoring
example-level instability taxonomy
manual biomedical error analysis
external validation strategy
calibration / uncertainty / Brier decomposition
```

### 7. 图表和论文结构

请建议最终论文需要哪些表和图。请指出现有图表是否够、是否有重叠/表达不清、还缺哪张关键图。

### 8. 严格写法

请给出：

```text
可以写的强 claim
不能写的过度 claim
摘要改写建议
标题改写建议
Discussion 和 Limitations 必须写什么
```

### 9. 最终结论

请用一句话给出你的最终判断：

```text
这个课题现在最应该写成 ______，目标投 ______，下一步最关键补 ______。
```

请基于压缩包内的真实结果判断，不要假设有更好结果。
