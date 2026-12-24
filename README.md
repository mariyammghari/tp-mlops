# Détection de fraude · TP08 à TP11

Les bilans se trouvent dans bilan-tp08.md, fraude-api/bilan-tp09.md, tp10-api/bilan-tp10.md et tp11-projet/bilan-tp11.md. Les scripts antérieurs et les données sont conservés. Le ZIP contient les modèles nécessaires et exclut les environnements, énoncés, secrets et bases locales.

## Démarrage Windows

Depuis la racine, activer .venv avec .\.venv\Scripts\Activate.ps1. Sur un nouveau poste créer cet environnement avec Python 3.14 et installer les bibliothèques de requirements-tp.txt. Pour les conteneurs utiliser les requirements.txt de chaque image.

## Provenance

Le jeu du projet utilise des montants à l’échelle 1,3. Conserver 2 340 pour le cas Benali de src/xai_commun.py et du TP09. Pour les TP10 et 11, le modèle est réentraîné avec le générateur donnees.py dans un répertoire séparé, sans modifier data/transactions.csv. Les 5 000 lignes initiales sont dans workflows/transactions.csv. Les deux versions donnent 0,8899 sur leurs montants respectifs. Ne pas exécuter donnees.py dans le projet courant pour régénérer ces données.

## TP08

Consulter reports/xai.txt et les graphiques, MODEL_CARD.md et les deux traces Prefect. Les scripts src/xai_*.py se lancent depuis la racine. Pour MLflow lancer mlflow server --host 127.0.0.1 --port 5000, puis python -X utf8 src/journaliser.py. Arrêter MLflow avant le site Flask. Pour Prefect utiliser le profil ephemeral ou démarrer le serveur configuré. La seconde exécution avec models/model_fuite.pkl data/transactions_fuite.csv doit échouer. Avec Java 17, src/h2o_gbm_windows.py utilise GBM lorsque XGBoost est indisponible. Le script XGBoost d’origine est conservé. Pour Orange voir workflows/README.md.

## TP09

Avec Docker Desktop, kind et kubectl disponibles, depuis fraude-api lancer python valider.py. Le script exerce le cluster local dédié tp-mlops, y compris la suppression d’une réplique et le retour arrière. Ne pas le lancer sur un cluster partagé.

## TP10

Depuis tp10-api exécuter python -m pytest -q, puis python verifier_https.py. Cette commande initialise une clé locale et un certificat de TP puis vérifie TLS. Pour maintenir le service actif utiliser la commande suivante.

    python -m uvicorn api.main_securisee:app --port 8443 --env-file .env --ssl-certfile certs/server.pem --ssl-keyfile certs/server.key

Pour les débits lancer python mesurer.py sur un poste au repos. Le brouillon de démonstration reste hors de l’image sécurisée. Les tests de sécurité se limitent aux contrôles défensifs locaux.

## TP11

Depuis tp11-projet lancer python initialiser.py avant toute autre commande. Pour Expo, Node 24 et npm ci depuis app_mobile puis npm run web. Voir README.md du TP11 pour les ports et les sites. Pour les captures automatiques, Chrome est nécessaire. Avec les ports libres, python verifier.py lance les services de test locaux. Pour le test conteneur, construire fraude-api:tp11 puis exécuter npx expo export --platform web depuis app_mobile et python verifier_mobile.py depuis tp11-projet. La clé embarquée est publique et réservée à la démonstration locale.

## Vérifications complémentaires

Les PNG de résultats des TP09 et TP10 mettent en page les sorties des commandes locales. Les autres captures montrent les widgets et applications en exécution. Les tests Flask et Django en base temporaire se lancent avec python test_sites.py depuis tp11-projet et nécessitent l’image fraude-api:tp11. Les scripts TP08 nécessitent Java pour H2O. Les dépendances des anciens TP AutoML et DVC ne sont pas toutes listées dans requirements-tp.txt.

## XGBoost sur Windows

Avec Docker Desktop et l’image apache/spark:3.5.0 utilisée comme environnement Java, lancer python h2o_linux.py. Le script copie le JAR installé dans .venv dans un conteneur éphémère et lit workflows/transactions.csv. Le port 18124 doit être libre.
