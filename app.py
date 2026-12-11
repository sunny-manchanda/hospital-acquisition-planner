"""Local-only case explorer. Run: python app.py. Core has no dependencies."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import argparse
import csv
import io
import json
import os
from pathlib import Path
import secrets
import threading
import webbrowser
from urllib.parse import urlparse
from engine import ROOT,Retriever,load_chunks,BudgetLedger,live_answer,plan_rows,readiness,economics,csv_safe

STATE=ROOT/'.runtime'
STATE.mkdir(exist_ok=True)
TOKEN=secrets.token_urlsafe(32)
KEY=os.environ.get('OPENAI_API_KEY','')
CHUNKS=load_chunks();SEARCH=Retriever(CHUNKS)
LEDGER=BudgetLedger(STATE/'budget.json')
MUTEX=threading.Lock()
REFERENCE=json.loads((ROOT/'data'/'reference_issues.json').read_text())
REVIEWS=STATE/'reviews.json'
ALLOWED_STATUS={'Pending','Accepted','Rejected'}

def issues():
    reviews=json.loads(REVIEWS.read_text()) if REVIEWS.exists() else {}
    return [dict(r,**reviews.get(r['id'],{})) for r in REFERENCE]

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass # Never log API keys, questions, or request bodies.
    def host_ok(self):return self.headers.get('Host')==f'127.0.0.1:{self.server.server_port}'
    def send(self,status,body,kind='application/json'):
        raw=json.dumps(body).encode() if kind=='application/json' else body if isinstance(body,bytes) else body.encode()
        self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(raw)))
        self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; connect-src 'self'; img-src 'self' data:")
        self.end_headers();self.wfile.write(raw)
    def do_GET(self):
        if not self.host_ok():return self.send(403,{'error':'Local access only'})
        path=urlparse(self.path).path
        if path=='/':return self.send(200,(ROOT/'web'/'index.html').read_text(encoding='utf-8').replace('__TOKEN__',TOKEN),'text/html; charset=utf-8')
        if path=='/api/state':return self.send(200,{'case':json.loads((ROOT/'data'/'case.json').read_text()),'issues':plan_rows(issues()),'readiness':readiness(issues()),'budget':LEDGER.status(),'connected':bool(KEY),'documents':CHUNKS,'economics':[economics(),economics(7),economics(13)]})
        if path=='/export/issues.csv':
            rows=plan_rows(issues());f=io.StringIO();w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader()
            for r in rows:w.writerow({k:csv_safe('; '.join(v) if isinstance(v,list) else v) for k,v in r.items()})
            return self.send(200,f.getvalue(),'text/csv; charset=utf-8')
        return self.send(404,{'error':'Not found'})
    def do_POST(self):
        global KEY
        origin=f'http://127.0.0.1:{self.server.server_port}'
        if not self.host_ok() or self.headers.get('Origin')!=origin or self.headers.get('X-Session-Token')!=TOKEN:return self.send(403,{'error':'Invalid local session'})
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=12000:raise ValueError('Request too large or empty')
            body=json.loads(self.rfile.read(n));path=urlparse(self.path).path
            if path=='/api/key':
                key=body.get('key','').strip()
                if key and (not key.startswith('sk-') or len(key)>500):raise ValueError('Enter an OpenAI API key, or leave blank to disconnect.')
                KEY=key;return self.send(200,{'connected':bool(KEY)})
            if path=='/api/review':
                iid=body.get('id');status=body.get('status');note=body.get('note','').strip()
                if iid not in {r['id'] for r in REFERENCE} or status not in ALLOWED_STATUS or len(note)>1000:raise ValueError('Invalid review')
                if status!='Pending' and not note:raise ValueError('Add a review rationale. Acceptance is not evidence of resolution.')
                with MUTEX:
                    reviews=json.loads(REVIEWS.read_text()) if REVIEWS.exists() else {}
                    reviews[iid]={'review_status':status,'review_note':note}
                    temp=REVIEWS.with_suffix('.tmp');temp.write_text(json.dumps(reviews,indent=2));os.replace(temp,REVIEWS)
                return self.send(200,{'ok':True})
            if path=='/api/search':
                question=body.get('question','').strip()
                if not 3<=len(question)<=1200:raise ValueError('Enter a question between 3 and 1,200 characters.')
                chunks=SEARCH.search(question)
                if body.get('mode')=='live':
                    if not KEY:raise ValueError('Connect an API key locally first; evidence search works without one.')
                    # Serialize calls to make ledger/caching behavior predictable.
                    with MUTEX:
                        answer=live_answer(question,chunks,KEY,LEDGER)
                        log=STATE/'live_results.jsonl'
                        with log.open('a',encoding='utf-8') as f:f.write(json.dumps({'question':question,'answer':answer,'sources':[c['id'] for c in chunks]})+'\n')
                    return self.send(200,{'mode':'live','sources':chunks,'result':answer,'budget':LEDGER.status()})
                return self.send(200,{'mode':'evidence','sources':chunks,'message':'Retrieved passages only. No generative model was called. Similarity is not proof that the question is answerable.','budget':LEDGER.status()})
            return self.send(404,{'error':'Not found'})
        except ValueError as e:return self.send(400,{'error':str(e)})
        except Exception:
            return self.send(502,{'error':'Live request failed or budget exhausted. Check your key, network, account access and local budget. No automatic retry was sent; uncertain usage remains reserved.'})

def main():
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8765);p.add_argument('--no-browser',action='store_true');args=p.parse_args()
    # One process per project budget; OS lock releases automatically after a crash.
    lockfile=open(STATE/'app.lock','a+b');lockfile.seek(0);lockfile.write(b'0');lockfile.flush();lockfile.seek(0)
    try:
        if os.name=='nt':
            import msvcrt
            msvcrt.locking(lockfile.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl
            fcntl.flock(lockfile,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except OSError:raise SystemExit('This project is already running. Use its open browser tab.')
    server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
    url=f'http://127.0.0.1:{args.port}'
    print('Hospital Acquisition Planner: '+url,flush=True)
    print('Local synthetic demo. API key remains in server memory. Ctrl+C stops.',flush=True)
    if not args.no_browser:webbrowser.open(url)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close();lockfile.close()

if __name__=='__main__':main()
