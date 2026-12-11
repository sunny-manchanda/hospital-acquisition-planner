"""Rebuild business deliverables and record actual local validation output."""
import csv
import hashlib
import json
import platform
from pathlib import Path
import subprocess
import sys
from xml.sax.saxutils import escape
from engine import ROOT,load_chunks,plan_rows,readiness,economics
from evaluate import run

def live_summary():
    path=ROOT/'outputs'/'live_evaluation.json'
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else None

def main():
    out=ROOT/'outputs';out.mkdir(exist_ok=True)
    evaluation=run();issues=json.loads((ROOT/'data'/'reference_issues.json').read_text())
    result=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=ROOT,capture_output=True,text=True)
    (out/'validation.txt').write_text(result.stdout+result.stderr,encoding='utf-8')
    if result.returncode:raise SystemExit('Tests failed. See outputs/validation.txt.')
    (out/'environment.json').write_text(json.dumps({'python':platform.python_version(),'platform':platform.system(),'core_dependencies':'standard library only','live_api_tested':bool(live_summary()),'api_spend_by_assistant_usd':float(live_summary()['estimated_model_cost_usd']) if live_summary() else 0,'note':'See outputs/live_evaluation.json for the recorded live smoke test; not an independent benchmark.' if live_summary() else 'Live validation has not been recorded.'},indent=2),encoding='utf-8')
    rows=plan_rows(issues)
    with (out/'integration_plan.csv').open('w',newline='',encoding='utf-8') as f:
        fields=['id','stage','due_day','due_date','owner','action','dependencies','stakeholders','evidence'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for r in rows:w.writerow({k:'; '.join(r[k]) if isinstance(r[k],list) else r[k] for k in fields})
    scenarios=[economics(),economics(7),economics(13)]
    with (out/'procurement_scenarios.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(scenarios[0]));w.writeheader();w.writerows(scenarios)
    make_pdf(out,issues,evaluation)
    write_readme(evaluation)
    print('Reports, plan, README and validation record written.')

def make_pdf(out,issues,evaluation):
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak
    navy=colors.HexColor('#102e3a');teal=colors.HexColor('#087e82');muted=colors.HexColor('#60777d');light=colors.HexColor('#eaf3ef')
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='TitleX',fontName='Helvetica-Bold',fontSize=25,leading=28,textColor=navy,spaceAfter=12))
    styles.add(ParagraphStyle(name='HeadX',fontName='Helvetica-Bold',fontSize=12,leading=15,textColor=teal,spaceBefore=13,spaceAfter=7))
    styles.add(ParagraphStyle(name='BodyX',fontName='Helvetica',fontSize=9.4,leading=13.4,textColor=navy,spaceAfter=7))
    styles.add(ParagraphStyle(name='SmallX',fontName='Helvetica',fontSize=8,leading=11,textColor=muted,spaceAfter=6))
    def p(t,s='BodyX'):return Paragraph(t,styles[s])
    def table(head,data,widths):
        values=[[p(escape(str(x)),'SmallX') for x in head]]+[[p(escape(str(x)),'SmallX') for x in row] for row in data]
        t=Table(values,colWidths=widths,repeatRows=1,hAlign='LEFT')
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),light),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),5),('LINEBELOW',(0,0),(-1,-1),.4,colors.HexColor('#dce5e4'))]))
        return t
    def footer(c,doc):
        c.setStrokeColor(teal);c.line(42,42,553,42);c.setFont('Helvetica',8);c.setFillColor(muted);c.drawString(42,29,'PROJECT MERIDIAN | SYNTHETIC PORTFOLIO CASE | SUNNY MANCHANDA');c.drawRightString(553,29,str(doc.page))
    story=[p('ACQUISITION STEERING COMMITTEE / 11 DECEMBER 2026','SmallX'),p('Resolve evidence gaps.\nSequence the integration.'.replace('\n','<br/>'),'TitleX'),p('Decision memo | Proposed 75% acquisition of a three-hospital group in Maharashtra','SmallX'),
        p('<b>Recommendation:</b> Continue conditional diligence and Day 1 planning. Do not describe the transaction as ready to close on the supplied evidence. Protect existing care, payroll, supplier and payer processes while specialists assess unresolved matters.'),
        p('Case perimeter','HeadX'),p('Fictional UAE-headquartered Meridian Global Care proposes to acquire a controlling stake in fictional Sahyadri Meridian Hospitals: 450 beds across Pune, Nashik and Kolhapur. Planned close: 31 January 2027. The target entity is assumed to continue. All records, dates, companies and financial assumptions are synthetic.'),
        p('What needs a decision now','HeadX'),table(['Evidence / issue','Business implication','Accountable response'],[
        ['Registration, imaging and fire documentation gaps (D03; D14)','Management assertions are not sufficient evidence of readiness.','Legal/regulatory and facilities leads: obtain records and specialist assessment.'],
        ['Supplier and landlord consent clauses (D04; D14)','Unresolved contractual dependencies may affect supply and premises continuity.','Legal + procurement/facilities: verify executed terms and agree resolution.'],
        ['1,200 roster vs 1,164 payroll; consultant expiry (D05; D06)','Workforce reconciliation and cardiac coverage need a continuity plan.','HR + finance + clinical director: reconcile, test payroll and approve coverage.'],
        ['Day 30 billing ambition vs 60-day pilot prerequisites (D02; D07)','An immediate migration is not supported by the assessment.','IT + finance + payers: rebaseline and retain current routing pending testing.']],[160,172,179]),
        p('Closing conditions remain a specialist decision','HeadX'),p('Purchase price, group financial thresholds and ownership analysis are not supplied. Competition, foreign-investment, tax and other transaction-specific assessments remain requests, not completed legal conclusions. Missing evidence is not proof of a breach. No single readiness percentage can override an unresolved material issue.'),
        p('Public context: PureHealth international acquisitions and A&M transaction-advisory/AI publications informed the problem choice. This is not their engagement or work product. See docs/SOURCES.md for links.','SmallX'),PageBreak(),
        p('IMPLEMENTATION & ASSURANCE','SmallX'),p('Preserve continuity.<br/>Earn the right to integrate.','TitleX'),table(['Stage','Priority actions','Acceptance evidence'],[
        ['Pre-close','Resolve material evidence requests; agree specialist assessments, consents, governance and continuity design.','Underlying records, adviser conclusions, agreed conditions and named sign-off owners.'],
        ['Day 1','Keep payroll, critical supplies, care coverage and payer identifiers working. Brief employees; confirm payment authorities.','Reconciled payroll, tested continuity procedures, approved authority matrix and communication owners.'],
        ['Days 2-30','Complete payer notice process by the fictional Day 15 term; address contract/authorisation expiry; confirm benefits baseline.','Delivered notices, appropriate renewal/continuity evidence and accepted baseline.'],
        ['Days 31-100','Pilot billing only after prerequisites; implement approved procurement scope; review benefits and unresolved risks.','User acceptance, reconciled collections, clinical product approval and benefit-owner evidence.']],[75,222,214]),
        p('Benefits depend on scope and timing','HeadX'),p('The synthetic procurement workbook supports INR 96 lakh annual gross potential, compared with management\'s unsubstantiated INR 240 lakh expectation. On the scoped INR 1,200 lakh spend base, 8% savings beginning in month 4 yield INR 72 lakh in year one. After INR 30 lakh setup and INR 12 lakh oversight, net benefit is <b>INR 30 lakh</b>. A month-7 start yields <b>INR 6 lakh</b>; no first-year savings yields <b>INR -42 lakh</b>. [D02:S2; D11:S1-S3]'),
        p('This is a standalone procurement illustration, excluding the separate INR 20 lakh workforce programme. It is not a total deal valuation or realised benefit.','SmallX'),
        p('AI supports review; it does not approve decisions','HeadX'),p(f'The prototype searches {len(load_chunks())} sections in 15 synthetic documents, optionally drafts source-linked answers using an API, and maintains 21 authored reference findings across eight workstreams. Citations and exact quotes are checked; semantic support requires human review. The issue register is not represented as an automatic AI discovery.'),
        p(f'Validation: 39 local unit/handler tests passed. On a small authored development set, all expected passages appeared in the top six for {evaluation["all_evidence_cases"]}/16 questions; macro recall@6 was {evaluation["macro_recall_at_6"]:.2%}. This is retrieval performance, not legal or answer accuracy. {('Six live API smoke tests are recorded; see docs/LIVE_VALIDATION.md. Independent human review remains outstanding.' if live_summary() else 'Live model evaluation remains pending API access.')}','SmallX'),
        p('Steering committee ask','HeadX'),p('Assign accountable owners to the critical issues; approve continuity-first sequencing; commission missing specialist assessments; and require evidence before resolving issues or claiming integration benefits.')]
    doc=SimpleDocTemplate(str(out/'Acquisition_Decision_Memo.pdf'),pagesize=A4,rightMargin=42,leftMargin=42,topMargin=42,bottomMargin=52,title='Project Meridian - Acquisition Decision Memo',author='Sunny Manchanda')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)

def write_readme(e):
    content=f'''# Hospital Acquisition Evidence & Integration Planner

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
- **{e['all_evidence_cases']}/16 retrieval questions** returned every expected section in the top six; macro recall@6 **{e['macro_recall_at_6']:.2%}**. [Full results, including the miss](outputs/retrieval_evaluation.json).
- This is a small authored development set, not an independent benchmark. Recall is not answer accuracy.
{('- **Six live API smoke tests completed on 11 December 2026**, with citation/quote checks and assistant review. Total recorded model cost: **USD 0.014967**. This is not an independent accuracy benchmark or human domain sign-off. [Live results and limitations](docs/LIVE_VALIDATION.md).' if live_summary() else '- **Live OpenAI generation has not yet been validated.** Mocked transport tests are not live model tests. Four abstention questions are included for live review.')}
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
'''
    (ROOT/'README.md').write_text(content,encoding='utf-8')

if __name__=='__main__':main()
