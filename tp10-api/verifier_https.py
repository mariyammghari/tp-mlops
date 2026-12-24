from pathlib import Path
import subprocess,sys,secrets,time
from dotenv import dotenv_values
import requests
if not Path('.env').exists():
    Path('.env').write_text('API_KEY='+secrets.token_urlsafe(32)+'\n')
if not Path('certs/server.pem').exists():
    Path('certs').mkdir(exist_ok=True)
    subprocess.run([sys.executable,'-m','trustme','-d','certs'],check=True)
server=subprocess.Popen([sys.executable,'-m','uvicorn','api.main_securisee:app','--port','8443','--env-file','.env','--ssl-certfile','certs/server.pem','--ssl-keyfile','certs/server.key'])
url='https://127.0.0.1:8443'
try:
    with requests.Session() as s:
        s.verify='certs/client.pem'
        for _ in range(120):
            try:
                if s.get(url+'/health',timeout=3).ok:break
            except requests.ConnectionError:time.sleep(1)
        data=dict(montant=1800,anciennete=30,freq_24h=4,nuit=1)
        for code,headers in [(401,{}),(200,{'X-API-Key':dotenv_values('.env')['API_KEY']})]:
            r=s.post(url+'/v1/predict',headers=headers,json=data,timeout=15)
            print(url, r.status_code, r.json())
            assert r.status_code==code
        assert r.json()['probabilite']==.8899
finally:
    server.terminate()
    server.wait()
