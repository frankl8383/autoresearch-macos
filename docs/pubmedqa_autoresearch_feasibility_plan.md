# PubMedQA Biomedical Autoresearch Feasibility Plan

Date: 2026-05-03

## One-Sentence Direction

Build a low-resource, auditable biomedical autoresearch harness around PubMedQA, then test whether an LLM coding agent can discover better small biomedical language-model training strategies than default settings, manual tuning, and random search under the same fixed 5-minute training budget.

## Recommended Paper Positioning

This should not be framed as a new state-of-the-art biomedical QA model. The defensible contribution is a methods paper:

> A low-cost, reproducible evaluation of autonomous training-strategy search for small biomedical language models, with PubMedQA as the biomedical evidence-question-answering testbed.

The paper's main question is:

> Under personal-computer-level compute, does agent-driven autoresearch improve the efficiency and downstream usefulness of small biomedical language-model training, and is validation BPB a reliable proxy for PubMedQA performance?

This framing is stronger than "we ran Karpathy autoresearch on a Mac" and safer than claiming clinical utility.

## Why PubMedQA First

PubMedQA is the right MVP dataset because it is public, biomedical, lightweight, and directly tied to evidence-oriented biomedical literature QA. The official dataset/task asks models to answer biomedical research questions with yes/no/maybe labels using PubMed abstracts, and the associated paper reports expert-labeled, unlabeled, and artificially generated subsets.

Use PubMedQA first. Do not use MIMIC, hospital records, or private clinical data in the MVP.

Recommended dataset order:

1. PubMedQA only: MVP and first manuscript.
2. PubMedQA plus SciFact: external validation if the MVP is strong.
3. PubMedQA plus Evidence Inference: stronger evidence-medicine extension, but higher complexity.
4. PMC Open Access subset: only after the PubMedQA pipeline is stable, because licenses and article reuse need careful handling.

## Target Journal Strategy

Best balance of impact factor, no mandatory APC when selecting subscription publication, and fit:

1. Computer Methods and Programs in Biomedicine
   - Best first target if the work is packaged as software/method/platform plus biomedical evaluation.
   - Needs clear reproducible pipeline, clean code, and useful evaluation.

2. International Journal of Medical Informatics
   - Best if the story emphasizes medical informatics, evidence triage, low-cost reproducibility, and transparent evaluation.

3. Journal of Biomedical Informatics
   - Strong fit but needs more methodological depth: leakage control, agent-vs-random design, statistical analysis, and ideally one external validation dataset.

4. Artificial Intelligence in Medicine
   - Only for an expanded version with stronger AI-method contribution and multi-dataset evidence.

5. Computers in Biology and Medicine
   - Higher IF but likely asks harder questions about AI novelty and biomedical contribution.

Avoid APC-heavy first targets such as BMC, JMIR, Frontiers, PLOS, MDPI, or Scientific Reports unless funding appears or a waiver is available.

## Minimum Viable Paper

### Title

Chinese:

低资源环境下自治式小型生物医学语言模型训练优化：基于 PubMedQA 的方法学评估

English:

Autonomous Optimization of Small Biomedical Language Models Under Low-Resource Constraints: A PubMedQA Methodological Study

### Core Contributions

1. A PubMedQA-specific adaptation of autoresearch-macos that keeps data preparation and evaluation locked while allowing an agent to edit only the training file.
2. A controlled comparison of default training, human tuning, random search, and agent-guided autoresearch under identical 5-minute budgets.
3. A quantitative test of whether validation BPB correlates with PubMedQA accuracy, macro-F1, and calibration.
4. A failure-mode audit of autonomous biomedical ML experimentation on consumer hardware.

### Main Claim

Agent-driven search can be evaluated as a low-resource biomedical ML methodology. The claim should be about search efficiency, reproducibility, and proxy-metric reliability, not clinical readiness.

## Experimental Design

### Data Splits

Use PubMedQA with strict locked splits:

1. Training pool:
   - Artificially generated QA examples.
   - Optional unlabeled examples formatted as biomedical text or question-context pretraining data.

