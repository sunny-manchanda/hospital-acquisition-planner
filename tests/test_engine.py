import json
from pathlib import Path
import tempfile
import threading
import unittest
from engine import *

class CaseTests(unittest.TestCase):
    def setUp(self):
        self.chunks=load_chunks();self.issues=json.loads((ROOT/'data'/'reference_issues.json').read_text())
    def test_fifteen_documents(self):self.assertEqual(len({c['file'] for c in self.chunks}),15)
    def test_unique_section_ids(self):self.assertEqual(len(self.chunks),len({c['id'] for c in self.chunks}))
    def test_every_reference_citation_exists(self):
        allowed={c['id'] for c in self.chunks}
        for r in self.issues:self.assertTrue(set(r['evidence'])<=allowed)
    def test_all_eight_workstreams(self):self.assertEqual(len({r['domain'] for r in self.issues}),8)
    def test_payroll_retrieval(self):self.assertIn('D05:S1',[c['id'] for c in Retriever(self.chunks).search('payroll headcount discrepancy')])
    def test_empty_query_no_sources(self):self.assertEqual(Retriever(self.chunks).search('the and is'),[])
    def test_unrelated_query_no_sources(self):self.assertEqual(Retriever(self.chunks).search('volcanic asteroid dinosaur'),[])
    def test_day_one_date(self):
        r=next(r for r in plan_rows(self.issues) if r['due_day']==1);self.assertEqual(r['due_date'],'2027-02-01')
    def test_negative_day_date(self):
        r=next(r for r in plan_rows(self.issues) if r['due_day']==-21);self.assertEqual(r['due_date'],'2027-01-10')
    def test_dependency_cycle_rejected(self):
        a=[dict(id='a',dependencies=['b'],due_day=1),dict(id='b',dependencies=['a'],due_day=1)]
        with self.assertRaises(ValueError):plan_rows(a)
    def test_unknown_dependency_rejected(self):
        with self.assertRaises(ValueError):plan_rows([dict(id='a',dependencies=['x'],due_day=1)])
    def test_accepting_issue_does_not_resolve(self):
        rows=[dict(r,review_status='Accepted') for r in self.issues]
        self.assertEqual(readiness(rows)['management_gate'],'Not demonstrated')
    def test_never_asserts_legal_clearance(self):self.assertEqual(readiness([])['legal_clearance'],'Not assessed by this application')
    def test_economics_hand_calculation(self):self.assertEqual(economics()['year_one_net_lakh'],96*9/12-30-12)
    def test_delay_reduces_benefit(self):self.assertEqual(economics(7)['year_one_net_lakh'],6)
    def test_zero_benefit_keeps_costs(self):self.assertEqual(economics(13)['year_one_net_lakh'],-42)
    def test_scenario_rejects_invalid_input(self):
        with self.assertRaises(ValueError):economics(0)
    def test_csv_formula_escaped(self):self.assertEqual(csv_safe('=SUM(A1)'),"'=SUM(A1)")
    def test_synthetic_marker_in_all_docs(self):
        for f in (ROOT/'documents').glob('*.md'):self.assertIn('SYNTHETIC CASE MATERIAL',f.read_text())

class GenerationTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.ledger=BudgetLedger(Path(self.t.name)/'budget.json');self.chunk=load_chunks()[0]
        self.answer={'answer':'Fictional proposed transaction.','insufficient_evidence':False,'findings':[{'claim':'The case is fictional.','source_id':self.chunk['id'],'quote':self.chunk['text'][:80],'proposed_action':'Review scope.','owner':'Deal lead','stage':'Pre-close'}],'missing_evidence':[]}
    def tearDown(self):self.t.cleanup()
    def test_unknown_source_rejected(self):
        self.answer['findings'][0]['source_id']='D99:S1'
        with self.assertRaises(ValueError):validate_answer(self.answer,[self.chunk])
    def test_fabricated_quote_rejected(self):
        self.answer['findings'][0]['quote']='All statutory approvals have already been granted.'
        with self.assertRaises(ValueError):validate_answer(self.answer,[self.chunk])
    def test_uncited_positive_answer_rejected(self):
        self.answer['findings']=[]
        with self.assertRaises(ValueError):validate_answer(self.answer,[self.chunk])
    def test_unsupported_can_abstain(self):
        a={'answer':'Insufficient evidence.','insufficient_evidence':True,'findings':[],'missing_evidence':['Purchase price']};self.assertEqual(validate_answer(a,[]),a)
    def test_successful_mock_transport_and_usage(self):
        def fake(body):
            p=json.loads(body);self.assertFalse(p['store']);self.assertNotIn('tools',p)
            return {'status':'completed','usage':{'input_tokens':1000,'output_tokens':100},'output':[{'content':[{'type':'output_text','text':json.dumps(self.answer)}]}]}
        r=live_answer('What is the scope?',[self.chunk],'sk-test',self.ledger,fake)
        self.assertAlmostEqual(r['cost_usd'],.0012);self.assertEqual(self.ledger.status()['held_usd'],0)
    def test_network_failure_retains_reservation_no_retry(self):
        calls=[]
        def broken(body):calls.append(1);raise TimeoutError()
        with self.assertRaises(TimeoutError):live_answer('Question',[self.chunk],'sk-test',self.ledger,broken)
        self.assertEqual(len(calls),1);self.assertGreater(self.ledger.status()['held_usd'],0)
    def test_budget_blocks_before_request(self):
        self.ledger._write({'charged_usd':'2.9999','reservations':{},'calls':0});calls=[]
        with self.assertRaises(BudgetError):live_answer('Question',[self.chunk],'sk-test',self.ledger,lambda b:calls.append(1))
        self.assertEqual(calls,[])
    def test_ledger_persists(self):
        self.ledger.reserve('small');other=BudgetLedger(self.ledger.path);self.assertGreater(other.status()['held_usd'],0)
    def test_concurrent_reservations_stay_within_budget(self):
        def request():
            try:self.ledger.reserve('x'*100000)
            except BudgetError:pass
        threads=[threading.Thread(target=request) for _ in range(50)]
        for t in threads:t.start()
        for t in threads:t.join()
        self.assertLessEqual(self.ledger.status()['held_usd'],3)
    def test_empty_context_does_not_charge(self):
        r=live_answer('unsupported',[],'sk-test',self.ledger);self.assertTrue(r['insufficient_evidence']);self.assertEqual(self.ledger.status()['calls'],0)
    def test_missing_key_does_not_charge(self):
        with self.assertRaises(ValueError):live_answer('question',[self.chunk],'',self.ledger)
        self.assertEqual(self.ledger.status()['calls'],0)

if __name__=='__main__':unittest.main()
