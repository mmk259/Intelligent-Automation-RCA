# Evaluation

## 1. Evaluation Objective

This evaluation examines an AI-assisted Root Cause Analysis (RCA) system for UiPath automation failures. It focuses on how retrieval methods affect the knowledge supplied to an LLM, and whether verification-assisted revision can help identify and address unsupported content in generated RCA reports.

Four configurations were implemented:

1. **Structured RCA** – structured knowledge retrieval followed by single-pass LLM generation.
2. **Semantic RCA** – embedding-based semantic retrieval followed by single-pass LLM generation.
3. **Verified Structured RCA** – structured retrieval followed by LLM-based verification and revision.
4. **Verified Semantic RCA** – semantic retrieval followed by LLM-based verification and revision.

The experiments use six core incident cases:

- Missing File
- UI Selector
- Network Path
- Terminal Session
- Timeout Session
- Unknown Incident

An additional paraphrased UI-selector case was used for a separate semantic retrieval robustness check. It is not included in the six-case comparison.

This is a small engineering evaluation using manually constructed incidents and knowledge entries. It is not a statistically representative benchmark.

## 2. Experimental Configurations

### 2.1 Structured RCA

The structured baseline uses incident classification and structured retrieval to identify relevant root-cause and recovery-action entries.

The retrieved information is passed to the LLM to generate an RCA report.

**Pipeline:**

```text
Execution Log
      |
      v
Incident Parsing
      |
      v
Structured Classification
      |
      v
Structured Root-Cause Retrieval
      |
      v
Structured Recovery Retrieval
      |
      v
LLM-Based RCA Generation
      |
      v
RCA Report
```

Saved results:

- `research/results/structured_retrieval_results.json`

### 2.2 Semantic RCA

The semantic configuration uses embedding-based retrieval instead of relying solely on structured matching.

The retrieval setup is:

| Parameter | Configuration |
|---|---|
| Embedding model | `all-MiniLM-L6-v2` |
| Similarity metric | Cosine similarity |
| Root-cause retrieval | Top-k = 3 |
| Recovery retrieval | Top-k = 3 |
| RCA generation | Single-pass LLM generation |

The retrieved candidates are passed to the LLM to generate an RCA report.

Semantic retrieval can identify related knowledge even when the wording differs from the knowledge-base entries. However, similarity does not guarantee that a retrieved entry is relevant to the actual incident.

The Unknown Incident case is particularly useful for examining this limitation because semantic retrieval can still return its nearest candidates even when structured classification does not identify a known incident.

Saved results:

- `research/results/semantic_retrieval_results.json`

### 2.3 Verified Structured RCA

This configuration adds a verification and revision stage to the structured baseline.

After the initial RCA report is generated, the verifier assesses its claims against the incident information, classification, and retrieved knowledge. The revision stage is then prompted to address the verifier's findings.

**Pipeline:**

```text
Execution Log
      |
      v
Parsing and Classification
      |
      v
Structured Retrieval
      |
      v
Initial RCA Generation
      |
      v
LLM-Based Verification
      |
      v
Revision Based on Verification
      |
      v
Revised RCA Report
```

The verification process is intended to examine issues such as:

- Claims not supported by the incident information
- Invented or incorrectly interpreted evidence
- Root-cause statements presented with more certainty than the evidence allows
- Recovery actions that are not supported by retrieved knowledge
- Unsupported prevention recommendations
- Inadequate handling of uncertainty

The verifier can return `NEEDS_REVISION` when it identifies issues under its implemented criteria.

The saved results are located at:

- `research/results/structured_verification_results.json`

### 2.4 Verified Semantic RCA

The verified semantic configuration combines semantic retrieval with the same verification-assisted revision approach.

**Pipeline:**

```text
Execution Log
      |
      v
Parsing and Classification
      |
      v
Semantic Retrieval
      |
      v
Initial RCA Generation
      |
      v
LLM-Based Verification
      |
      v
Revision Based on Verification
      |
      v
Revised RCA Report
```

This configuration examines whether verification can help address unsupported claims when the initial report is based on embedding-retrieved knowledge.

