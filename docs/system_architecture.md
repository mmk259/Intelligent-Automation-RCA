# System Architecture

## Project Objective

**Intelligent Automation RCA** is an AI-assisted incident diagnosis prototype designed to analyze UiPath execution logs, classify incidents, retrieve relevant diagnostic knowledge, and generate Root Cause Analysis (RCA) reports.

The current implementation focuses on structured retrieval, semantic retrieval, LLM-based RCA generation, and verification-assisted revision.

The architecture is currently UiPath-specific. Support for other automation platforms is a possible future extension, not an implemented capability.

---

## 1. Implemented Architecture

The system receives UiPath execution logs through a FastAPI application. The parser extracts structured incident information, and the classifier maps the incident to the predefined incident taxonomy where possible.

The API exposes four analysis paths covering structured and semantic retrieval, with and without verification-assisted revision.

### High-Level Workflow

```mermaid
flowchart TD
    A[UiPath Execution Log] --> B[FastAPI Application]
    B --> C[Log Parser]
    C --> D[Incident Classifier]
    D --> E{Processing Path}

    E -->|Structured RCA| F[Structured Retrieval]
    E -->|Semantic RCA| G[Embedding-Based Retrieval]
    E -->|Verified Structured RCA| F
    E -->|Verified Semantic RCA| G

    F --> H[LLM-Based RCA Generation]
    G --> H

    H --> I{Verification Enabled?}
    I -->|No| J[RCA Report]
    I -->|Yes| K[LLM-Based Verification]
    K --> L[Revision Stage]
    L --> M[Revised RCA Report]

    J --> N[API Response]
    M --> N
```

The diagram represents the shared processing stages. The actual endpoint determines whether the generated report is returned directly or passed through verification and revision.

### API Processing Paths

| Configuration | Processing | Purpose |
|---|---|---|
| Structured RCA | Structured retrieval → LLM-based RCA generation | Generate an RCA report using structured knowledge retrieval. |
| Semantic RCA | Semantic retrieval → LLM-based RCA generation | Generate an RCA report using embedding-based knowledge retrieval. |
| Verified Structured RCA | Structured retrieval → RCA generation → verification and revision | Evaluate verification-assisted revision with structured retrieval. |
| Verified Semantic RCA | Semantic retrieval → RCA generation → verification and revision | Evaluate verification-assisted revision with semantic retrieval. |

### API Endpoints

| Endpoint | Responsibility |
|---|---|
| `GET /` | API health check. |
| `POST /analyze` | Structured retrieval followed by RCA generation. |
| `POST /analyze/semantic` | Semantic retrieval followed by RCA generation. |
| `POST /analyze/verified` | Structured retrieval, RCA generation, verification, and revision. |
| `POST /analyze/combined` | Semantic retrieval, RCA generation, verification, and revision. |

The application also exposes interactive API documentation through FastAPI's `/docs` interface when the server is running.

---

## 2. Component Responsibilities

### 2.1 FastAPI Application

The FastAPI application exposes the HTTP endpoints, receives incident-log inputs, invokes the relevant processing pipeline, and returns the resulting analysis.

It acts as the entry point connecting the parsing, classification, retrieval, generation, and verification components.

### 2.2 Automation Log Parser

The parser extracts structured information from UiPath execution logs to provide incident context for downstream processing.

Depending on the information available in the input log, this may include:

- Exception messages
- Workflow and activity information
- Error-related details
- Available execution context

The extracted information depends on the content and format of the supplied log.

### 2.3 Incident Classification Engine

The classifier maps extracted incident information to the predefined incident taxonomy using the implemented classification logic.

Classification depends on the available log information and the coverage of the taxonomy. Unrecognized or ambiguous incidents may not receive a known classification.

The classification result provides structured context for subsequent retrieval and RCA generation.

### 2.4 Knowledge Base

The knowledge base contains predefined diagnostic information used by the retrieval and RCA-generation components.

It includes:

- Incident taxonomy and catalog
- Root-cause knowledge
- Recovery recommendations

These entries provide candidate explanations and recovery actions. Their presence in the knowledge base does not establish that a proposed root cause actually occurred in a particular incident.

