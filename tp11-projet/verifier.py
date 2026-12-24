from concurrent.futures import ThreadPoolExecutor
import sys,subprocess,time,os,requests,secrets
from pathlib import Path
from playwright.sync_api import sync_playwright
from dotenv import load_dotenv
load_dotenv('api/.env')
os.environ['API_URL']='http://127.0.0.1:8000/v1/predict'
os.environ['DJANGO_SETTINGS_MODULE']='banque.settings'
sys.path.insert(0,str(Path('web_django').resolve()))
import django
django.setup()
from django.contrib.auth import get_user_model
from django.test import Client
from fraude.models import Verification
out=Path('captures')
out.mkdir(exist_ok=True)
log=open(out/'journal.txt','w')
procs=[]
def launch(cwd,*args):
 p=subprocess.Popen([sys.executable,*args],cwd=cwd,stdout=log,stderr=log)
 procs.append(p)
 return p
def wait(port,path='/'):
 for _ in range(150):
  try:
   if requests.get(f'http://127.0.0.1:{port}'+path,timeout=2).ok:return
  except requests.RequestException: pass
  time.sleep(1)
 raise RuntimeError(port)
try:
 api=launch('api','-m','uvicorn','api.main:app','--port','8000')
 launch('.','muet.py')
 launch('.','-m','flask','--app','web_flask/app','run','--port','5000')
 launch('web_django','manage.py','runserver','8080','--noreload')
 wait(8000,'/health')
 subprocess.run([sys.executable,'verifier_cors.py'],cwd='api',check=True)
 subprocess.run(['node','essai.mjs'],cwd='app_mobile',check=True)
 wait(5000)
 wait(8080)
 with sync_playwright() as pw:
  b=pw.chromium.launch(channel='chrome',headless=True)
  page=b.new_page(viewport={'width':970,'height':800})
  def snap(name):
   page.screenshot(path=out/(name+'.png'),full_page=True)
   print(name,page.locator('body').inner_text()[-150:],flush=True)
  def submit(site,amount,name):
   page.goto('http://127.0.0.1:'+('5000' if site=='flask' else '8080'))
   for k,v in dict(montant=amount,anciennete=30,freq_24h=4).items():page.fill(f'[name={k}]',str(v))
   if site=='django':page.check('[name=nuit]')
   page.eval_on_selector('form','f=>f.noValidate=true')
   with page.expect_navigation():page.click('button')
   snap(site+'-'+name)
  for site in ['flask','django']:
   submit(site,1800,'benali')
   assert '0.8899' in page.inner_text('body').replace(',','.')
   count=ThreadPoolExecutor(1).submit(Verification.objects.count).result()
   submit(site,-5,'negatif')
   assert ThreadPoolExecutor(1).submit(Verification.objects.count).result()==count
  
  def session():
   u=get_user_model().objects.create_superuser('demo_'+secrets.token_hex(4),password=None)
   c=Client()
   c.force_login(u)
   return c.cookies['sessionid'].value
  cookie=ThreadPoolExecutor(1).submit(session).result()
  page.context.add_cookies([dict(name='sessionid',value=cookie,url='http://127.0.0.1:8080')])
  page.goto('http://127.0.0.1:8080/admin/fraude/verification/')
  snap('administration')
  api.terminate()
  api.wait()
  for site in ['flask','django']:submit(site,1800,'sans-api')
  b.close()
finally:
 for p in procs:
  if p.poll() is None:p.terminate()
 log.close()
