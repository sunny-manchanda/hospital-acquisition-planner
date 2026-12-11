# Live AI smoke test - 11 December 2026

Six real OpenAI Responses API calls were made through the local browser app using `gpt-5.4-mini-2026-03-17`. The key was entered by the user locally and is not in this repository. The requests used only synthetic questions and excerpts.

**Recorded model cost: USD 0.014967 across six calls.** This is estimated from returned token usage at documented standard rates, not a reconciliation to a provider invoice. The USD 3 project ledger had no outstanding reservations and USD 2.985033 remaining at the end of this run.

| Check | Observed result | Important limitation |
| --- | --- | --- |
| Workforce | Reported 1,200 vs 1,164; unexplained difference 36 | No cause or missing pay inferred |
| Migration | Rejected unsupported Day 30 full migration | Pilot estimate remains conditional |
| Procurement | Distinguished 240 vs 96 lakh annual gross; 30 lakh year-one net | Modelled assumptions, not savings achieved |
| Missing valuation | Did not invent price or multiple | Corpus explicitly identifies missing price |
| Closing approval | Did not certify compliance or authorise closing | Retrieved evidence was incomplete; not legal diligence |
| Supplier vs payer | Prior supplier consent distinguished from payer notice within 15 days after control change | Full agreements and applicability still require review |

[Complete questions, retrieved source IDs, model outputs, cost and review notes](../outputs/live_evaluation.json).

All source IDs and quotations passed the application's checks. ChatGPT assessed the six outputs against the synthetic source passages; independent human/domain sign-off has not been obtained. This is a small, authored smoke test, not a claim of 100% accuracy, general legal reliability or production readiness. In particular, the closing question did not retrieve D01:S3 and should not be treated as comprehensive.

Browser checks confirmed dashboard rendering, evidence search, workforce filtering, citation dialogs and integration-schedule rendering. Browser download-event capture timed out, so an end-to-end downloaded CSV was not independently verified in that session; the request-handler export checks passed. The recorded 39 automated checks use mocked transport where appropriate and remain distinct from these six live calls. The four abstention cases in `evaluate.py` were not all executed.

Suggested resume wording (only after personally reviewing and being able to explain the project):

> Developed an AI-assisted hospital-acquisition diligence prototype using 15 synthetic documents, source-linked RAG and a 21-issue reference register across eight workstreams; translated evidence gaps into a proposed Day 1/100-day integration plan and procurement sensitivity analysis, with 39 automated checks and six live API smoke tests.

Do not describe this as a real client engagement, realised savings, certified legal compliance, an A&M/PureHealth implementation, or 21 AI-discovered findings.