The saved results are located at:

- `research/results/semantic_verification.json`

## 3. Model and Implementation

The LLM integration uses the OpenAI Python SDK with the Groq API endpoint.

| Component | Configuration |
|---|---|
| LLM provider | Groq |
| Configured model | `openai/gpt-oss-20b` |
| API integration | OpenAI Python SDK |
| Semantic embedding model | `all-MiniLM-L6-v2` |
| Semantic similarity | Cosine similarity |
| Semantic retrieval limit | Top 3 candidates per retrieval type |

The same configured LLM is used for RCA generation, verification, and revision.

## 4. Retrieval Comparison

The structured and semantic retrieval configurations were compared using the five known incident cases. The Unknown Incident was considered separately because it does not have a corresponding known classification.

The observed retrieval comparison was:

| Incident | Structured retrieval | Semantic retrieval |
|---|---|---|
| Missing File | Expected knowledge ranked first | Expected knowledge ranked first |
| UI Selector | Expected knowledge ranked first | Selector-specific knowledge was not ranked first |
| Network Path | Expected knowledge ranked first | Expected knowledge ranked first |
| Terminal Session | Expected knowledge ranked first | Expected knowledge ranked first |
| Timeout Session | Expected knowledge ranked first | Expected knowledge ranked first |

For these manually selected cases, semantic retrieval ranked the expected root-cause and recovery knowledge first in four of the five known incidents.

The UI-selector case exposed a weakness: semantically related UI, application, or configuration entries could rank above the more specific selector-related knowledge.

The Unknown Incident also highlighted the limitations of unrestricted top-k retrieval. The semantic retriever returned candidates even though the incident did not have a known classification. These candidates were not necessarily relevant enough to support a reliable diagnosis.

These observations are specific to the current knowledge base and test cases. They should not be interpreted as general retrieval accuracy measurements.

## 5. Paraphrase Robustness

An additional UI-selector incident was tested with changed wording and a different exception type while retaining the same underlying failure context.

Structured classification did not identify a matching incident:

- Incident ID: None
- Category: None
- Confidence: 0

Semantic retrieval nevertheless returned UI-, application-, and configuration-related candidates.

However, the retrieved entries did not provide sufficiently specific selector-related root causes and recovery actions for a reliable diagnosis.

This suggests that semantic retrieval can identify related knowledge despite differences in wording, but broader matching does not necessarily provide the specificity required for accurate diagnosis.

The result is treated as a separate robustness observation, not as a successful diagnosis.

## 6. Verification Results

The saved verification files were examined to distinguish recorded verifier responses from missing outputs.

### 6.1 Structured Verification

| Incident | Verifier response | Recorded outcome | Revised RCA |
|---|---|---|---|
| Missing File | Empty | No recorded outcome | Present |
| UI Selector | Empty | No recorded outcome | Present |
| Network Path | Present | `NEEDS_REVISION` | Present |
| Terminal Session | Present | `NEEDS_REVISION` | Present |
| Timeout Session | Empty | No recorded outcome | Present |
| Unknown Incident | Present | `NEEDS_REVISION` | Present |

Three of the six structured cases contain non-empty verifier responses. All three recorded outcomes are `NEEDS_REVISION`.

The other three cases have blank verifier responses. Although revised RCA reports are present for these cases, the saved results do not establish that the revisions were guided by usable verifier feedback.

### 6.2 Semantic Verification

| Incident | Verifier response | Recorded outcome | Revised RCA |
|---|---|---|---|
| Missing File | Present | `NEEDS_REVISION` | Present |
| UI Selector | Empty | No recorded outcome | Present |
| Network Path | Present | `NEEDS_REVISION` | Present |
| Terminal Session | Present | `NEEDS_REVISION` | Empty |
| Timeout Session | Empty | No recorded outcome | Present |
| Unknown Incident | Empty | No recorded outcome | Present |

Three of the six semantic cases contain non-empty verifier responses. All three recorded outcomes are `NEEDS_REVISION`.

The remaining three cases have blank verifier responses. In addition, the Terminal Session case has no saved revised RCA report.

