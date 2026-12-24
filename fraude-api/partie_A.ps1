# Etapes 6 a 8 : construire, lancer, tester, observer, nettoyer (depuis fraude-api)
$sortie = "sortie_tp9_A.txt"
"" | Set-Content -Encoding ascii $sortie
function Log($t) { $t | Tee-Object -FilePath $sortie -Append }
Log "== docker build =="
docker build -t fraude-api:1.0 . 2>&1 | Tee-Object -FilePath $sortie -Append
docker images fraude-api 2>&1 | Tee-Object -FilePath $sortie -Append
Log "== docker run =="
docker rm -f fraude 2>$null | Out-Null
docker run -d --name fraude -p 8000:8000 fraude-api:1.0 2>&1 | Tee-Object -FilePath $sortie -Append
Start-Sleep -Seconds 5
docker ps 2>&1 | Tee-Object -FilePath $sortie -Append
Log "== health =="
Invoke-RestMethod http://localhost:8000/health | Out-String | Tee-Object -FilePath $sortie -Append
Log "== predict Benali (2340 = 1800 de l'enonce, echelle x1.3) =="
$corps = '{"montant": 2340, "anciennete": 30, "freq_24h": 4, "nuit": 1}'
Invoke-RestMethod -Method Post -Uri http://localhost:8000/predict -ContentType "application/json" -Body $corps | Out-String | Tee-Object -FilePath $sortie -Append
Log "== requete incomplete (attendu 422) =="
try { Invoke-RestMethod -Method Post -Uri http://localhost:8000/predict -ContentType "application/json" -Body '{"montant": 2340, "anciennete": 30, "freq_24h": 4}' }
catch { $_.Exception.Response.StatusCode.value__ | Tee-Object -FilePath $sortie -Append }
Log "== etape 8 : observer =="
docker logs fraude 2>&1 | Tee-Object -FilePath $sortie -Append
docker exec fraude python -c "import sklearn; print(sklearn.__version__)" 2>&1 | Tee-Object -FilePath $sortie -Append
docker exec fraude ls /app /app/models 2>&1 | Tee-Object -FilePath $sortie -Append
docker stats --no-stream fraude 2>&1 | Tee-Object -FilePath $sortie -Append
docker stop fraude | Out-Null
docker ps -a 2>&1 | Tee-Object -FilePath $sortie -Append
docker rm fraude | Out-Null
Log "Termine. Sorties dans $sortie"
