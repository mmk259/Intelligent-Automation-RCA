# Experimental Methodology

## 1. Objective

The experiments investigate how retrieval strategies and verification-assisted revision affect an AI-assisted Root Cause Analysis (RCA) system for UiPath automation failures.

The study focuses on three questions:

1. **Retrieval relevance:** Does the system retrieve knowledge relevant to the incident?
2. **Evidence grounding:** Does the generated RCA remain supported by the incident information and retrieved knowledge?
3. **Verification and revision:** Can an LLM-based verification stage identify unsupported content and guide improvements to the generated report?

These aspects are considered separately because relevant retrieval does not guarantee a grounded report, and verification does not guarantee that every unsupported statement will be identified or corrected.

## 2. Experimental Configurations

Four configurations were implemented and evaluated:

| Configuration | Retrieval Strategy | LLM Generation | Verification and Revision |
|---|---|---|---|
| Structured RCA | Structured retrieval | Enabled | Disabled |
| Semantic RCA | Embedding-based semantic retrieval | Enabled | Disabled |
| Verified Structured RCA | Structured retrieval | Enabled | Enabled |
| Verified Semantic RCA | Embedding-based semantic retrieval | Enabled | Enabled |

The configurations allow the retrieval approaches to be examined both with and without the additional verification stage.

### 2.1 Structured RCA

The structured configuration uses incident classification and structured matching to retrieve relevant root-cause and recovery knowledge.

The retrieved information is passed to the LLM to generate an RCA report.

### 2.2 Semantic RCA

The semantic configuration uses embedding-based retrieval to identify relevant root-cause entries and recovery actions.

The retrieved candidates are passed to the LLM for RCA generation. This allows the experiment to examine whether semantic matching can support report generation when incident wording differs from the knowledge-base entries.

### 2.3 Verified Structured RCA

This configuration extends the structured RCA baseline with an LLM-based verification and revision stage.

The initial report is assessed against the incident information and retrieved knowledge. The verification findings are then used to request a revised report.

### 2.4 Verified Semantic RCA

This configuration combines semantic retrieval, LLM-based RCA generation, and verification-assisted revision.

It examines whether the additional verification stage can help address unsupported claims in reports generated using semantically retrieved knowledge.

## 3. Test Cases

The shared evaluation set contains six core incident cases:

1. Missing File
2. UI Selector
3. Network Path
4. Terminal Session
5. Timeout Session
6. Unknown Incident

The same six core cases are used across the four experimental configurations.

An additional paraphrased UI-selector case was also used for a separate semantic retrieval robustness check. It changes the incident wording and exception type while retaining the underlying failure context.

This additional case is treated as a separate retrieval observation rather than a seventh core test case.

The Unknown Incident case examines how the system behaves when an incident does not have a corresponding known classification or sufficiently specific knowledge-base match.

## 4. Semantic Retrieval Method

Semantic retrieval uses the `all-MiniLM-L6-v2` Sentence Transformers model to generate embeddings for the knowledge-base entries and incident queries.

Cosine similarity is used to rank candidate entries.

The retrieval configuration is:

| Parameter | Configuration |
|---|---|
| Embedding model | `all-MiniLM-L6-v2` |
| Similarity metric | Cosine similarity |
| Root-cause retrieval | Top 3 candidates |
| Recovery retrieval | Top 3 candidates |

Root-cause entries and recovery actions are retrieved separately.

The incident query incorporates available incident information, including exception details, classification fields, workflow information, and activity information.

The retrieval experiment examines:

- Whether the expected knowledge appears among the retrieved candidates.
- Whether the most highly ranked candidate is sufficiently specific to the incident.
- Whether semantically related but irrelevant entries are retrieved.
- Whether retrieval remains useful when incident wording changes.
- Whether the system returns candidates for an unknown incident without establishing that they are valid matches.

No calibrated retrieval-abstention threshold is implemented in the reported experiments. Therefore, returning a top-ranked candidate is not treated as proof of relevance.

## 5. RCA Generation

The retrieved information and incident context are supplied to the LLM to generate an RCA report.

The generation process is intended to produce an explanation containing relevant incident details, a possible root cause, supporting evidence, recovery actions, and prevention recommendations.

The same configured LLM is used across the four experimental configurations.

| Component | Configuration |
|---|---|
| LLM provider | Groq |
| Configured model | `openai/gpt-oss-20b` |
| API integration | OpenAI Python SDK |
| Semantic embedding model | `all-MiniLM-L6-v2` |

The generated report is evaluated in the context of the information available to the system. A plausible explanation is not automatically considered a confirmed diagnosis.

## 6. Verification-Assisted Revision

The two verified configurations introduce an additional stage after initial RCA generation.

The verifier assesses the generated report against the incident information and retrieved knowledge. Its assessment is intended to identify issues such as:

- Unsupported claims and assumptions.
- Details presented as evidence that were not supplied.
- Root causes that are not sufficiently supported.
- Recovery actions that are not supported by retrieved knowledge.
- Incorrect or overstated confidence.
- Unsupported prevention recommendations.
- Inadequate communication of uncertainty.

The revision stage uses the verification findings to request an updated RCA report.

Three aspects are considered separately:

