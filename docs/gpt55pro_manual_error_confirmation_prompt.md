# Prompt for GPT-5.5 Pro: Manual Error-Analysis Confirmation

你是一个严苛的医学信息学 / biomedical NLP / evidence QA 审稿顾问。请审核我上传压缩包中的 24 个 PubMedQA validation 样本人工错误分析草稿。这个任务不是再泛泛判断课题方向，而是要逐条确认这些样本能不能作为论文中的 manual / expert-reviewed error analysis 使用。

## 研究定位

项目定位是：

```text
Auditing low-resource autonomous experimentation for biomedical evidence
question answering: proxy-metric mismatch, seed instability, and class-behavior
trade-offs in PubMedQA.
```

请不要把它评估成 PubMedQA SOTA 模型论文。当前最安全主线是：

```text
agent auxiliary 不是全面更好的模型，而是一个改变类别行为的训练假设；
它相对 BPB-selected random primary 改善 macro-F1 / F1-no，
但 accuracy 和 Brier 更差，并且相对最强 macro-F1 random/manual controls 的优势很小且不确定。
```

## 你必须优先检查的文件

请先看这些文件：

```text
docs/manual_error_analysis_gpt55pro_review.md
outputs/innovation_audit/manual_error_analysis/manual_error_analysis_final_draft.tsv
outputs/manuscript_tables/table8_manual_error_taxonomy_draft.tsv
docs/manual_error_analysis_results.md
```

然后再看用于整体语境的文件：

```text
docs/manuscript_methods_results_draft.md
docs/manuscript_results_synthesis.md
outputs/manuscript_tables/table7_full_pairwise_validation_audit.tsv
outputs/prediction_level_audit_full/paired_bootstrap_diffs.tsv
docs/test_split_freeze_notice.md
```

## 你要完成的核心任务

请逐条审核 `docs/manual_error_analysis_gpt55pro_review.md` 中的 24 个 PubMedQA 样本。每个样本必须给出以下字段：

```text
case_id
pmid
gold_label
current_audit_bucket
decision
recommended_bucket
manuscript_use
needs_full_abstract
reason
```

其中：

```text
decision:
  confirmed
  revise
  exclude
  needs_full_abstract

manuscript_use:
  main_text_example
  supplementary_table_only
  exclude
  needs_more_review

needs_full_abstract:
  yes
  no
```

请严格判断，不要为了支持我的论文而勉强确认。不能确定就标 `needs_full_abstract` 或 `revise`。

## 当前 draft buckets

24 个样本当前被自动草稿分为：

```text
agent_corrected_no_example
agent_overcorrected_yes_example
seed_instability_yes
seed_instability_maybe
agent_and_random_both_wrong / maybe_label_ambiguity
```

请检查这些类别是否成立：

1. `agent_corrected_no_example`
   - 是否真的体现 random primary yes-collapse，被 agent auxiliary 推向正确 no？
   - 长答案片段是否足以支持 no？
   - 是否应改成 negative/no-effect、not-necessary、diagnostic/biomarker negative、statistical no-association 等更具体类别？

2. `agent_overcorrected_yes_example`
   - 是否真的体现 random primary 正确 yes，但 agent auxiliary 过度纠偏成 no/maybe？
   - 长答案片段是否足以支持 yes？
   - 是否适合写作“agent auxiliary harms yes-class behavior”的例子？

3. `seed_instability_yes` / `seed_instability_maybe`
   - 是否真的适合解释为 seed instability？
   - 还是因为 PubMedQA label 本身、问题措辞、摘要结论太模糊，应该改成 label ambiguity？

4. `agent_and_random_both_wrong` / `maybe_label_ambiguity`
   - 是否能说明 maybe 类别难、标签语义模糊？
   - 是否需要完整摘要才能判断？

## 请特别小心的点

请不要把自动预标注当成人工结论。请检查：

```text
1. 长答案片段是否被截断，截断是否影响判断。
2. 问题是否是 yes/no/maybe research question，而不是医学常识题。
3. no 是否来自真正 no-effect / no-association / not necessary，而不是结论里有局部 yes。
4. yes 是否有 qualified conclusion，可能导致 agent 预测 no/maybe 不是简单错误。
5. maybe 是否确实是 uncertainty，而不是缺少上下文导致无法判断。
6. 是否需要打开 PubMed URL 查看完整 abstract。
```

如果你能联网，请优先打开 PubMed URL 核对完整 abstract；如果不能联网，请基于包内 question、gold label、long-answer snippet 保守判断，并把需要完整摘要的样本标为 `needs_full_abstract`。

## 需要你输出的结果

请按以下结构输出：

### 1. Overall Verdict

请判断这 24 个样本目前是否足够支撑论文中的 illustrative manual error analysis：

```text
Go
Conditional Go
No-Go
```

### 2. Case-by-Case Confirmation Table

请逐条输出 24 行表格，字段如下：

```text
case_id | pmid | gold_label | current_audit_bucket | decision | recommended_bucket | manuscript_use | needs_full_abstract | reason
```

### 3. Revised Taxonomy

请给出你建议最终论文使用的 error taxonomy，例如：

```text
random_yes_collapse_corrected_by_agent
agent_overcorrection_from_yes
maybe_label_ambiguity
seed_instability
qualified_or_mixed_conclusion
needs_full_abstract
exclude
```

### 4. Main Text Examples

请从 24 个样本里选出最多 6 个最适合放主文的案例：

```text
2 个 agent corrected no
2 个 agent overcorrected yes
1 个 maybe ambiguity
1 个 seed instability
```

如果某类没有足够可靠样本，请直接说不建议放。

### 5. Safe Manuscript Wording

请给出一段安全写法，替换下面这种可能过度的表达：

```text
Manual biomedical error analysis showed that the agent improved biomedical reasoning.
```

请给出更稳的英文表述，强调：

```text
illustrative review
selected validation examples
class-behavior shift
not proof of biomedical reasoning
requires further expert adjudication if only one reviewer
```

### 6. Remaining Work

请列出投稿前还必须补什么，特别是：

```text
是否需要第二位 reviewer
是否需要完整 abstract
是否要算 inter-rater agreement
哪些样本不能进主文
哪些只能放 supplement
```

请务必保守。这个确认任务的价值在于防止我把自动草稿误写成人工医学错误分析。
