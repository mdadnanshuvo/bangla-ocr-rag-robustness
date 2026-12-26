# Research Novelty Gap and Research Question Freeze

**Project:** Bangla OCR Robustness and Evidence-Grounded RAG  
**Date:** 26 December 2026  
**Status:** Research direction and questions provisionally frozen; subject to pilot feasibility checks.

---

## 1. Working research title

**Script-Aware OCR Error Effects on Bangla Document Retrieval and Evidence Grounding: A Controlled Study of Character and Reading-Order Distortions**

This title reflects the intended contribution more accurately than the original title. It emphasises three elements:

1. Bengali-script-aware OCR error evaluation.
2. Controlled investigation of character and structural distortions.
3. Retrieval and evidence-grounding reliability in document-based QA.

The title is provisional until the pilot confirms that the required reference annotations can be produced reliably.

## 2. Research background and problem statement

OCR is frequently used to convert scanned documents into machine-readable text. However, OCR output can contain character-recognition errors, incorrect word segmentation, missing text, and structural distortions such as disrupted reading order.

These errors can affect more than text quality. In a retrieval-augmented generation (RAG) system, OCR errors may change which passages are retrieved, which evidence is selected, and whether the final answer is supported by the source document.

This problem is particularly relevant to Bengali documents. Bengali script contains combining vowel signs, conjunct consonants and other orthographic features that make character-level evaluation more complicated than simple Unicode code-point comparison.

Existing research has examined OCR-related RAG degradation, structural noise, Bengali OCR, and Bengali retrieval. However, there remains a research opportunity to investigate how Bengali-specific OCR error patterns relate to retrieval quality, evidence selection and answer reliability within a controlled document-QA evaluation.

**Central problem:** A conventional OCR error score may not adequately describe how different error patterns affect retrieval and evidence-grounded question answering in Bengali documents.

## 3. Related-work and novelty-gap matrix

| Study | Main contribution | Overlap with this project | Remaining opportunity |
|---|---|---|---|
| Zhang et al. (2025), OHRBench | Evaluates OCR-induced semantic and formatting noise in document RAG across Chinese and English documents. | Strong overlap in OCR noise, retrieval and answer evaluation. | Bengali-specific orthographic analysis and evidence-grounding evaluation. |
| Gao et al. (2026), StruNRAG | Studies structural OCR noise, including line and paragraph interleaving; also examines character and structural noise interactions. | Direct overlap in structural noise and combined corruption. | More detailed Bengali-specific error analysis and evaluation of evidence reliability. |
| Reza et al. (2026), Beyond Chunking | Investigates Bengali retrieval and field structure in RAG, including OCR-heavy educational material. | Direct overlap in Bengali document retrieval and structure-aware RAG. | Controlled OCR corruption experiments and the relationship between OCR error patterns and answer correctness. |
| Ghosh et al. (2016) | Studies information retrieval on OCRed Bangla, Hindi and English text without clean-text ground truth. | Establishes that Bangla OCR retrieval is not a new research topic. | Modern RAG, evidence selection and answer-grounding evaluation. |
| BHRE-RAG (2025) | Introduces a Bangla comprehension-based QA benchmark and retrieval-augmented framework. | Overlap in Bangla QA and RAG. | OCR-specific degradation and evidence reliability. |
| BanglaWild (2026) | Introduces a Bengali scene-text OCR benchmark with transcriptions and error analysis. | Overlap in Bengali OCR evaluation and error categorisation. | Document-level OCR errors and downstream retrieval and QA effects. |

### Interpretation

The literature does not support claiming that this project is the first to:

- Investigate OCR noise in RAG.
- Study structural OCR noise.
- Combine character-level and structural noise.
- Evaluate OCR-related retrieval in Bangla.
- Analyse Bengali OCR errors.

The more defensible research opportunity is the **systematic connection between Bengali-specific OCR error characteristics, retrieval degradation, evidence selection and answer reliability**.

This is a candidate research gap, not yet a proven first-ever contribution. A broader literature search and comparison against the full papers will be necessary before making a strong novelty claim.

## 4. Frozen research questions

The following four research questions are the working questions for the project.

### RQ1 — Bengali character-level OCR errors

**How do Bengali-specific character recognition errors affect lexical and dense retrieval performance, and how well do CER, WER and grapheme-cluster error rate (GER) predict retrieval degradation?**

