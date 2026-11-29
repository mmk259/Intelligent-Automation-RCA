# Research Findings

## 1. Summary

The experiments examined structured retrieval, embedding-based semantic retrieval, and verification-assisted revision in an AI-assisted Root Cause Analysis (RCA) system for UiPath automation failures.

The main finding is that retrieval relevance, report grounding, and verification are related but distinct requirements. A system may retrieve relevant information but generate unsupported explanations, or produce a plausible report using knowledge that is not sufficiently relevant to the incident.

The experiments also highlight practical limitations of LLM-based verification: a verification stage does not guarantee complete assessments or fully grounded revised reports.

## 2. Semantic Retrieval

The semantic retrieval implementation used the `all-MiniLM-L6-v2` embedding model, cosine similarity, and `top_k = 3`.

Across the five known incident cases, the expected root-cause knowledge was ranked first in four cases, and the expected recovery knowledge was ranked first in four cases.

The Missing File, Network Path, Terminal Session, and Timeout cases retrieved the expected knowledge first. The exact UI-selector case retrieved related but less suitable entries.

The additional paraphrased UI-selector case demonstrated partial robustness. Semantic retrieval returned UI- and application-related candidates despite the changed incident wording and exception type. However, the retrieved entries were not sufficiently specific to establish a reliable selector diagnosis.

The Unknown Incident exposed another limitation. Semantic retrieval returned nearest-neighbour candidates even though the incident did not have a known classification or an established relevant match. Similarity ranking alone did not provide a reliable way to determine when the system should abstain.

**Finding:** Semantic retrieval can help match knowledge when incident wording differs from stored entries, but semantically related candidates are not necessarily suitable evidence for a specific diagnosis.

## 3. Verification-Assisted Revision

The saved verification results show incomplete verifier outputs in both configurations.

### 3.1 Structured Verification

Of the six structured verification cases:

- Three contain non-empty verifier responses.
- All three recorded outcomes are `NEEDS_REVISION`.
- Three have blank verifier responses.
- All six have revised RCA reports saved.

The presence of revised reports in cases with blank verifier responses does not establish that those revisions were guided by usable verification feedback.

### 3.2 Semantic Verification

Of the six semantic verification cases:

- Three contain non-empty verifier responses.
- All three recorded outcomes are `NEEDS_REVISION`.
- Three have blank verifier responses.
- Five have revised RCA reports saved.

The Terminal Session case has both a recorded verifier response and an empty revised RCA report.

### 3.3 Interpretation

These results demonstrate that verification-assisted revision did not produce complete recorded outputs across the test cases.

An LLM verifier needs to interpret the incident, understand the retrieved information, and assess whether the generated explanation is supported by the available evidence. This process may not always produce a complete or conclusive assessment.

The available results do not establish why particular verifier responses were blank. Therefore, the missing outputs should be treated as incomplete experimental results rather than successful verification decisions.

Even when a verifier returns `NEEDS_REVISION`, the revised report still requires separate assessment. A revision may address some identified issues while retaining unsupported assumptions or introducing additional explanations that cannot be traced to the available evidence.

**Finding:** LLM-based verification can provide an additional assessment stage, but its outputs are not guaranteed to be complete, and revision does not automatically establish that the final report is fully grounded.

## 4. Retrieval and Verification Are Separate Requirements

The Unknown Incident highlights why retrieval relevance and report verification need to be evaluated independently.

Semantic retrieval can return its nearest candidates even when none is sufficiently relevant to the incident. An LLM may then use those candidates to generate a plausible explanation.

A verifier assessing the generated report must also recognize whether the retrieved information itself is appropriate. Checking the report's claims without adequately assessing retrieval relevance may leave an important source of unsupported reasoning undetected.

The current saved verification results do not establish successful unknown-incident verification. There is no recorded `PASS` outcome in either verification file.

**Finding:** A verification stage should not be treated as a substitute for retrieval-quality checks. The system needs to assess whether the retrieved knowledge is relevant before relying on it to support a diagnosis.

## 5. Combined System Implications

The experiments suggest several practical considerations for AI-assisted RCA:

- Structured retrieval provides predictable matching for incidents represented in the predefined taxonomy.
- Semantic retrieval can accommodate some differences in incident wording but may return weakly relevant candidates.
- Similarity scores do not establish that retrieved knowledge is appropriate for a specific incident.
- LLM-generated reports may turn retrieved information into plausible explanations that are not fully supported by the incident evidence.
- Verification responses may be incomplete or inconclusive.
- A revised report may still contain unsupported statements.
- Unknown incidents require explicit handling when no sufficiently relevant knowledge is available.
- Human review remains important when the evidence does not support a confident diagnosis.

These observations support evaluating retrieval relevance, evidence grounding, uncertainty handling, and revision quality as separate parts of the system.

## 6. Limitations

The findings are based on a small, manually constructed set of six core incident cases. They should be interpreted as exploratory engineering observations rather than general performance measurements.

The main limitations are:

- The knowledge base is relatively small and manually authored.
- The paraphrased UI-selector case is a limited robustness test, not a comprehensive paraphrase evaluation.
- Semantic retrieval uses a fixed top-k value of three without a calibrated similarity threshold or abstention mechanism.
- The verification results contain three blank verifier responses in each configuration.
- The semantic Terminal Session case has no recorded revised RCA report.
- The available results do not establish why the verifier outputs are missing.
- The experiments do not include a comprehensive independent human-expert assessment of every generated and revised report.
- Generalization to other automation platforms has not been demonstrated.
- Production-level reliability has not been established.

These limitations prevent strong claims about overall diagnostic accuracy, verification effectiveness, or autonomous incident resolution.

## 7. Future Research Directions

1. **Evaluate retrieval relevance independently.** Assess whether retrieved root-cause and recovery candidates are appropriate for each incident.
2. **Investigate retrieval abstention.** Explore thresholds or other mechanisms for identifying when retrieved candidates are insufficiently relevant to support a diagnosis.
3. **Strengthen evidence grounding.** Distinguish observed incident details from retrieved knowledge, hypotheses, and unverified inferences.
4. **Improve verification coverage.** Investigate how the verifier can assess both report grounding and the relevance of retrieved knowledge.
5. **Measure revision quality.** Examine which unsupported claims are removed, which are retained, and whether revision introduces new unsupported statements.
6. **Expand the evaluation dataset.** Include more incident categories, ambiguous logs, paraphrases, and previously unseen incidents.
7. **Introduce independent assessment.** Use expert-reviewed annotations and explicit evaluation criteria to assess diagnostic quality and final-report grounding.

## 8. Conclusion

The central finding is that dependable AI-assisted RCA requires more than semantic matching or adding an LLM-based verification step.

A useful system must retrieve relevant knowledge, distinguish observed evidence from hypotheses, communicate uncertainty, and avoid presenting unsupported explanations as confirmed diagnoses.

The experiments show that structured retrieval, semantic retrieval, and verification-assisted revision address different parts of this problem, while also exposing limitations that need further engineering and evaluation.

The objective is not to replace developer judgement with autonomous model-generated conclusions, but to build an assistant that helps developers investigate automation failures while making the boundaries of its evidence and reasoning clear.
