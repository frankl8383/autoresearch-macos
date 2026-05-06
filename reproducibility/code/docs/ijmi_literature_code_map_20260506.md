# IJMI Literature and Code Map

Date: 2026-05-06

Purpose: align the PubMedQA autoresearch project with medical informatics
review expectations, peer-reviewed literature, and strong open-source code
patterns before drafting an IJMI-style manuscript. This file is a working map,
not a finished reference list.

## Venue Constraints

The International Journal of Medical Informatics emphasizes development, use,
implementation, deployment, and evaluation of ICT in healthcare settings. Its
scope explicitly includes patient safety, data privacy, governance, artificial
intelligence, and decision support, but the journal warns that AI/ML/NLP papers
must provide transparent reproducibility appendices and should avoid being mere
model-performance comparisons. IJMI lists a 300-word abstract, 3000-word main
text limit for original work, up to five figures, up to five tables, and a
required ML checklist appendix for AI/ML/NLP studies. It also supports a
subscription route with no open-access publication fee, while optional gold OA
currently lists an APC of USD 3160.

Implication for this project: the manuscript should be framed as an
informatics governance and claim-safety audit for autonomous biomedical NLP
experimentation, not as a PubMedQA model paper. The Introduction must make the
health-informatics link through evidence-triage workflow safety, transparent
AI experimentation, reproducibility, and claim control.

## Literature Backbone

### Biomedical Evidence QA and Scientific Claim Verification

PubMedQA is the primary task because it asks yes/no/maybe biomedical research
questions using PubMed abstracts, with 1k expert-labeled, 61.2k unlabeled, and
211.3k artificially generated instances. The original paper reports a 55.2%
majority baseline, 68.1% BioBERT multi-phase fine-tuning accuracy, and 78.0%
single-human accuracy, which is useful context for showing that this project is
not a state-of-the-art performance claim.

SciFact is used only as an external reference stress test for scientific
evidence classification. It should not be described as external validation of
the autoresearch-trained small causal LM, because the current SciFact analysis
uses majority, TF-IDF logistic regression, and frozen BiomedBERT reference
baselines rather than a full autoresearch adaptation.

### Domain-Specific Biomedical and Scientific Language Models

BioBERT and PubMedBERT/BiomedBERT motivate including biomedical pretrained
encoder baselines. BioBERT documents the domain-shift problem between general
NLP corpora and biomedical text, while BiomedBERT is pretrained from scratch
using PubMed abstracts and PubMed Central full-text articles. SciBERT provides
the parallel scientific-domain language-model precedent. These models should be
used as reference baselines or upper-context comparators, not compute-matched
competitors.

### Autonomous ML Agents and ML Experimentation Benchmarks

MLAgentBench and MLE-bench show that agentic ML experimentation is now an
active evaluation topic. They also highlight why clear task definitions,
evaluation logic, resource budgets, and fair comparability matter. This project
is much narrower: a medical-informatics case audit of a fixed-budget
biomedical NLP experiment loop. It should not claim to be a general benchmark
of autonomous ML agents.

### Medical AI Transparency and Reporting

MI-CLAIM, TRIPOD+AI, DECIDE-AI, and the IJMI ML checklist all point toward a
common reporting theme: medical AI work needs transparent data, model,
evaluation, reproducibility, and use-context documentation. This project is not
a clinical prediction model and not a live decision-support evaluation, so
TRIPOD+AI and DECIDE-AI should be cited as adjacent reporting context rather
than directly applicable checklists. MI-CLAIM and the IJMI ML checklist are
closer fits for model and experiment reporting transparency.

### AI-Use Disclosure

Elsevier allows AI-assisted tools for manuscript preparation with human
oversight, but requires disclosure. Elsevier also states that AI tools must not
be listed as authors. If AI tools are used in the research process, that use
should be described in Methods, while writing assistance should be declared in
a separate generative-AI declaration section before the references.

## Open-Source Code and Design Patterns

