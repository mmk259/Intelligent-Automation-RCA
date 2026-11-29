# Intelligent Automation RCA

An AI-assisted Root Cause Analysis (RCA) system for diagnosing automation failures from UiPath execution logs. The project combines incident classification, structured and embedding-based semantic knowledge retrieval, LLM-generated RCA reports, and experimental verification-assisted revision.

**Research focus:** Comparing structured and semantic retrieval, then examining whether verification and revision can improve the evidence-grounding and uncertainty handling of generated RCA reports.

## Problem

Automation engineers investigating failures must interpret execution logs, identify possible causes, find recovery procedures, and communicate findings. This project explores how an AI-assisted system can support that workflow while distinguishing observed evidence, retrieved knowledge, and model-generated inference.

## Features

- UiPath execution-log parsing into structured incident information
- Incident classification using a predefined taxonomy
- Structured root-cause and recovery-action retrieval
- Embedding-based semantic retrieval using Sentence Transformers
- LLM-assisted RCA report generation for both structured and semantic retrieval
- Experimental verification-assisted revision of generated RCA reports
- FastAPI endpoints for the implemented analysis configurations
- Evaluation artifacts for six shared incident cases and an additional paraphrased UI-selector retrieval case

## System Overview

1. Parse the UiPath execution log.
2. Classify the incident using the incident taxonomy.
3. Retrieve root-cause knowledge and recovery actions using structured or semantic retrieval.
4. Generate an RCA report using the retrieved information and an LLM.
5. In the verification configurations, assess the initial report and generate a revised report based on verifier findings.

Semantic similarity does not guarantee that a retrieved entry is relevant. Verification-assisted revision does not guarantee that every statement in the final report is fully grounded.

## Experimental Configurations

| Configuration | Retrieval | RCA generation | Verification and revision |
|---|---|---|---|
| Structured RCA | Structured | Yes | No |
| Semantic RCA | Semantic | Yes | No |
| Verified Structured RCA | Structured | Yes | Yes |
| Verified Semantic RCA | Semantic | Yes | Yes |

All four configurations use the same six core incident cases. The semantic retrieval experiment also includes an additional paraphrased UI-selector case for a separate robustness check; it is not part of the six-case comparison.

The saved structured and semantic baseline files contain generated RCA reports for all six cases. The saved verification files are incomplete: some verifier responses are empty, and one semantic revised report is empty. These are partial experimental outputs, not a complete six-case verification comparison. See the [Evaluation](research/Evaluation.md) for details.

## Technology Stack

- Python and FastAPI
- Pandas and OpenPyXL
- Sentence Transformers (all-MiniLM-L6-v2)
- OpenAI Python SDK with the Groq-compatible API
- openai/gpt-oss-20b for RCA generation and verification
- Excel-based incident, root-cause, and recovery knowledge libraries

## Repository Structure

~~~text
Intelligent-Automation-RCA/
├── backend/
│   ├── app/
│   ├── tests/
│   ├── README.md
│   └── requirements.txt
├── knowledge_base/
├── docs/
├── research/
│   ├── Evaluation.md
│   └── results/
├── dataset/
├── frontend/
├── tests/
└── README.md
~~~

## Setup

Use Python 3.11 or another Python version compatible with the dependencies in backend/requirements.txt.

### 1. Create and activate a virtual environment

~~~bash
python -m venv .venv
~~~

Windows PowerShell:

~~~powershell
.venv\Scripts\Activate.ps1
~~~

macOS/Linux:

~~~bash
source .venv/bin/activate
~~~

### 2. Install dependencies

Run from the repository root:

~~~bash
python -m pip install -r backend/requirements.txt
~~~

### 3. Configure LLM access

The LLM integration uses the OpenAI Python SDK with the Groq API endpoint. Set your API key as an environment variable; do not place credentials in source code or commit them.

Windows PowerShell:

~~~powershell
$env:GROQ_API_KEY="your-api-key"
~~~

macOS/Linux:

~~~bash
export GROQ_API_KEY="your-api-key"
~~~

The configured model is openai/gpt-oss-20b. API access and rate limits are subject to the provider's current service limits.

### 4. Start the API

~~~bash
cd backend
uvicorn app.main:app --reload
~~~

When the server is running:

- API root: http://127.0.0.1:8000/
- Interactive API documentation: http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Check whether the API is running |
| POST | /analyze | Structured retrieval and RCA generation |
| POST | /analyze/semantic | Semantic retrieval and RCA generation |
| POST | /analyze/verified | Structured retrieval with verification-assisted revision |
| POST | /analyze/combined | Semantic retrieval with verification-assisted revision |

Use the interactive API documentation at /docs to view request schemas and submit test requests.

## Research and Evaluation

The six core incident cases are Missing File, UI Selector, Network Path, Terminal Session, Timeout Session, and Unknown Incident. An additional paraphrased UI-selector case was used for a separate semantic retrieval robustness check.

The experiments examine retrieval relevance, false-positive candidates for unknown incidents, grounding checks, revision behaviour, and uncertainty handling. See [Evaluation](research/Evaluation.md) for the experimental design, saved-output status, observations, and limitations.

## Limitations

- The parser is UiPath-specific.
- The evaluation uses a small, manually constructed test set and knowledge base.
- Semantic retrieval can return weakly related candidates when no sufficiently relevant entry exists.
- Verification responses and revised reports are not complete for every saved test case.
- LLM-based verification can miss problems or introduce unsupported judgments.
- Verification-assisted revision may retain or introduce domain-derived inferences.
- The experiments do not establish production-level reliability or generalization to other automation platforms.
- The system supports diagnosis and report generation; it is not an autonomous production-code repair system.

## Future Work

- Complete and validate the missing verification outputs.
- Add retrieval relevance thresholds and an abstention mechanism.
- Evaluate on a larger and more diverse incident set.
- Assess grounding with independent human or expert review.
- Evaluate repeatability across model runs and configurations.
- Investigate additional automation platforms through dedicated log connectors.

## License

No license has been specified in this repository. Unless a license is added, others should not assume that they have permission to reuse, modify, or redistribute the code.
