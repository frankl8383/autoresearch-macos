| Claim boundary | Verdict | Manuscript-safe wording | Avoid |
| --- | --- | --- | --- |
| Agent auxiliary produced a reproducible class-behavior shift relative to the BPB-selected random primary control. | allowed | Describe this as no-class recovery or class-behavior shift, not as better biomedical reasoning. | The agent learned a better biomedical QA model. |
| Agent auxiliary generally outperformed random or manual search. | forbidden | Say the macro-F1 advantage over the strongest random/manual controls was small and uncertain. | Agent outperformed random search. |
| Agent auxiliary improved probabilistic reliability or calibration. | forbidden | Say the macro-F1 gain came with worse Brier/ECE calibration diagnostics. | Agent auxiliary is better calibrated. |
| Lower language-model validation BPB is a sufficient proxy for PubMedQA downstream behavior. | forbidden | Call BPB an incomplete proxy, especially for macro-F1 and minority-class behavior. | BPB predicts biomedical QA ability. |
| Higher PubMedQA macro-F1 proves abstract-grounded biomedical reasoning. | forbidden | Say PubMedQA behavior requires partial-input and shuffled-context audits. | The model reads abstracts in a clinically meaningful way. |
| The selected 24 cases support an illustrative manual error analysis. | conditional | Call it an author-adjudicated or single-reviewer illustrative audit unless a second human reviewer is added. | Expert consensus error analysis. |
| SciFact externally validates the autoresearch-trained small causal LM. | forbidden | Call SciFact an external stress test for reference evidence classification behavior. | SciFact proves the agent strategy generalizes. |
| The system is clinically useful or ready for decision support. | forbidden | State that this is a biomedical literature QA audit, not clinical decision support. | Clinically useful model. |
| The opened PubMedQA test split provides blind held-out confirmation. | forbidden | Call PubMedQA test a post-freeze confirmatory audit split, not an untouched blind test. | Held-out blind PubMedQA test confirmation. |
| The agent search was blind and independent of earlier manual or random-search results. | forbidden | Say the agent generated a hypothesis after earlier manual/random exploration. | Blind independent agent-search benchmark. |