| Source | What It Contributes | How This Project Uses It Safely |
| --- | --- | --- |
| `miolini/autoresearch-macos` | Fixed-budget autoresearch loop, agent edits training code, validation BPB selection | Adapted into a locked biomedical audit harness with stricter data/eval boundaries |
| `karpathy/nanochat` | Minimal small-LM training inspiration | Used only as conceptual training-loop lineage through autoresearch; not a biomedical system |
| `pubmedqa/pubmedqa` | PubMedQA data and task definition | Used as locked evidence-QA case study with test-freeze notice |
| `allenai/scifact` | Scientific claim verification data and reproducible scripts | Used as reference stress-test context only |
| `dmis-lab/biobert` | Biomedical BERT code lineage | Motivates biomedical encoder reference baseline |
| `allenai/scibert` | Scientific-domain BERT model and code | Motivates scientific text domain adaptation context |
| Hugging Face BiomedBERT model card | Practical frozen biomedical encoder source | Used for frozen mean-pooled embedding + logistic regression baseline |
| `openai/mle-bench` | Agent evaluation, resource scaling, benchmark code structure | Inspires explicit evaluation logic, configs, and leaderboard skepticism |
| `snap-stanford/MLAgentBench` | Language-agent ML experimentation evaluation | Inspires separating agent-generated hypotheses from proven improvements |
| scikit-learn text classification example | TF-IDF sparse features + classifier baseline pattern | Used to justify cheap traditional NLP baselines |
| `ChenLiu-1996/figures4papers` | Publication-oriented matplotlib style patterns for scientific figures | Used as a visual-design reference for compact, restrained multi-panel IJMI figures |

## Manuscript-Framing Consequences

The strongest IJMI story is not that the agent trained a better PubMedQA
model. The stronger story is that an autonomous biomedical NLP experiment loop
can generate plausible training hypotheses, but those hypotheses need
claim-safety gates before any biomedical claim is made. In this case, the agent
auxiliary objective shifted predictions away from yes-collapse and improved
macro-F1 relative to the BPB-selected random primary control, but it worsened
accuracy and calibration diagnostics, did not solve the maybe class, and did
not beat TF-IDF or frozen BiomedBERT reference baselines. Lower language-model
validation BPB was an incomplete proxy for downstream class behavior.

## References and URLs

1. IJMI aims and scope. https://www.sciencedirect.com/journal/international-journal-of-medical-informatics/about/aims-and-scope
2. IJMI guide for authors. https://www.sciencedirect.com/journal/international-journal-of-medical-informatics/publish/guide-for-authors
3. IJMI open access options. https://www.sciencedirect.com/journal/international-journal-of-medical-informatics/publish/open-access-options
4. Elsevier generative AI policy. https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals
5. Jin Q, Dhingra B, Liu Z, Cohen W, Lu X. PubMedQA. EMNLP-IJCNLP 2019. https://aclanthology.org/D19-1259/
6. PubMedQA homepage. https://pubmedqa.github.io/
7. Wadden D, Lin S, Lo K, et al. SciFact. EMNLP 2020. https://aclanthology.org/2020.emnlp-main.609/
8. SciFact GitHub. https://github.com/allenai/scifact
9. Lee J, Yoon W, Kim S, et al. BioBERT. Bioinformatics 2020. https://academic.oup.com/bioinformatics/article/36/4/1234/5566506
10. BiomedBERT model card. https://huggingface.co/microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext
11. Beltagy I, Lo K, Cohan A. SciBERT. EMNLP-IJCNLP 2019. https://aclanthology.org/D19-1371/
12. MLAgentBench. https://arxiv.org/abs/2310.03302 and https://github.com/snap-stanford/MLAgentBench
13. MLE-bench. https://arxiv.org/abs/2410.07095 and https://github.com/openai/mle-bench
14. MI-CLAIM. https://www.nature.com/articles/s41591-020-1041-y
15. TRIPOD+AI. https://www.bmj.com/content/385/bmj.q902
16. DECIDE-AI. https://www.nature.com/articles/s41591-022-01772-9
17. Scikit-learn sparse text classification example. https://scikit-learn.org/stable/auto_examples/text/plot_document_classification_20newsgroups.html
18. Autoresearch-macos. https://github.com/miolini/autoresearch-macos
19. Nanochat. https://github.com/karpathy/nanochat
20. Figures4papers. https://github.com/ChenLiu-1996/figures4papers
