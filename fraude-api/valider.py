"""Exécuter depuis fraude-api avec Docker Desktop, kind et kubectl."""
from pathlib import Path
from subprocess import run,Popen,PIPE,STDOUT
from tempfile import TemporaryDirectory
import os,shutil,time,requests
os.environ['KUBECONFIG']=str(Path('../.kind-tp9').resolve())
def cmd(s,cwd=None):
 print(s,flush=True)
 r=run(s.split(),cwd=cwd,check=True,stdout=PIPE,text=True,errors='replace')
 print(r.stdout,flush=True)
 return r.stdout.strip()
def benali(port):
 for _ in range(100):
  try:
   r=requests.post(f'http://127.0.0.1:{port}/predict',json=dict(montant=2340,anciennete=30,freq_24h=4,nuit=1),timeout=4)
   print(r.text,flush=True)
   assert r.json()['probabilite']==.8899
   return
  except requests.ConnectionError:time.sleep(1)
 raise RuntimeError('API inaccessible')
with TemporaryDirectory() as tmp:
 d=Path(tmp)
 for f in ['Dockerfile','Dockerfile.mauvais','.dockerignore','requirements.txt']:shutil.copy(f,d)
 for f in ['models','api']:shutil.copytree(f,d/f)
 main=d/'api/main.py'
 source=main.read_text(encoding='utf8')
 for tag,opt in [('1.0',''),('1.1',''),('cache','-f Dockerfile.mauvais'),('cache2','-f Dockerfile.mauvais')]:
  main.write_text(source+'\n# '+tag,encoding='utf8')
  t=time.monotonic()
  cmd(f'docker build {opt} -t fraude-api:{tag} .',d)
  print('Durée',tag,round(time.monotonic()-t,2),flush=True)
 cid=cmd('docker run --rm -d -p 127.0.0.1:18009:8000 fraude-api:1.0')
 try:benali(18009)
 finally:cmd('docker stop '+cid)
 cmd('docker save -o image.tar fraude-api:1.0',d)
 cmd('docker load -i image.tar',d)
 if 'tp-mlops' not in cmd('kind get clusters').splitlines():cmd('kind create cluster --name tp-mlops')
 cmd('kind export kubeconfig --name tp-mlops')
 for tag in ['1.0','2.0','2.1']:
  if tag!='1.0':
   code=source.replace('"1.0"',f'"{tag}"')
   if tag=='2.1':code=code.replace('model.pkl','modele.pkl')
   main.write_text(code,encoding='utf8')
   cmd(f'docker build -t fraude-api:{tag} .',d)
  cmd(f'kind load docker-image fraude-api:{tag} --name tp-mlops')
k='kubectl --context kind-tp-mlops '
def ready():
 cmd(k+'rollout status deployment/fraude-api --timeout=180s')
 cmd(k+'get pods')
cmd(k+'apply -f k8s')
ready()
p=Popen((k+'port-forward service/fraude-api 18009:80').split())
try:benali(18009)
finally:p.terminate()
client=k+'run client --rm -i --restart=Never --image=fraude-api:1.0 -- python api/client.py '
cmd(client+'10')
cmd(k+'scale deployment fraude-api --replicas=4')
ready()
cmd(client+'10')
pod=cmd(k+'get pods -l app=fraude-api -o name').splitlines()[0]
cmd(k+'delete '+pod)
ready()
cmd(k+'scale deployment fraude-api --replicas=2')
ready()
for tag,sec in [('2.0','40'),('2.1','50')]:
 p=Popen((client+sec).split())
 time.sleep(6)
 cmd(k+'set image deployment/fraude-api api=fraude-api:'+tag)
 if tag=='2.1':
  time.sleep(20)
  cmd(k+'get pods')
  cmd(k+'rollout undo deployment/fraude-api')
 ready()
 cmd(k+'rollout history deployment/fraude-api')
 assert p.wait()==0
