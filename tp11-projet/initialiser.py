from pathlib import Path
import secrets
p=Path('api/.env')
if not p.exists():
    p.write_text('API_KEY=cle-app-mobile-tp11\nORIGINES_WEB=http://localhost:8081,http://localhost:8082\nDJANGO_SECRET_KEY='+secrets.token_urlsafe(50)+'\n',encoding='ascii')
    print('Configuration locale de démonstration créée.')
