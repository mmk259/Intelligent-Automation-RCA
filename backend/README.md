
# Backend Modules

This directory contains the FastAPI application and the components used to process UiPath execution logs, classify incidents, retrieve relevant knowledge, generate Root Cause Analysis (RCA) reports, and run verification-assisted revision experiments.

## Application and Data Processing

| File | Responsibility |
|---|---|
| `app/main.py` | Defines the FastAPI application and exposes the analysis endpoints. |
| `app/models.py` | Defines the Pydantic request and response models used by the API. |
| `app/parser.py` | Parses UiPath execution logs and extracts structured incident information. |
| `app/classifier.py` | Maps extracted incident information to the predefined incident taxonomy. |
| `app/knowledge_loader.py` | Loads the Excel-based incident taxonomy and knowledge libraries. |
| `app/utils.py` | Provides shared utility functions used by the application. |

## Retrieval and RCA Generation

| File | Responsibility |
|---|---|
| `app/retriever.py` | Retrieves root-cause knowledge using the structured retrieval approach. |
| `app/recovery_engine.py` | Retrieves recovery actions using the structured approach. |
| `app/semantic_rca_generator.py` | Implements embedding-based semantic retrieval of root-cause entries and recovery actions. |
| `app/structured_rca_generator.py` | Generates structured RCA output using incident information, classification, retrieved knowledge, and LLM-generated content. |
| `app/llm_integration.py` | Configures the Groq API connection through the OpenAI Python SDK and provides the shared LLM-generation function. |

## Verification Experiments

| File | Responsibility |
|---|---|
| `app/structured_verification.py` | Implements verification-assisted revision for the structured-retrieval configuration. |
| `app/semantic_verification.py` | Implements verification-assisted revision for the semantic-retrieval configuration. |

These modules evaluate whether an LLM can assess an initial RCA report and use its assessment to produce a revised report. Verification output is not guaranteed to be complete or conclusive.

## Experiment Runner

| File | Responsibility |
|---|---|
| `run_experiments.py` | Runs the four experimental configurations across the six core incident cases and saves the resulting JSON files in `research/results/`. |

The four configurations are:

1. Structured RCA
2. Semantic RCA
3. Verified Structured RCA
4. Verified Semantic RCA

## Request Flow

The main API entry point is `app/main.py`. The available endpoints support the following workflows:

| Endpoint | Workflow |
|---|---|
| `GET /` | Checks whether the API is running. |
| `POST /analyze` | Structured retrieval followed by RCA generation. |
| `POST /analyze/semantic` | Semantic retrieval followed by RCA generation. |
| `POST /analyze/verified` | Structured retrieval followed by verification-assisted revision. |
| `POST /analyze/combined` | Semantic retrieval followed by verification-assisted revision. |

Depending on the selected endpoint, the application parses the execution log, classifies the incident, retrieves relevant knowledge, and generates an RCA report. The verification endpoints additionally assess the initial report and attempt to produce a revised version.

## Dependencies and Configuration

Install the dependencies listed in `requirements.txt`:

```bash
python -m pip install -r requirements.txt
```

The LLM integration uses the OpenAI Python SDK with the Groq API endpoint. The configured model is `openai/gpt-oss-20b`.

Set the `GROQ_API_KEY` environment variable before running LLM-dependent endpoints or experiments.

Windows PowerShell:

```powershell
$env:GROQ_API_KEY="your-api-key"
```

macOS/Linux:

```bash
export GROQ_API_KEY="your-api-key"
```

Do not hardcode API credentials or commit them to the repository.

## Running the API

From the `backend/` directory, start the FastAPI application:

```bash
uvicorn app.main:app --reload
```

The API is available at:

- API root: `http://127.0.0.1:8000/`
- Interactive API documentation: `http://127.0.0.1:8000/docs`

## Running the Experiments

From the `backend/` directory, with the virtual environment activated and `GROQ_API_KEY` configured, run:

```bash
python run_experiments.py
```

The experiment runner executes the four configurations and writes their outputs to the corresponding JSON files under `research/results/`.

## Important Notes

- The parser and incident taxonomy are designed around UiPath execution logs.
- Semantic retrieval uses the `all-MiniLM-L6-v2` Sentence Transformers model.
- Semantic similarity does not guarantee that a retrieved knowledge entry is relevant to the incident.
- LLM-generated reports and verification assessments may contain incomplete or unsupported conclusions.
- The saved verification results contain missing outputs; an empty verifier response should not be interpreted as a successful verification.
- The system is intended to support developers during incident diagnosis, not to autonomously modify or repair production automation code.
- Do not commit confidential production logs, credentials, or API keys.
