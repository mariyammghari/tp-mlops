"""Depuis tp11-projet, après export Expo web et construction de fraude-api:tp11."""
import subprocess as sp,time,sys,threading,requests
from functools import partial
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
captures=Path('captures')
captures.mkdir(exist_ok=True)
def docker(*args):
 return sp.check_output(['docker',*args],text=True,stderr=sp.STDOUT).strip()
def start(cors):
 cid=docker('run','-d','-p','127.0.0.1:8000:8000','--env-file','api/.env',*(() if cors else ('-e','ORIGINES_WEB=')),'fraude-api:tp11')
 ids.append(cid)
 for _ in range(120):
  try:
   if requests.get('http://127.0.0.1:8000/health',timeout=2).ok:return cid
  except requests.RequestException:pass
  time.sleep(1)
 raise RuntimeError('API')
ids=[]
web=ThreadingHTTPServer(('127.0.0.1',8081),partial(SimpleHTTPRequestHandler,directory='app_mobile/dist'))
threading.Thread(target=web.serve_forever,daemon=True).start()
muet=sp.Popen([sys.executable,'muet.py'])
try:
 cid=start(True)
 sp.run(['node','essai.mjs'],cwd='app_mobile',check=True)
 with sync_playwright() as pw:
  browser=pw.chromium.launch(channel='chrome',headless=True)
  def page(script=''):
   p=browser.new_page(viewport=dict(width=415,height=850))
   if script:p.add_init_script(script)
   p.goto('http://localhost:8081')
   p.get_by_text('Verifier',exact=True).wait_for()
   return p
  def snap(name):
   p.screenshot(path=captures/('mobile-'+name+'.png'))
   print(name,p.inner_text('body')[-105:],flush=True)
  def check(name,msg):
   p.get_by_text('Verifier',exact=True).click()
   if name=='muet':
    p.wait_for_timeout(500)
    snap('chargement')
   p.get_by_text(msg,exact=False).first.wait_for(timeout=20000)
   snap(name)
  p=page()
  snap('saisie')
  check('benali','0.8899')
  p.locator('input').first.fill('-5')
  check('negatif','Donnees saisies invalides')
  p=page("const req=window.fetch.bind(window);window.fetch=(u,o)=>{if(String(u).includes('/v1/predict'))o.headers['X-API-Key']='cle-perdue';return req(u,o)}")
  check('cle','Application non autorisee')
  docker('stop',cid)
  (captures/'conteneur.txt').write_text(docker('logs',cid),encoding='utf8')
  p=page()
  check('arret','Pas de connexion')
  p=page("const req=window.fetch.bind(window);window.fetch=(u,o)=>req(String(u).replace('localhost:8000','localhost:8998'),o)")
  check('muet','Le service ne repond pas')
  other=start(False)
  p=page()
  check('cors','Pas de connexion')
  (captures/'cors.txt').write_text(docker('logs',other),encoding='utf8')
  browser.close()
finally:
 muet.terminate()
 web.shutdown()
 for cid in ids:docker('rm','-f',cid)
