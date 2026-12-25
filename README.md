# Projet MLOps – Détection de fraude (TP01 à TP11)

Les bilans se trouvent dans bilan-tp08.md, fraude-api/bilan-tp09.md, tp10-api/bilan-tp10.md et tp11-projet/bilan-tp11.md. Les scripts antérieurs et les données sont conservés. Le ZIP contient les modèles nécessaires et exclut les environnements, énoncés, secrets et bases locales.

## Démarrage Windows

Depuis la racine, activer .venv avec .\.venv\Scripts\Activate.ps1. Sur un nouveau poste créer cet environnement avec Python 3.14 et installer les bibliothèques de requirements-tp.txt. Pour les conteneurs utiliser les requirements.txt de chaque image.



## Vérifications complémentaires

Les PNG de résultats des TP09 et TP10 mettent en page les sorties des commandes locales. Les autres captures montrent les widgets et applications en exécution. Les tests Flask et Django en base temporaire se lancent avec python test_sites.py depuis tp11-projet et nécessitent l’image fraude-api:tp11. Les scripts TP08 nécessitent Java pour H2O. Les dépendances des anciens TP AutoML et DVC ne sont pas toutes listées dans requirements-tp.txt.

## XGBoost sur Windows

Avec Docker Desktop et l’image apache/spark:3.5.0 utilisée comme environnement Java, lancer python h2o_linux.py. Le script copie le JAR installé dans .venv dans un conteneur éphémère et lit workflows/transactions.csv. Le port 18124 doit être libre.
**Réalisé par : Mariyam Mghari**

## Présentation du projet

Ce dépôt regroupe les travaux pratiques du module MLOps, du TP01 au TP11, portant sur le développement, l'évaluation, le déploiement et la sécurisation d'un modèle de détection de fraude.