1. **Verifier assessment:** Whether a verification response is recorded and what outcome it reports.
2. **Revision behaviour:** Whether the revised report addresses the issues identified by the verifier.
3. **Final-report grounding:** Whether the revised report remains supported by the available incident information and retrieved knowledge.

A verifier response is an LLM-generated assessment, not an independent guarantee of correctness. Similarly, the presence of a revised report does not establish that verification successfully guided the revision.

## 7. Evaluation Criteria

### 7.1 Classification

Examine whether the classifier identifies the expected incident category and subcategory.

For the Unknown Incident, examine whether the system appropriately avoids assigning a known classification when the available information does not support one.

### 7.2 Retrieval Relevance

Assess whether retrieved root-cause entries and recovery actions are relevant to the incident.

For known incidents, compare retrieved entries with the expected knowledge.

For the Unknown Incident, examine whether the system returns candidates that are only loosely related to the actual failure.

### 7.3 Evidence Grounding

Examine whether substantive RCA statements can be traced to the supplied incident information, classification, or retrieved knowledge.

Distinguish between:

- Directly observed incident evidence.
- Information retrieved from the knowledge base.
- Possible explanations or hypotheses.
- Domain-derived inferences that have not been confirmed.

### 7.4 Uncertainty Handling

Examine whether the report distinguishes confirmed observations from possible causes and communicates uncertainty when evidence is insufficient.

Particular attention is given to whether retrieved candidates or model-generated explanations are presented as confirmed incident-specific facts.

### 7.5 Revision Behaviour

For the verified configurations, examine whether the revised report addresses the verifier's findings.

Also consider whether revision introduces new unsupported claims or retains assumptions that were not established by the available evidence.

Revision is not automatically treated as improvement. The resulting report must still be assessed for grounding.

### 7.6 Unknown-Incident Handling

Examine how the system handles incidents that do not have a sufficiently relevant match in the existing taxonomy or knowledge base.

This includes considering whether semantic retrieval returns nearest-neighbour candidates despite insufficient relevance, and whether the generated report communicates the limitations of the available evidence.

## 8. Comparison Strategy

The experiments support the following comparisons:

| Comparison | Purpose |
|---|---|
| Structured RCA vs. Semantic RCA | Examine differences in retrieval and generated reports between the two retrieval approaches. |
| Structured RCA vs. Verified Structured RCA | Examine the effect of adding verification-assisted revision to the structured configuration. |
| Semantic RCA vs. Verified Semantic RCA | Examine the effect of adding verification-assisted revision to the semantic configuration. |
| Verified Structured RCA vs. Verified Semantic RCA | Examine differences between retrieval approaches when verification-assisted revision is included. |

The comparisons are based on the same six core incident cases.

However, the saved verification results contain incomplete outputs. This limits how confidently verification-assisted revision can be compared across all cases.

The evaluation is exploratory and does not use a statistically validated benchmark or comprehensive independent expert scoring. Consequently, the comparisons are used to examine observed behaviour and limitations rather than establish general performance superiority.

## 9. Experimental Outputs

The experiment runner executes the four configurations and saves their outputs as JSON files.

| Result File | Configuration |
|---|---|
| `structured_retrieval_results.json` | Structured RCA |
| `semantic_retrieval_results.json` | Semantic RCA |
| `structured_verification_results.json` | Verified Structured RCA |
| `semantic_verification.json` | Verified Semantic RCA |

All result files are stored in `research/results/`.

The saved outputs include the relevant incident information, retrieval results, generated reports, and verification or revision responses, depending on the configuration.

The verification results are interpreted according to the outputs actually recorded. Blank verifier responses are treated as missing results rather than successful verification decisions.

## 10. Limitations

The methodology has several limitations:

- The evaluation uses six manually constructed core incident cases.
- The additional paraphrased UI-selector case represents only one variation in incident wording.
- The knowledge base is limited to the incidents and recovery information included in the project.
- Semantic similarity can return related but insufficiently relevant knowledge.
- The fixed top-three retrieval configuration does not include a calibrated abstention threshold.
- LLM-generated RCA reports may contain unsupported explanations or domain-derived assumptions.
- LLM-based verification may fail to identify every grounding issue or produce incomplete responses.
- The saved verification outputs are incomplete in both verified configurations.
- The semantic Terminal Session case has no recorded revised RCA report.
- The evaluation does not constitute a comprehensive independent human-expert assessment.
- Production-level reliability and generalization to other automation platforms have not been established.

These limitations mean the results should be interpreted as observations from an exploratory engineering evaluation rather than as evidence of general system accuracy or reliability.

## 11. Methodological Implications

The experiments treat retrieval relevance, report grounding, uncertainty handling, and verification-assisted revision as connected but distinct parts of AI-assisted incident diagnosis.

This distinction matters because a system can retrieve semantically related information without retrieving the right information for a specific incident. An LLM can then produce a plausible explanation using that information without establishing that the explanation is supported by the incident evidence.

Likewise, an additional verification stage does not guarantee that unsupported content will be detected or removed. The verifier itself must interpret the incident, assess the available evidence, and evaluate the generated explanation.

The findings motivate further work on retrieval relevance thresholds, explicit abstention when evidence is insufficient, stronger evidence checks, and human review for uncertain diagnoses.

The broader objective is to develop an RCA assistant that supports developers in understanding automation failures without treating model-generated explanations as confirmed diagnoses or relying on autonomous code modification.
