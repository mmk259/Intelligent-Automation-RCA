# Intelligent Automation RCA

An experimental project for analyzing UiPath execution logs and generating Root Cause Analysis (RCA) reports using structured retrieval, semantic retrieval, and Large Language Models (LLMs).

The project explores how retrieved troubleshooting information can help an LLM explain automation failures, suggest possible causes, and recommend recovery steps. It also investigates whether an additional verification and revision stage can improve the reliability of generated reports.

## Project Overview

When an RPA workflow fails, developers often need to inspect execution logs, identify the failing activity, understand the exception, and investigate possible causes before deciding how to resolve the issue.

This project explores how AI-assisted analysis can support that process.

The system takes an execution log, extracts relevant incident information, retrieves related troubleshooting knowledge, and uses an LLM to generate an RCA report. Two retrieval approaches are explored:

- **Structured retrieval:** Uses incident classification and predefined knowledge-base categories to locate relevant information.
- **Semantic retrieval:** Uses sentence embeddings and similarity search to find knowledge-base entries related to the incident description.

The project also explores an LLM-based verification stage that reviews generated RCA reports and attempts to revise them when unsupported claims or gaps are identified.

## Research Questions

The experiments focus on three questions:

1. How do structured and semantic retrieval differ when identifying relevant troubleshooting information?
2. How effectively can an LLM use retrieved information to generate an RCA report?
3. Can an additional verification and revision stage improve the reliability of LLM-generated RCA reports?

## How the System Works

The pipeline follows these main steps:

1. **Log parsing:** Extracts relevant information from UiPath execution logs, including process details, activities, exception messages, and error information.
2. **Incident classification:** Identifies the incident category and relevant error characteristics.
3. **Knowledge retrieval:** Retrieves related root causes and recovery information using either structured or semantic retrieval.
4. **RCA generation:** Uses the retrieved information and incident context to generate an RCA report.
5. **Verification and revision:** In the verification configurations, an LLM reviews the generated report and attempts to identify unsupported claims or areas requiring correction.

## Experiment Configurations

Four configurations were evaluated using six core incident cases:

| Configuration | Retrieval | Generation | Verification |
|---|---|---|---|
| Structured RCA | Structured | LLM | No |
| Semantic RCA | Semantic | LLM | No |
| Structured Verification | Structured | LLM | LLM-based |
| Semantic Verification | Semantic | LLM | LLM-based |

The configurations allow the retrieval approaches and the additional verification stage to be examined separately.

The test cases cover:

- Missing File
- UI Selector
- Network Path
- Terminal Session
- Timeout Session
- Unknown Incident

## Key Findings and Limitations

The experiments highlighted several important considerations:

- Structured and semantic retrieval provide different ways of finding relevant troubleshooting information.
- Semantic similarity can identify contextually related entries, but similarity alone does not guarantee that the retrieved information is sufficient to support a diagnosis.
- LLMs can generate structured RCA reports using incident details and retrieved knowledge, but generated explanations still need to be assessed for evidence and accuracy.
- The verification stage did not produce a complete response for every test case. This demonstrates a practical limitation of LLM-based verification: depending on the incident context and available evidence, a model may not always be able to produce a complete or conclusive assessment.
- Generating a revised RCA does not automatically establish that the original explanation has been corrected.

The saved verification results retain these incomplete outputs rather than treating missing responses as successful verification. Further details and experiment-specific results are available in the `research/` directory.

## Technology Stack

- **Language:** Python
- **API framework:** FastAPI
- **Data processing:** Pandas, OpenPyXL
- **Semantic embeddings:** Sentence Transformers (`all-MiniLM-L6-v2`)
- **LLM integration:** OpenAI-compatible SDK through Groq
- **LLM:** `openai/gpt-oss-20b`
- **Knowledge base:** Excel-based incident, root-cause, and recovery libraries


## Repository Structure

```text
Intelligent-Automation-RCA/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── classifier.py
│   │   ├── knowledge_loader.py
│   │   ├── llm_integration.py
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── parser.py
│   │   ├── recovery_engine.py
│   │   ├── retriever.py
│   │   ├── semantic_rca_generator.py
│   │   ├── semantic_verification.py
│   │   ├── structured_rca_generator.py
│   │   ├── structured_verification.py
│   │   └── utils.py
│   ├── README.md
│   ├── requirements.txt
│   └── run_experiments.py
├── docs/
│   ├── README.md
│   ├── ai_diagnosis_pipeline.md
│   ├── existing_solutions.md
│   ├── rca_report_template.md
│   └── system_architecture.md
├── knowledge_base/
│   ├── README.md
│   ├── incident_taxonomy.xlsx
│   ├── recovery_library.xlsx
│   └── root_cause_library.xlsx
├── research/
│   ├── Evaluation.md
│   ├── experimental_methodology.md
│   ├── findings.md
│   └── results/
│       ├── semantic_retrieval_results.json
│       ├── semantic_verification.json
│       ├── structured_retrieval_results.json
│       └── structured_verification_results.json
├── .gitignore
└── README.md
```