### 6.3 Overall Verification Summary

| Measure | Structured verification | Semantic verification |
|---|---:|---:|
| Total cases | 6 | 6 |
| Non-empty verifier responses | 3 | 3 |
| Blank verifier responses | 3 | 3 |
| Recorded `NEEDS_REVISION` outcomes | 3 | 3 |
| Recorded `PASS` outcomes | 0 | 0 |
| Revised RCA reports present | 6 | 5 |

The verification outputs are incomplete in both configurations. Empty verifier responses are treated as missing results rather than successful verification decisions.

The presence of a revised report does not, by itself, demonstrate that verification successfully identified or corrected the issues in the initial report. This distinction is particularly important for cases where the verifier response is blank.

## 7. Interpretation and Limitations

### 7.1 Retrieval Quality and Report Quality Are Different

The experiments demonstrate why retrieval relevance needs to be evaluated separately from the quality of the generated RCA report.

Semantic retrieval can return candidates based on similarity even when those candidates are only loosely related to the incident. An LLM may then use the retrieved information to construct a plausible explanation, but plausibility does not establish that the explanation is supported by the incident evidence.

The Unknown Incident illustrates this concern: returning candidates is not the same as establishing a reliable match.

### 7.2 Verification Does Not Guarantee Complete Grounding

The verification approach is intended to assess whether generated RCA content is supported by the available evidence. However, an LLM verifier must interpret the incident, understand the retrieved knowledge, and assess the claims in the generated report.

This process is not guaranteed to produce a complete or conclusive assessment in every case. Some saved verifier responses are blank, and the available results do not establish why those outputs were missing.

Even when a verifier returns `NEEDS_REVISION`, the revision stage may retain unsupported inferences or introduce additional domain-derived explanations. A verification decision therefore cannot be treated as proof that the revised report is fully grounded.

### 7.3 Incomplete Experimental Outputs

The verification experiment has important limitations:

- Three verifier responses are blank in each verification result file.
- The semantic Terminal Session case has an empty revised RCA.
- Revised reports exist for cases with blank verifier responses, but their presence does not establish successful verification-assisted revision.
- There are no recorded `PASS` outcomes in the saved verification files.
- The small, manually constructed test set limits the conclusions that can be drawn.
- The experiments do not include an independent expert assessment of every generated and revised report.

These limitations prevent a complete comparison of verification effectiveness across all six cases.

## 8. Findings

The experiments support several practical observations:

1. **Structured retrieval provides predictable matching for the predefined incident taxonomy.** Its usefulness depends on the incident being represented adequately in the classification rules and knowledge base.

2. **Semantic retrieval broadens matching beyond exact wording.** It can retrieve relevant knowledge for differently worded incidents, but similarity alone does not ensure that the retrieved candidates are sufficiently specific.

3. **Unknown incidents require explicit handling.** A nearest-neighbour retriever can return candidates even when no suitable match exists. Retrieval thresholds and an abstention mechanism would help address this limitation.

4. **LLM-based verification has practical limitations.** The saved outputs contain missing verifier responses, and the available results do not demonstrate complete verification across the test cases.

5. **Revision is not equivalent to guaranteed correction.** A revised report may still contain inferences that are not directly established by the available evidence.

Overall, the experiments suggest that dependable AI-assisted RCA requires more than connecting an LLM to a retrieval pipeline. Retrieval relevance, evidence grounding, uncertainty handling, verification, and the limitations of model-generated assessments all need to be considered during system design.

## 9. Future Evaluation

Further work could strengthen the evaluation by:

- Re-running incomplete verification cases and recording the complete outputs.
- Introducing retrieval relevance thresholds and an explicit abstention mechanism.
- Increasing the number and diversity of incident cases.
- Comparing generated reports against independent expert assessments.
- Checking whether revised reports remove unsupported claims without introducing new ones.
- Repeating experiments to examine consistency across model runs.
- Evaluating the system on logs from additional automation scenarios.

These steps would provide a stronger basis for assessing the reliability of AI-assisted incident diagnosis.
