# Methodology and limits

## Business framing

The buyer wants a decision-ready account of unresolved evidence, continuity needs and integration dependencies. The unit of analysis is an issue with source sections, business impact, accountable owner, stakeholders, proposed action and stage. The target is a single fictional legal entity operating three Maharashtra hospitals; a 75% share acquisition is assumed. Changing the legal entity, deal structure or geography requires a new applicability assessment.

## Evidence flow

1. Parse 15 Markdown documents into stable section IDs (e.g. D05:S1).
2. Rank passages with a small BM25-style lexical retriever and a limited, explicit synonym map.
3. Show the top six passages for human inspection, free of API cost.
4. If the user chooses AI synthesis, send those passages and the question to the pinned OpenAI model.
5. Request structured findings with source IDs, exact quotes, missing evidence and proposed actions.
6. Reject unknown citations or quotes absent from the supplied passage. This verifies quotation provenance, **not whether the generated claim logically follows from the quotation**. The reviewer must assess semantic support and completeness.

This is sparse-retrieval RAG, not embedding/vector search. The small corpus does not justify a managed vector database or framework. Lexical retrieval can miss paraphrases. The current benchmark intentionally records such a miss rather than implying perfect coverage. No OCR, image extraction, arbitrary document upload, internet search, autonomous filings or production clinical decision support is included.

## Authored examples versus model outputs

The 21 reference issues are fixed examples designed alongside the corpus. They are useful for demonstrating review, ownership and planning, but cannot be claimed as findings automatically discovered by the model. Live answers are displayed separately and logged only under ignored `.runtime/`. A human can use the example register as a starting point; AI outputs do not silently replace it. Importing generated issues into a workflow is a future enhancement requiring duplicate handling and explicit acceptance.

Review status (Pending/Accepted/Rejected) is separate from resolution (Open). Accepting a finding never closes it or grants legal clearance. The prototype does not expose a shortcut to certify resolution. An operational deployment would need named reviewer identity, evidence attachments, permissions and an auditable approval workflow.

## Planning and economics

Closing assumption: 31 January 2027. Day 1 is 1 February 2027. Negative days are pre-close diligence/planning deadlines. Source agreement deadlines and proposed programme deadlines are different fields/concepts. A dependency graph is checked for missing nodes and cycles; it represents prerequisites for assessment, not a full resource-constrained project scheduler.

Procurement opportunity: INR 1,200 lakh addressable annual spend x 8% = INR 96 lakh annual gross potential. Baseline spend reconciles as 1,200 addressable + 720 supplier-constrained + 80 excluded = 2,000 lakh. The base case realises savings in months 4-12: 96 x 9/12 = 72 lakh. Subtract 30 lakh one-time implementation and 12 lakh annual recurring oversight = **30 lakh year-one net benefit**. A month-7 start gives **6 lakh**; no savings in year one gives **-42 lakh** because costs remain. This is a standalone nominal operating benefit illustration, not EBITDA guidance, valuation, tax-adjusted cash flow or a full integration business case. Workforce programme cost of 20 lakh is explicitly excluded; it must be added when preparing an integrated programme budget.

## API spending and privacy

Only the question and retrieved synthetic excerpts leave the computer. API credentials stay in server memory, are not returned by endpoints, and are not written to files. The app listens only on 127.0.0.1 and checks Host, Origin and a random per-session token for writes. This is a local prototype, not a multiuser production service.

The ledger persists under `.runtime/budget.json`. Each request reserves a conservative cost allowance using input UTF-8 byte length plus overhead and the output-token maximum. Calls are serialised; a process lock prevents multiple instances sharing the same project. Known usage replaces the reservation at full uncached standard prices; uncertain errors retain reservations. No automatic retries. If reported usage exceeds the reserved amount, subsequent calls are blocked pending pricing review. The cap is USD 3 for this project installation, not a provider-side account limit. Copying/resetting the project ledger, using other applications, price changes, taxes or card fees are outside its protection. Do not delete/reset it during the authorised session.

## Evaluation boundaries

Run `python evaluate.py` for 16 authored retrieval questions and four additional questions intended for live abstention review. Recall@6 measures whether expected sections occur in the top six, not answer correctness. The dataset is a development fixture created with knowledge of the corpus, not an independent or statistically representative benchmark. Unit tests cover controls and mocked API transport; mocks are explicitly not real model evaluation. No time saving, clinical benefit or legal accuracy claim is made.

Prompt-injection resistance relies on instruction separation, bounded retrieved text, no model tools, schema restrictions and human review. It is not proven secure against all adversarial instructions. Output escaping prevents model/document text becoming executable HTML.