Focus:
- Character substitutions and deletions.
- Vowel-sign and conjunct-related recognition errors.
- Word splitting and merging.
- Code-point CER versus grapheme-cluster error rate.
- BM25 and dense retrieval performance.

### RQ2 — Structural OCR errors

**How do structural OCR errors, particularly reading-order disruption and paragraph interleaving, affect retrieval and evidence selection in Bangla document-based question answering?**

Focus:
- Reading-order disruption.
- Paragraph interleaving.
- Incorrect text-region ordering.
- Paragraph and passage integrity.
- Retrieval and evidence-selection performance.

### RQ3 — Interaction between character and structural errors

**Do character-level and structural OCR errors interact, and does their combined impact differ from the effects of individual error types at comparable corruption levels?**

Focus:
- Character-only corruption.
- Structural-only corruption.
- Combined character and structural corruption.
- Interaction effects.
- Comparison at controlled corruption severity levels.

### RQ4 — Propagation into answer reliability

**How do OCR-induced retrieval and evidence-selection errors propagate into answer correctness and evidence-supported answering?**

Focus:
- Answer exact match and F1.
- Evidence precision and recall.
- Evidence coverage.
- Whether the retrieved evidence actually supports the answer.
- Whether the system produces unsupported answers when relevant evidence is corrupted or unavailable.

## 5. Experimental design

The core experiment will compare five document-text conditions.

| Condition | Description |
|---|---|
| E0 — Clean reference | Manually verified Bengali reference transcription. |
| E1 — Character corruption | Controlled character-level OCR-like corruption. |
| E2 — Structural corruption | Controlled reading-order and paragraph-structure corruption. |
| E3 — Combined corruption | Character and structural corruption applied together. |
| E4 — Actual OCR | Text generated by the selected OCR engine from the original document image. |

Where feasible, corruption severity will be varied across multiple levels. Comparisons between individual and combined corruption conditions should use comparable severity measures wherever possible.

The actual OCR condition is important because synthetic corruption alone cannot fully represent real OCR behaviour.

### Retrieval systems

The primary retrieval comparison will use:

- BM25 for lexical retrieval.
- A suitable Bengali-capable dense retriever.

Reciprocal Rank Fusion (RRF) may be evaluated as a secondary retrieval strategy, rather than making it a central experimental requirement.

### Evaluation metrics

| Evaluation layer | Metrics |
|---|---|
| OCR quality | CER, WER, GER |
| Retrieval | Recall@K, MRR, nDCG |
| Evidence selection | Evidence precision, evidence recall, evidence coverage |
| Answer generation | Exact Match, token-level F1 |
| Evidence-grounded answering | Answer correctness supported by the reference evidence; unsupported-answer rate |

Metric definitions, text normalisation and evaluation procedures must be specified before the main experiment.

## 6. Proposed research hypotheses

These are hypotheses to test, not findings to assume.

**H1:** Bengali OCR errors with similar code-point CER may produce different retrieval degradation depending on their orthographic and linguistic characteristics.

**H2:** Structural OCR errors can reduce retrieval and evidence-selection performance even when the recognised words remain largely unchanged.

**H3:** Combined character and structural corruption may have non-additive effects on retrieval and evidence-grounded QA.

**H4:** Retrieval degradation and evidence-selection errors can reduce answer correctness, and OCR error scores alone may not fully predict this reduction.

## 7. Dataset feasibility and annotation requirements

### Current dataset

The project currently uses the BaDLAD dataset.

The initial audit established:

- 20,365 PNG images.
- 425,101 COCO annotations.
- Paragraph, text-box, image and table region categories.
- 30 manually selected pilot images.
- All 30 selected images passed the image and annotation validation checks.

The existing annotations provide useful document-region and layout information. However, they do not provide verified text transcriptions for calculating OCR accuracy.

Therefore, BaDLAD's existing annotations cannot independently support the complete proposed evaluation.

### Additional annotation required

For the selected experimental documents, we will need:

1. Manually verified Bengali reference transcriptions.
2. Document or paragraph boundaries.
3. Stable document and passage identifiers.
4. A consistent Unicode normalisation protocol.
5. A defined grapheme-cluster segmentation procedure.
6. QA questions and reference answers.
7. Evidence spans linking each answer to its source document.

