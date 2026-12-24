"""TP08 : H2O XGBoost dans un environnement Linux, avec le jar de .venv."""
from pathlib import Path
import h2o,subprocess,time,requests
jar=Path(h2o.__file__).parent/'backend/bin/h2o.jar'
def docker(*args):
    return subprocess.check_output(['docker',*args],text=True).strip()
port='18124'
cid=docker('create','-p',f'127.0.0.1:{port}:{port}','--entrypoint','java','apache/spark:3.5.0',
           '-Xmx1g','-jar','/tmp/h2o.jar','-port',port,'-nthreads','2','-name','tp08xgb')
try:
    docker('cp',str(jar),cid+':/tmp/h2o.jar')
    docker('start',cid)
    for _ in range(150):
        try:
            if requests.get('http://127.0.0.1:'+port+'/3/Cloud',timeout=3).ok:break
        except requests.RequestException: pass
        time.sleep(2)
    else:raise RuntimeError(docker('logs','--tail','5',cid))
    from src.h2o_reference import expliquer
    expliquer(port)
    h2o.connection().close()
finally:
    docker('rm','-f',cid)
