# TP10 · Service REST

## Mesures

Les mesures sont produites par mesurer.py sur la boucle locale avec les tailles d’essai demandées, en présence d’autres travaux sur la machine. Le débit est arrondi à l’unité. Les valeurs brutes figurent dans mesures.txt.

| Chargement | Clients | Processus | req/s | Médiane en ms | p95 en ms |
|---|---:|---:|---:|---:|---:|
| Au démarrage | 1 | 1 | 7 | 147,7 | 293,7 |
| Par requête | 1 | 1 | 1 | 725,5 | 2 805,5 |
| Au démarrage | 20 | 1 | 3 | 7 971,9 | 9 735,5 |
| Au démarrage | 20 | 2 | 7 | 1 452,1 | 8 540,0 |

## Huit contrôles

Comparaison de conception du brouillon pédagogique et du service sécurisé. Les contrôles exercés sont identifiés dans les résultats des tests. Le brouillon reste réservé à la boucle locale.

| Contrôle | Vérification | Brouillon | Service sécurisé |
|---|---|---|---|
| HTTPS | transport de la clé | HTTP lisible | certificat local vérifié par le client |
| Clé | requête sans autorisation | valeur triviale | secret aléatoire et comparaison constante, 401 |
| Secrets | sources et contexte Docker | secret de démonstration en clair | .env exclu, injection au lancement |
| Validation | nuit=7 | dictionnaire libre | borne et refus 422 |
| Débit | quota dépassé | aucune limite | 60/min par clé et processus, puis 429 |
| Erreurs | panne interne | trace en débogage | 500 générique, données invalides en 422 |
| Privilèges | identité du processus | root par défaut | utilisateur app |
| Journal | contenu des événements | clé et transaction | référence, version, probabilité et durée |

## Réponses

1. Sur montant=abc, Flask renvoie 500. FastAPI répond 422 en localisant le champ et le type attendu. Le développeur peut corriger sa requête.
2. 404 indique un chemin absent, 405 une méthode interdite sur un chemin connu et 422 un corps incompatible avec le schéma.
3. Le rechargement multiplie la médiane par 4,91 (725,5 / 147,7). Le contrat métier reste identique. Un test de charge avec seuil sur le p95 détecterait la régression.
4. Voir les deux lignes à 20 clients. Les processus ont des compteurs indépendants. Deux processus peuvent accepter jusqu’à 120 appels en une minute pour une même clé. Centraliser le quota à la passerelle.
5. La longueur du secret ne protège pas la transmission en clair. Combiner HTTPS avec vérification du certificat et authentification.
6. Appliquer une limitation par adresse et par origine réseau avant l’authentification, puis une temporisation et des alertes sur les 401 répétés.
7. Git et Docker construisent deux ensembles de fichiers indépendants. Exclure .env de chacun et injecter les secrets depuis un gestionnaire dédié en production.
8. Un score plausible pour une nuit codée 7 peut entraîner un blocage injustifié sans aucun signal technique. Une erreur explicite empêche cette décision.
9. Le code traite la clé, les entrées, les erreurs, les quotas locaux et les champs journalisés. Le déploiement assure TLS, l’identité système, la distribution des secrets, la centralisation des quotas et la protection des journaux.

## Éléments vérifiés

Sept tests réussis, dont les cinq tests de contrat. Le test HTTPS vérifie le certificat local, les codes 401 et 200 et la valeur 0,8899. Le conteneur sécurisé utilise app, sans droit d’écriture dans /app/models. Les illustrations reproduisent les sorties des contrôles locaux. Aucun essai d’interception, de recherche de clé par dictionnaire ou d’inondation n’est inclus. Le test du quota fixe temporairement la limite à quatre pour vérifier le passage à 429.
