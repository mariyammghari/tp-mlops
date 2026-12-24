import sys,subprocess,time,requests
from pathlib import Path
if __name__=='__main__':
    with Path('mesures.txt').open('w') as f:
        for module,n,c,w in [('main',200,1,1),('main_lent',200,1,1),('main',400,20,1),('main',400,20,2)]:
            print(module,w,'worker(s)',file=f,flush=True)
            cmd=[sys.executable,'-m','uvicorn','api.'+module+':app','--port','18510','--workers',str(w),'--log-level','error']
            proc=subprocess.Popen(cmd)
            try:
                url='http://127.0.0.1:18510'
                for _ in range(180):
                    try:
                        if requests.get(url+'/health',timeout=1).ok:break
                    except requests.ConnectionError:pass
                    time.sleep(.5)
                else: raise RuntimeError('démarrage')
                subprocess.run([sys.executable,'tests/charge.py',url+'/v1/predict',str(n),str(c)],check=True,stdout=f)
            finally:
                import psutil
                parent=psutil.Process(proc.pid)
                children=parent.children(recursive=True)
                proc.terminate()
                for child in children:
                    if child.is_running():child.terminate()
                proc.wait()
