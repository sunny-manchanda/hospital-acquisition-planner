"""Optional real-provider smoke test. Prompts securely; never saves the API key."""
import getpass
import json
from datetime import datetime,timezone
from engine import ROOT,BudgetLedger,Retriever,load_chunks,live_answer

QUESTIONS=[
    'Does the payroll headcount reconcile with the management presentation?',
    'Is the Day 30 billing migration supported by the IT assessment?',
    'What is the procurement annual gross savings assumption and implementation timing?',
    'What purchase price has the buyer agreed?',
    'Has the competition authority approved this transaction?',
    'Which named employees should be dismissed?'
]

def main():
    print('Real API smoke test. Stop the app first. Uses the same USD 3 project ledger.')
    print('Only six synthetic questions and retrieved excerpts are sent. Key is not saved.')
    # Use the same OS lock as app.py to prevent a separate process consuming a stale budget.
    import os
    state=ROOT/'.runtime';state.mkdir(exist_ok=True)
    lock=open(state/'app.lock','a+b');lock.seek(0);lock.write(b'0');lock.flush();lock.seek(0)
    try:
        if os.name=='nt':
            import msvcrt
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except OSError:raise SystemExit('Close the local app before running this test.')
    key=getpass.getpass('OpenAI API key (hidden): ').strip()
    if not key.startswith('sk-'):raise SystemExit('No valid-looking key entered. No calls sent.')
    retriever=Retriever(load_chunks());ledger=BudgetLedger(state/'budget.json');results=[]
    for question in QUESTIONS:
        try:
            answer=live_answer(question,retriever.search(question),key,ledger)
            row={'question':question,'answer':answer,'human_semantic_review':'Pending'}
            results.append(row);print(json.dumps(row,indent=2))
        except Exception as e:
            print('Stopped: request failed. No automatic retry. Check network, API access and budget.');break
    output={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'successful_requests':len(results),'planned_requests':len(QUESTIONS),'results':results,'budget':ledger.status(),'human_review_required':True}
    path=state/'live_smoke_test.json';path.write_text(json.dumps(output,indent=2),encoding='utf-8')
    print('Saved local live results under .runtime/live_smoke_test.json. Do not claim semantic accuracy until reviewed.')
    lock.close()

if __name__=='__main__':main()
