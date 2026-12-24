# Lancer depuis fraude-api avec l'environnement virtuel du projet actif.
# Copie le modele et ecrit requirements.txt avec TA version de scikit-learn.
$sk = python -c "import sklearn; print(sklearn.__version__)"
Write-Host "scikit-learn d'entrainement :" $sk
New-Item -ItemType Directory -Force models | Out-Null
Copy-Item ..\models\model.pkl models\model.pkl -Force
$req = @"
fastapi==0.162.0
uvicorn==0.54.0
scikit-learn==$sk
pandas==3.1.0
joblib==1.6.0
"@
Set-Content -Encoding ascii requirements.txt $req
Get-Content requirements.txt
dir models
