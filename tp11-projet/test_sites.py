"""Depuis tp11-projet, python test_sites.py. Base de tests éphémère."""
import os,sys,time,subprocess,requests
from pathlib import Path
from django import setup
from django.test.runner import DiscoverRunner
from django.test import TestCase,override_settings
sys.path.insert(0,str(Path('web_django').resolve()))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','banque.settings')
setup()
from fraude.models import Verification
from web_flask import app_v1,app
body=dict(montant=1800,anciennete=30,freq_24h=4,nuit=1)
@override_settings(API_URL='http://127.0.0.1:18011/v1/predict')
class Sites(TestCase):
    def test_flask(self):
        for mod in [app_v1,app]:
            c=mod.app.test_client()
            assert b'0.8899' in c.post('/',data=body).data
            res=c.post('/',data=dict(body,montant=-5))
            assert (b'Valeur hors bornes' in res.data)==(mod is app)
            print(mod.__name__,res.data.decode().split('</form>')[-1].strip()[:110])
    def test_django(self):
        r=self.client.post('/',body)
        row=Verification.objects.get()
        self.assertEqual(row.probabilite,.8899)
        self.assertContains(r,row.id_requete)
        print('Django',row.id_requete,row.probabilite)
        self.client.post('/',dict(body,montant=-5))
        self.assertEqual(Verification.objects.count(),1)
        with override_settings(API_URL='http://127.0.0.1:8999/v1/predict'):
            self.assertContains(self.client.post('/',body),'indisponible')
        self.assertEqual(Verification.objects.count(),1)
if __name__=='__main__':
    cid=subprocess.check_output(['docker','run','--env-file','api/.env','-d','-p','127.0.0.1:18011:8000','fraude-api:tp11'],text=True).strip()
    try:
        for _ in range(120):
            try:
                if requests.get('http://127.0.0.1:18011/health',timeout=2).ok:break
            except requests.ConnectionError:pass
            time.sleep(1)
        raise SystemExit(DiscoverRunner(verbosity=2).run_tests(['__main__.Sites']))
    finally:
        subprocess.run(['docker','logs',cid])
        subprocess.run(['docker','rm','-f',cid])