2. Validation pool:
   - A fixed validation split used for `val_bpb_biomed`.
   - Agent can optimize against this only.

3. Final test pool:
   - Expert-labeled PubMedQA examples.
   - Never exposed to the agent or used for commit selection.

If possible, split by PMID to reduce leakage from duplicate or closely related abstracts.

### Training Format

Use causal LM text serialization:

```text
<|question|>
Does intervention X improve outcome Y in condition Z?

<|context|>
Biomedical abstract context without revealing the final label.

<|answer|>
yes
```

For unlabeled examples:

```text
<|question|>
...

<|context|>
...

<|answer|>
```

or:

```text
<|abstract|>
Biomedical abstract text.
```

### Downstream Evaluation

Use label log-probability scoring instead of adding a classifier head:

```text
prompt = question + context + "\n<|answer|>\n"
score(label) = log P(label | prompt)
prediction = argmax(score("yes"), score("no"), score("maybe"))
```

Important implementation detail:

Keep label strings fixed and inspect tokenization for `"yes"`, `"no"`, and `"maybe"`. If labels tokenize differently with leading spaces or newlines, use a single canonical format throughout training and evaluation.

### Experiment Groups

Run all groups under the same hardware and fixed wall-clock budget.

| Group | Runs | Purpose |
| --- | ---: | --- |
| Default | 3 seeds | Establish clean baseline |
| Manual tuning | 5-10 | Realistic human baseline |
| Random search | 20-30 | Required control for agent search |
| Agent autoresearch | 30-50 | Main experimental group |

If time is limited, do:

1. Default: 3
2. Manual: 5
3. Random: 20
4. Agent: 30

This is enough for an MVP manuscript if logs and splits are clean.

### Metrics

Training and efficiency:

- `val_bpb_biomed`
- validation perplexity
- tokens/sec
- training seconds
- total seconds
- parameter count
- memory estimate or MPS allocated memory where available
- crash rate
- best-so-far improvement per experiment
- best-so-far improvement per Mac-hour

PubMedQA downstream:

- accuracy
- macro-F1
- class-wise F1 for yes/no/maybe
- balanced accuracy
- Brier score
- expected calibration error if feasible
- score margin between top and second label

Methodology:

- Spearman correlation between `val_bpb_biomed` and PubMedQA accuracy/macro-F1
- bootstrap confidence intervals
- best-so-far curves for default/manual/random/agent
- accepted vs discarded experiment analysis
- failure categories: OOM, unstable loss, implementation bug, metric mismatch, over-complex change

## Repository Architecture

Keep the original autoresearch pattern: locked data/evaluation files, one editable training file for the agent.

Recommended new files:

```text
prepare_biomed.py
eval_pubmedqa.py
program_biomed.md
analysis_biomed.ipynb
results_biomed.tsv
docs/pubmedqa_autoresearch_feasibility_plan.md
```

Recommended cache:

```text
~/.cache/autoresearch_biomed/
  raw/
    pubmedqa/
  processed/
    train.jsonl
    val.jsonl
    test.jsonl
  tokenizer/
    tokenizer.pkl
    token_bytes.pt
  lm/
    train.bin
    val.bin
  metadata.json
```

### Locked Files

The agent must not edit:

- `prepare_biomed.py`
- `eval_pubmedqa.py`
- dataset files
- tokenizer files
- test labels
- `results_biomed.tsv` except appending experiment rows

The agent may edit:

- `train.py`

Optional later:

- create `train_biomed.py` if preserving the original `train.py` is preferred.

## Codebase Inspirations

Use these as design references, not as large dependencies:

1. karpathy/autoresearch
   - Minimal autonomous experiment loop.
   - Git commit and rollback discipline.

2. miolini/autoresearch-macos
   - MPS/Apple Silicon adaptation.
   - Practical starting point for this machine.

3. karpathy/nanoGPT or nanochat
   - Minimal decoder-only LM training style.
   - Useful when simplifying model code.

4. EleutherAI/lm-evaluation-harness
   - Reference idea for log-likelihood and multiple-choice style evaluation.
   - Do not import the full package unless needed.

