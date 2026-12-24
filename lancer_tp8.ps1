# Lance les scripts du TP 8 (partie A) dans l'ordre et garde tout dans reports\sortie_tp8.txt
# A lancer depuis le dossier tp-mlops, environnement .venv active, serveur MLflow demarre.
$ErrorActionPreference = 'Continue'
New-Item -ItemType Directory -Force reports | Out-Null
$sortie = 'reports\sortie_tp8.txt'
'TP 8 - sorties des scripts' | Set-Content -Encoding ascii $sortie
$scripts = @('xai_importance', 'xai_pdp', 'xai_local', 'xai_global', 'xai_lime',
             'contrefactuel', 'fuite', 'lisibles', 'ebm_monotonie', 'equite')
foreach ($s in $scripts) {
    "`n===== $s =====" | Tee-Object -FilePath $sortie -Append
    python "src\$s.py" 2>&1 | Where-Object { $_ -notmatch 'Warning|warn' } | Tee-Object -FilePath $sortie -Append
}
"`n===== journaliser =====" | Tee-Object -FilePath $sortie -Append
python src\journaliser.py 2>&1 | Tee-Object -FilePath $sortie -Append
Write-Host "`nTermine. Toutes les sorties sont dans $sortie"
