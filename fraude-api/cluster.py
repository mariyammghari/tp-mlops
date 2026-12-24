"""Variante pour le décalage horaire Windows/Docker. Utiliser après kind load de la 1.0."""
from subprocess import run,Popen,PIPE
from pathlib import Path
import sys,time,tempfile,shutil
node='tp-mlops-control-plane'
base=['docker','exec','-i',node,'kubectl','--kubeconfig=/etc/kubernetes/admin.conf']
def k(s,stdin=None,check=True):
 print('$ kubectl',s,flush=True)
 r=run(base+s.split(),input=stdin,stdout=PIPE,text=True,errors='replace',check=check)
 print(r.stdout,flush=True)
 return r.stdout.strip()
def ready():
 k('rollout status deployment/fraude-api --timeout=240s')
 k('get pods')
for f in Path('k8s').glob('*.yaml'):
 k('apply -f -',f.read_text())
ready()
client='run observateur --rm -i --restart=Never --image=fraude-api:1.0 -- python api/client.py '
k('run reference --rm -i --restart=Never --image=fraude-api:1.0 -- python -',"""import json,urllib.request
data=dict(montant=2340,anciennete=30,freq_24h=4,nuit=1)
r=json.load(urllib.request.urlopen(urllib.request.Request('http://fraude-api/predict',json.dumps(data).encode(),{'Content-Type':'application/json'})))
print(r)
assert r['probabilite']==.8899
""")
k(client+'10')
k('scale deployment fraude-api --replicas=4')
ready()
k(client+'10')
pod=k('get pods -l app=fraude-api -o name').splitlines()[0]
k('delete '+pod)
ready()
k('scale deployment fraude-api --replicas=2')
ready()
for tag,sec in [('2.0','40'),('2.1','50')]:
 with tempfile.TemporaryDirectory() as d:
  shutil.copytree('api',Path(d)/'api',ignore=shutil.ignore_patterns('__pycache__'))
  main=Path(d)/'api/main.py'
  s=main.read_text(encoding='utf8').replace('"1.0"',f'"{tag}"')
  if tag=='2.1':s=s.replace('model.pkl','modele.pkl')
  main.write_text(s,encoding='utf8')
  Path(d,'Dockerfile').write_text('FROM fraude-api:1.0\nCOPY api/ ./api/\n')
  run(['docker','build','-t','fraude-api:'+tag,d],check=True)
 run(['kind','load','docker-image','fraude-api:'+tag,'--name','tp-mlops'],check=True)
 print('Client pendant la version',tag,flush=True)
 p=Popen(base+(client+sec).split())
 time.sleep(6)
 k('set image deployment/fraude-api api=fraude-api:'+tag)
 if tag=='2.1':
  k('rollout status deployment/fraude-api --timeout=40s',check=False)
  k('get pods')
  k('logs -l app=fraude-api --tail=4 --prefix=true',check=False)
  k('rollout undo deployment/fraude-api')
 ready()
 k('rollout history deployment/fraude-api')
 assert p.wait()==0