5. Hugging Face Transformers examples
   - Reference for causal LM data preprocessing and tokenizer discipline.
   - Avoid making the project depend on Transformers in the MVP unless the scope changes.

6. microsoft/BioGPT
   - Useful reference for biomedical generative LM evaluation style.
   - Do not attempt to compete with BioGPT.

7. pubmedqa/pubmedqa
   - Primary dataset source.

## Implementation Roadmap

### Phase 0: Reproducible Branch Setup

Create a dedicated branch:

```bash
cd /Users/doctorliu/Downloads/autoresearch-macos
git switch main
git switch -c biomed/pubmedqa-harness
```

Create a clean results file:

```text
commit	val_bpb	pubmedqa_acc	pubmedqa_macro_f1	pubmedqa_brier	memory_gb	params_M	tokens_M	status	description
```

### Phase 1: PubMedQA Data Harness

Build `prepare_biomed.py`:

1. Download or load PubMedQA from official source.
2. Normalize fields: question, context, long_answer, final_decision.
3. Create train/val/test JSONL with locked seeds.
4. Serialize training text.
5. Train or reuse a tokenizer.
6. Create tokenized binary files and token-byte lookup for BPB.
7. Write `metadata.json` with data version, date, hash, split counts, and license/source notes.

Deliverable:

```bash
uv run prepare_biomed.py
```

must produce a complete `~/.cache/autoresearch_biomed/`.

### Phase 2: Locked Evaluation

Build `eval_pubmedqa.py`:

1. Load a trained model.
2. Score yes/no/maybe by label log-probability.
3. Output fixed machine-readable metrics.
4. Save per-example predictions for error analysis.

Output:

```text
pubmedqa_acc: 0.000000
pubmedqa_macro_f1: 0.000000
pubmedqa_brier: 0.000000
```

### Phase 3: Training Integration

Adapt training to biomedical cache:

1. Read `AUTORESEARCH_DATA_ROOT`, defaulting to `~/.cache/autoresearch_biomed`.
2. Keep the 5-minute `TIME_BUDGET`.
3. Print original summary plus PubMedQA dev metrics.
4. Preserve MPS stability choices.
5. Keep `prepare_biomed.py` and `eval_pubmedqa.py` immutable during agent experiments.

### Phase 4: Baselines

Run:

1. Default baseline with 3 seeds.
2. Manual tuning with 5-10 pre-registered changes.
3. Random search with 20-30 configurations.

Manual tuning ideas should be written before running:

- smaller depth for faster iteration
- lower embedding LR
- higher/lower matrix LR
- smaller/larger batch size
- tied embeddings
- GeLU or SwiGLU
- dropout 0.0/0.1
- shorter sequence length if allowed by locked protocol

Random search must sample from a pre-defined parameter space, not from hindsight.

### Phase 5: Agent Autoresearch

Write `program_biomed.md`:

Primary metric:

- minimize `val_bpb_biomed`

Secondary metrics:

- PubMedQA dev macro-F1
- PubMedQA dev accuracy
- memory
- simplicity
- crash avoidance

Hard constraints:

- edit only `train.py` or `train_biomed.py`
- do not edit data, splits, tokenizer, evaluator, or tests
- append every run to `results_biomed.tsv`
- reset/discard worse changes
- keep all crash logs

### Phase 6: Analysis and Figures

Build `analysis_biomed.ipynb`:

Figures:

1. Workflow schematic.
2. Best-so-far `val_bpb_biomed` curve by group.
3. Best-so-far PubMedQA macro-F1 curve by group.
4. Scatter: `val_bpb_biomed` vs PubMedQA macro-F1.
5. Run outcome composition: keep/discard/crash.
6. Error analysis table for representative PubMedQA failures.

Statistics:

- bootstrap confidence intervals for accuracy and macro-F1
- Spearman correlation with confidence interval
- paired or approximate randomization test where appropriate
- report all seeds and failed runs

## Three-Month Timeline

### Weeks 1-2

- Implement `prepare_biomed.py`.
- Implement fixed PubMedQA splits.
- Implement tokenizer and binary cache.
- Confirm baseline training runs on MPS.

### Weeks 3-4

