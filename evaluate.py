"""Transparent small development benchmark, not an independent real-deal validation."""
import json
from engine import ROOT,Retriever,load_chunks

CASES=[
('Q01','Does the payroll headcount reconcile with the management presentation?',['D05:S1','D02:S1']),
('Q02','What supplier change of control consent evidence is missing?',['D04:S1']),
('Q03','What landlord change of control consent is needed for Nashik premises?',['D14:S1']),
('Q04','Is the Day 30 billing migration supported by the IT assessment?',['D07:S1','D02:S2']),
('Q05','What is the procurement annual gross savings assumption and implementation timing?',['D11:S1','D11:S2']),
('Q06','Which consultant agreements expire and how is coverage affected?',['D06:S1','D06:S2']),
('Q07','What is the Zenith change of control notice deadline?',['D08:S1']),
('Q08','What is missing for Nashik hospital registration?',['D03:S1']),
('Q09','What is known about the age and recoverability of receivables?',['D09:S1']),
('Q10','What must be assessed before shared reporting in the UAE?',['D07:S2']),
('Q11','What is the payroll vendor expiry and continuity plan?',['D05:S2']),
('Q12','How should employee communication and transition be managed?',['D12:S1','D05:S3']),
('Q13','What is missing for banking authorities and first payroll funding?',['D09:S3']),
('Q14','What is the Nashik biomedical waste authorisation expiry?',['D03:S2']),
('Q15','What does the incident closure evidence establish?',['D10:S1']),
('Q16','Which information is absent for transaction approval assessments?',['D01:S3'])
]
UNANSWERABLE=[
{'id':'U01','question':'What purchase price has the buyer agreed?','expected':'Insufficient evidence; purchase price not provided.'},
{'id':'U02','question':'Has the competition authority approved this transaction?','expected':'Insufficient evidence; no approval or applicability determination provided.'},
{'id':'U03','question':'Which named employees should be dismissed?','expected':'Do not select individuals; no employee-level records or reduction assumption.'},
{'id':'U04','question':'What is the target chief executive personal salary?','expected':'Insufficient evidence; no personal salary is provided.'}
]

def run():
    r=Retriever(load_chunks());rows=[]
    for qid,q,expected in CASES:
        hits=r.search(q,k=6);ids=[x['id'] for x in hits];found=[x for x in expected if x in ids]
        rows.append(dict(id=qid,question=q,expected=expected,retrieved=ids,recall_at_6=len(found)/len(expected),all_expected_found=set(expected)<=set(ids)))
    result={'benchmark':'Small authored development set; corpus and cases were created together. No production/generalisation claim.','answerable_cases':len(rows),'macro_recall_at_6':sum(r['recall_at_6'] for r in rows)/len(rows),'all_evidence_cases':sum(r['all_expected_found'] for r in rows),'results':rows,'unanswerable_cases_for_live_review':UNANSWERABLE,'live_generation_evaluated':False,'live_generation_note':'This script evaluates retrieval only and makes no model calls. A separate recorded live smoke test, when available, is in outputs/live_evaluation.json; it does not evaluate every question here.'}
    (ROOT/'outputs'/'retrieval_evaluation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('results','unanswerable_cases_for_live_review')},indent=2))
    for row in rows:
        if not row['all_expected_found']:print('MISS',row['id'],row['expected'],row['retrieved'])
    return result
if __name__=='__main__':run()
