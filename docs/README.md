# Documentation

This directory contains the technical design, architecture, and research context for Intelligent Automation RCA.

## Architecture and Design

- [System Architecture](system_architecture.md) — Describes the implemented system components, responsibilities, and overall architecture.
- [AI Diagnosis Pipeline](ai_diagnosis_pipeline.md) — Explains incident parsing, classification, knowledge retrieval, RCA generation, and verification-assisted revision.
- [RCA Report Template](rca_report_template.md) — Provides a reference structure for presenting root-cause analysis results.
- [Existing RPA Recovery Capabilities](existing_solutions.md) — Describes selected UiPath capabilities for automation failure handling and explains how their scope differs from Intelligent Automation RCA.

## Research Documentation

- [Experimental Methodology](../research/experimental_methodology.md) — Describes the experimental configurations, test cases, and evaluation approach.
- [Evaluation](../research/Evaluation.md) — Documents the experimental comparisons, saved outputs, and evaluation limitations.
- [Research Findings](../research/findings.md) — Summarizes observed findings, limitations, and research implications.

## Backend Documentation

- [Backend Modules](../backend/README.md) — Describes the backend components, API endpoints, dependencies, and experiment runner.

## Experimental Results

The saved experiment outputs are available in [`../research/results/`](../research/results/):

- `structured_retrieval_results.json`
- `semantic_retrieval_results.json`
- `structured_verification_results.json`
- `semantic_verification.json`

These files contain the recorded outputs from the four experimental configurations.

## Documentation Conventions

The project distinguishes between:

- **Implemented:** Functionality available in the current codebase.
- **Experimental:** Implemented functionality evaluated as part of the research.
- **Proposed:** Functionality identified for future development but not yet implemented.

Experimental findings should be interpreted within the scope and limitations of the current test set. Missing experimental outputs should not be treated as successful results.