- Implement `eval_pubmedqa.py`.
- Validate label scoring manually on 20 examples.
- Run default 3-seed baseline.
- Add TF-IDF logistic regression baseline if time permits.

### Weeks 5-6

- Run manual tuning and random search.
- Freeze random search space before execution.
- Start collecting `results_biomed.tsv`.

### Weeks 7-8

- Run agent autoresearch 30-50 experiments.
- Keep all logs and commits.
- Categorize crashes and discarded changes.

### Weeks 9-10

- Final locked test evaluation.
- Correlation analysis between BPB and downstream metrics.
- Error analysis.

### Weeks 11-12

- Draft manuscript.
- Prepare reproducibility appendix.
- Decide first target journal.

## Expected Results

Best-case:

- agent improves `val_bpb_biomed` faster than random search
- PubMedQA macro-F1 improves modestly
- BPB correlates moderately with downstream performance
- paper argues for low-resource autonomous biomedical ML experimentation

Mixed but publishable:

- agent improves BPB but not PubMedQA
- paper argues that LM loss is an incomplete proxy for biomedical evidence QA
- failure-mode analysis becomes central

Weak:

- agent does not beat random search and downstream scores are unstable
- salvage as a technical note or internal pilot, then add SciFact/Evidence Inference or improve protocol

## Risk Controls

### Data Leakage

- split by PMID where possible
- never train on test labels
- do not allow agent to edit evaluator or data preparation
- record data hashes

### Metric Gaming

- commit selection based on validation only
- final test evaluated once after search
- evaluator kept locked

### Tiny Model Underperformance

- frame as low-resource methodology
- include majority and TF-IDF baselines
- use BioBERT/PubMedBERT only as reference upper bounds, not direct competitors

### MPS Instability

- record hardware and software versions
- use fixed seeds
- log crashes
- keep models small enough for stable overnight runs

### Reviewer Concern: "This Is Just Hyperparameter Tuning"

Response by design:

- include random search baseline
- include failure-mode taxonomy
- analyze proxy metric vs downstream biomedical task
- emphasize reproducible, audited autonomous experimentation

## Sources and Reference Repositories

Primary datasets and papers:

- PubMedQA homepage: https://pubmedqa.github.io/
- PubMedQA ACL Anthology paper: https://aclanthology.org/D19-1259/
- PubMedQA GitHub: https://github.com/pubmedqa/pubmedqa
- SciFact ACL Anthology paper: https://aclanthology.org/2020.emnlp-main.609/
- SciFact GitHub: https://github.com/allenai/scifact
- Evidence Inference GitHub: https://github.com/jayded/evidence-inference
- PMC Open Access subset: https://pmc.ncbi.nlm.nih.gov/tools/openftlist/

Biomedical language-model references:

- BioBERT paper: https://academic.oup.com/bioinformatics/article/36/4/1234/5566506
- SciBERT paper: https://aclanthology.org/D19-1371/
- PubMedBERT paper: https://arxiv.org/abs/2007.15779
- PubMedBERT Microsoft Research page: https://www.microsoft.com/en-us/research/publication/domain-specific-language-model-pretraining-for-biomedical-natural-language-processing/
- BioGPT GitHub: https://github.com/microsoft/BioGPT

Autonomous ML and evaluation references:

- autoresearch: https://github.com/karpathy/autoresearch
- autoresearch-macos: https://github.com/miolini/autoresearch-macos
- MLAgentBench: https://arxiv.org/abs/2310.03302
- MLE-bench: https://arxiv.org/abs/2410.07095
- The AI Scientist: https://arxiv.org/abs/2408.06292
- lm-evaluation-harness: https://github.com/EleutherAI/lm-evaluation-harness
- Hugging Face causal LM example: https://github.com/huggingface/transformers/tree/main/examples/pytorch/language-modeling

## Immediate Next Action

The next concrete engineering task is:

1. create `prepare_biomed.py`
2. create locked PubMedQA JSONL splits
3. create `eval_pubmedqa.py`
4. run one default 5-minute biomedical baseline

Only after the baseline and evaluator are trustworthy should agent autoresearch begin.
