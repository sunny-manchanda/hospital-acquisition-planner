# Hospital Acquisition Evidence & Integration Planner

**An independent synthetic healthcare M&A case by Sunny Manchanda.**

How should a multinational buyer turn fragmented diligence documents into unresolved issues, stakeholder ownership and a practical Day 1 / 100-day plan?

Project Meridian assumes a UAE-headquartered buyer acquiring 75% of a fictional three-hospital group in Maharashtra, India: 450 beds and a 1,200-person HR roster. PureHealth's public international expansion is strategic context only. No real deal, patient, employee or proprietary record is assessed. Developed with AI assistance; no affiliation with PureHealth, KPMG or Alvarez & Marsal.

## Start with the business decision

- [Two-page acquisition decision memo](outputs/Acquisition_Decision_Memo.pdf)
- [Issue register: 21 authored reference findings](outputs/issue_register.csv)
- [Proposed integration plan](outputs/integration_plan.csv)
- [Sources and regulatory scope boundaries](docs/SOURCES.md)
- [Twenty-minute interview walkthrough](docs/INTERVIEW_GUIDE.md)

**Recommendation:** Continue conditional diligence and continuity planning. Closing readiness is not established. Verify evidence, obtain specialist assessments and sequence integration after dependencies clear.

## What works

- 15 clearly labelled synthetic documents, parsed into stable source sections.
- Free, local BM25-style evidence retrieval. This is lexical search, not generative AI.
- Optional generative RAG via OpenAI, with structured answers, source IDs and exact-quote checks.
- Separate expert-authored reference issue register with human review and CSV export.
- Eight workstreams; named owners, stakeholders, stages and dependency checks.
- A procurement timing sensitivity: INR 30 lakh year-one net at month 4, 6 lakh at month 7, and -42 lakh without year-one savings. These are synthetic scoped estimates, not actual benefits.
- A persistent USD 3 application budget with reservations, no automatic retries and memory-only API credentials.

## Run locally

Requires Python 3.10+. Core application has **no third-party dependencies**.

```bash
python app.py
```

On Windows, double-click `launch.cmd`. Open the exact loopback URL printed in the terminal. Keep the terminal running. [Detailed setup and API-key instructions](docs/QUICKSTART.md).

Open **Explore evidence** to try the free mode. To use the actual model, connect your key in **AI connection** and select **AI synthesis**. A key-connected indicator does not prove successful model access. Never commit keys or `.runtime/`.

## Validation and honest limits

```bash
python -m unittest discover -s tests -v
python evaluate.py
```

- **39 unit/handler tests passed** in the recorded local run. [Test log](outputs/validation.txt).
- **15/16 retrieval questions** returned every expected section in the top six; macro recall@6 **93.75%**. [Full results, including the miss](outputs/retrieval_evaluation.json).
- This is a small authored development set, not an independent benchmark. Recall is not answer accuracy.
- **Six live API smoke tests completed on 11 December 2026**, with citation/quote checks and assistant review. Total recorded model cost: **USD 0.014967**. This is not an independent accuracy benchmark or human domain sign-off. [Live results and limitations](docs/LIVE_VALIDATION.md).
- Source and quotation checks do not establish semantic correctness. The human reviewer must evaluate completeness, contradictions and legal applicability.
- The 21 reference issues were authored with the corpus; they are not claimed as automatically discovered by AI.
- The local app is a prototype, not a production data room, legal opinion or transaction approval system. The API budget covers this installation under documented prices, not your entire account.

## Architecture

Synthetic Markdown -> section parser -> BM25 retrieval -> optional structured LLM answer -> citation/quote validation -> human review.

The authored register and deterministic planning/economics are separate from generated answers. No autonomous operational changes, filings, employee scoring or legal clearance.

## Rebuild outputs

```bash
python build_case.py
python -m pip install -r requirements.txt
python build_report.py
```

Only report regeneration needs ReportLab. [Methodology, formulas, spending controls and limitations](docs/METHODOLOGY.md).

## Portfolio scope

This project complements a hospital operations diagnostic with acquisition readiness, evidence synthesis, cross-functional ownership and integration sequencing. No real transaction benefit, productivity improvement or legal compliance accuracy is claimed.

Author: [Sunny Manchanda](https://github.com/sunny-manchanda)