### 2.5 Retrieval Modules

The system supports two retrieval approaches.

**Structured Retrieval**

Uses the incident's structured context and implemented knowledge-base matching logic to retrieve diagnostic entries.

**Semantic Retrieval**

Uses the `all-MiniLM-L6-v2` embedding model and cosine similarity to identify semantically similar knowledge-base entries.

The current experimental configuration retrieves the top three root-cause candidates and top three recovery candidates.

Semantic similarity indicates that entries are related in embedding space. It does not guarantee that they are correct or sufficiently relevant to the incident.

### 2.6 LLM Integration and RCA Generation

The LLM integration module provides the shared connection used for RCA generation, verification, and revision.

The implementation uses:

| Component | Configuration |
|---|---|
| LLM provider | Groq |
| Configured model | `openai/gpt-oss-20b` |
| API integration | OpenAI Python SDK |
| API endpoint | Groq API |
| Credential | `GROQ_API_KEY` environment variable |

The RCA-generation components use the incident context and retrieved knowledge to generate diagnostic reports.

Depending on the selected processing path, the report may contain:

- Incident summary
- Probable root-cause explanation
- Supporting evidence
- Recovery recommendations
- Other structured RCA fields

Generated explanations remain hypotheses supported to varying degrees by the available evidence. The system does not independently confirm that a proposed root cause occurred.

### 2.7 Verification and Revision Modules

The verification modules add an assessment stage after initial RCA generation.

They evaluate generated RCA content against the available incident context and retrieved information. The revision stage uses the verifier's response to request an updated report.

The implementation explores whether this additional stage can help identify and address unsupported content.

However, verification is itself LLM-based. Its response may be incomplete or inconclusive, and a revised report may still contain unsupported assumptions.

A verifier outcome such as `PASS` represents the model's assessment under the implemented criteria. It is not an independent guarantee of factual correctness, retrieval relevance, or complete evidence grounding.

---

## 3. Current Scope and Planned Extensions

### 3.1 Current Implementation

The current prototype focuses on:

- UiPath execution-log parsing
- Incident classification using a predefined taxonomy
- Structured knowledge-base retrieval
- Embedding-based semantic retrieval
- LLM-based RCA generation
- Verification-assisted report revision
- Experimental evaluation of retrieval and report quality

The system is implemented as a backend-based prototype using FastAPI. It does not include a separate custom frontend.

The experiments use a defined set of test incidents, and their results should be interpreted within that evaluation scope.

### 3.2 Planned Extensions

The broader architecture could be extended to other automation platforms through dedicated platform-specific connectors and parsers, subject to implementation and evaluation.

Potential future integrations include:

- Automation Anywhere
- Microsoft Power Automate
- Blue Prism
- Other enterprise automation platforms

These integrations are architectural possibilities, not supported capabilities of the current implementation.

Additional areas for future work include:

- Improved handling of paraphrased and unfamiliar incidents
- Explicit assessment of retrieval relevance
- Better uncertainty handling and calibrated abstention
- Broader evaluation across incident types and log formats
- Independent assessment of diagnostic accuracy and report grounding

### 3.3 Limitations

The current experiments focus on retrieval, RCA generation, and verification-assisted revision.

They do not demonstrate:

- Autonomous production-code repair
- Automatic deployment of fixes
- Production-level diagnostic reliability
- Generalization to other automation platforms

The quality of the generated RCA depends on the input log, classification outcome, retrieved knowledge, and LLM output.

A plausible explanation or recovery recommendation should therefore be reviewed against the actual incident evidence before being used operationally.

---

## 4. Architectural Direction

The long-term objective is to develop a modular architecture in which platform-specific log ingestion and parsing feed into shared incident classification, knowledge retrieval, RCA generation, and verification components.

This direction could enable support for multiple automation platforms while keeping platform-specific integrations separate from the core diagnostic pipeline.

However, future extensibility should not be confused with functionality that has already been implemented or evaluated.
```

Once you've replaced it, we'll move to `docs/ai_diagnosis_pipeline.md`. That's the last major architecture document to align with the actual implementation.