## Example API Interaction

The project exposes a FastAPI endpoint (`POST /analyze`) that accepts an automation execution log and returns the parsed incident, classification, retrieved root causes, recovery actions, and generated RCA report.

### Request

A sanitized UiPath incident involving a missing Excel workbook is submitted to the endpoint.

```json
{
  "log": "State: Faulted\nProcess: Invoice_Processing\nWorkflow: Invoice_Processing.xaml\nActivity: Read Invoice Workbook\nRaw message: Workbook does not exist\nException: System.IO.FileNotFoundException\nRobot: TestRobot\nInput Values: Invoice_2026_09.xlsx"
}
```

### Response

The system parses the incident, classifies it, retrieves relevant root-cause and recovery knowledge, and generates an RCA report.

```json
{
  "incident": {
    "platform": "UiPath",
    "status": "FAULTED",
    "process": "Invoice_Processing",
    "exception": {
      "message": "Workbook does not exist",
      "type": "System.IO.FileNotFoundException"
    },
    "workflow": "Invoice_Processing.xaml",
    "activity": "Read Invoice Workbook",
    "robot": "TestRobot"
  },
  "classification": {
    "incident_id": "FILE-001",
    "category_id": "FILE",
    "subcategory": "Missing File",
    "description": "Workbook file could not be found.",
    "confidence": 0.8
  },
  "root_causes": [
    {
      "root_cause_id": "RCA-006",
      "possible_root_cause": "Incorrect file path",
      "confidence": "High",
      "verification_method": "Validate configured path"
    }
  ],
  "recovery_actions": [
    {
      "recovery_id": "REC-004",
      "suggested_recovery": "Verify that the configured file path exists before execution.",
      "automation_level": "Manual"
    }
  ],
  "generated_rca": "RCA report containing incident summary, failure location, probable root cause, supporting evidence, recovery actions, prevention recommendations, and confidence assessment."
}
```

The actual API response also includes parsed incident details and a complete generated RCA report. The example is abbreviated for readability.

## Setup and Usage

### 1. Clone the repository

```bash
git clone https://github.com/mmk259/Intelligent-Automation-RCA.git
cd Intelligent-Automation-RCA
```

### 2. Set up the Python environment

```bash
cd backend
python -m venv .venv
```

Activate the environment:

**Windows**
```bash
.venv\Scripts\activate
```

**Linux/macOS**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure the API key

The LLM integration uses Groq through an OpenAI-compatible API.

Set your API key as an environment variable:

**Windows PowerShell**
```powershell
$env:GROQ_API_KEY="your_api_key"
```

**Linux/macOS**
```bash
export GROQ_API_KEY="your_api_key"
```

### 4. Run the API

From the `backend` directory:

```bash
uvicorn app.main:app --reload
```

The API documentation is available at:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

| Endpoint | Description |
|---|---|
| `GET /` | API health check |
| `POST /analyze` | Structured retrieval and RCA generation |
| `POST /analyze/semantic` | Semantic retrieval and RCA generation |
| `POST /analyze/verified` | Structured retrieval with verification and revision |
| `POST /analyze/combined` | Semantic retrieval with verification and revision |

## Running the Experiments

The experiment runner executes the four configurations against the test cases and saves the generated results as JSON files.

From the `backend` directory:

```bash
python run_experiments.py
```

A valid `GROQ_API_KEY` environment variable is required.

The experiment outputs are stored in:

```text
research/results/
```

These files contain the recorded outputs of the experiments, including incomplete verification responses where applicable.

## Research and Documentation

Additional project documentation is available in the following directories:

- `docs/` – System architecture, pipeline explanation, and related material.
- `research/` – Experimental methodology, evaluation, and findings.
- `research/results/` – Saved experiment outputs.
- `knowledge_base/` – Incident taxonomy, root-cause library, and recovery library.

## Scope and Limitations

This project is an experimental developer-support tool, not an autonomous repair system. It focuses on interpreting execution logs and generating possible explanations and recovery recommendations.

The quality of its output depends on the available log information, knowledge-base coverage, retrieval relevance, and the LLM's ability to interpret the evidence. The verification stage also has its own limitations and may not always return a complete assessment.

Generated reports should therefore be reviewed by a developer before any corrective action is taken.

## Future Improvements

Potential areas for further development include:

- Expanding the knowledge base with more reviewed incident examples.
- Improving retrieval when multiple incidents have similar symptoms.
- Strengthening evidence checks during RCA generation and verification.
- Improving uncertainty handling when the available information is insufficient.
- Evaluating report quality against reference RCAs reviewed by automation developers.

## License

No license has been specified for this repository.