The pilot must establish the practical cost and reliability of producing these annotations before we decide the final dataset size.

### Dataset licensing

The existing dataset documentation and distribution page have presented different licensing information. The original COCO metadata indicates CC0, while the distribution page has separately displayed CC BY-SA 4.0.

We must establish which licence applies to the actual source files and which terms govern redistribution before releasing any dataset, transcriptions or derived annotations.

Until that is resolved, the project should avoid redistributing original document images or assuming that all derived materials can be released under CC0.

## 8. Defensible contribution claims

Subject to experimental validation, the paper may aim to contribute:

1. **Bengali-script-aware OCR evaluation:** A comparison of code-point CER, WER and grapheme-cluster error rate in relation to retrieval performance.
2. **Controlled error analysis:** An experimental comparison of character-level, structural and combined OCR corruption.
3. **Evidence-grounding evaluation:** An investigation of how OCR-induced retrieval changes affect evidence selection and answer reliability.
4. **Empirical findings:** Evidence about whether conventional OCR error metrics adequately predict downstream RAG performance in Bengali documents.

These claims must be supported by the final experiments. We should not describe the proposed contributions as established findings before the experiments are complete.

## 9. Scope boundaries

To keep the project achievable and scientifically focused:

- Bengali document-based QA will remain the central task.
- BM25 and one suitable dense retriever will form the primary retrieval comparison.
- RRF will remain secondary.
- We will not attempt to develop a new OCR engine.
- We will not claim that every Bengali orthographic error category is covered.
- We will not treat Tesseract confidence as OCR accuracy.
- We will not use synthetic corruption as a substitute for real OCR evaluation.
- We will not claim that citation presence alone proves answer correctness.
- We will not scale the dataset before the pilot establishes annotation feasibility.

## 10. Immediate execution plan

The next phase should proceed in this order:

1. Verify that the existing OCR pilot output is correctly encoded in UTF-8.
2. Inspect the pilot image and OCR output.
3. Preserve the raw OCR output as an immutable experimental artifact.
4. Produce a manually verified reference transcription for the pilot page.
5. Define and test normalisation, CER, WER and GER calculations.
6. Evaluate whether the document can support meaningful QA and evidence-span annotation.
7. Run a small retrieval experiment before expanding the dataset.
8. Estimate annotation effort and final dataset size based on actual pilot results.

The existing repository structure, BaDLAD audit work, OCR configuration and Tesseract runner should be preserved. The project will continue from the existing implementation rather than starting again.

## 11. Final research-direction decision

**Working title:** Script-Aware OCR Error Effects on Bangla Document Retrieval and Evidence Grounding: A Controlled Study of Character and Reading-Order Distortions.

**Research questions:** RQ1–RQ4 in Section 4.

**Primary experimental factors:** Character corruption, structural corruption, their interaction and actual OCR output.

**Primary retrieval systems:** BM25 and a Bengali-capable dense retriever.

**Primary research emphasis:** The relationship between Bengali OCR error characteristics, retrieval degradation, evidence reliability and answer correctness.

**Decision:** Freeze this research direction for the pilot phase. Reconsider the scope only if the pilot reveals that the necessary transcription, QA or evidence annotations are infeasible or unreliable.

---

## References for the initial literature review

1. Zhang et al. (2025). *OCR Hinders RAG: Evaluating the Cascading Impact of OCR on Retrieval-Augmented Generation.* OHRBench, ICCV 2025.
2. Gao et al. (2026). *StruNRAG: Evaluation of OCR-Induced Structural Noise on RAG Robustness.* Findings of ACL 2026.
3. Reza et al. (2026). *Beyond Chunking: Node Integrity and Field Structure in Bengali Retrieval-Augmented Agent Memory.* NORA 2026.
4. Ghosh et al. (2016). *Improving Information Retrieval Performance on OCRed Text in the Absence of Clean Text Ground Truth.* Information Processing & Management.
5. *BHRE-RAG: A Benchmark and Retrieval-Augmented Framework for Advancing Comprehension-Based Question Answering in Bangla* (2025).
6. *BanglaWild: An In-the-Wild Bengali Scene Text Recognition Benchmark for OCR and Vision-Language Models* (2026).

**Literature-review note:** This is an initial comparison based on the papers reviewed so far. Verify the complete bibliographic metadata, publication status, methods and limitations from the original papers before submitting the manuscript.
