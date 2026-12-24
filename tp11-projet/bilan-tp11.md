# TP11 · React Native avec Expo dans Chrome

## Contrat

POST /v1/predict avec X-API-Key et un corps JSON. Le seuil est strictement supérieur à 0,5. Les formulaires web ont un minimum monétaire de 0,01 MAD.

| Entrée | Type et bornes API | Sortie | Type |
|---|---|---|---|
| montant | réel > 0 et ≤ 1 000 000 | fraude | booléen |
| anciennete | entier 0 à 600 | probabilite | réel |
| freq_24h | entier 0 à 500 | version_modele | chaîne |
| nuit | entier 0 ou 1 | id_requete | chaîne |

## Sites web

| Cas | Flask v1 | Flask v2 observé | Django observé |
|---|---|---|---|
| Benali | modèle local | 0,8899 | 0,8899 |
| -5 | prédiction 0,0011 | montant hors bornes | refus, historique inchangé |
| API arrêtée | autonome | 0,8899 | service indisponible |

Les captures de ces deux sites et de l’administration sont dans captures/. Le contrôle CORS a donné 200 pour localhost:8081 et 8082, puis 400 pour localhost:9999. L’appel Django est corrélé avec le journal par la référence 569702ea.

## Plan de tests et trace

| Cas | Attendu | Observation | Fichier dans captures/ |
|---|---|---|---|
| 1 Benali | verdict et référence | fraude probable, 0,8899, v1.0.0, a8748b73 | mobile-benali.png |
| 2 Montant -5 | rejet | Donnees saisies invalides | mobile-negatif.png |
| 3 Clé incorrecte | refus | Application non autorisee | mobile-cle.png |
| 4 Arrêt du service | indisponibilité | Pas de connexion au service. Django testé séparément avec Uvicorn arrêté | mobile-arret.png et django-sans-api.png |
| 5 Serveur muet | arrêt après délai | Le service ne repond pas, reessayez | mobile-muet.png |
| 6 Sans CORS | refus du navigateur | Pas de connexion au service, OPTIONS 400 | mobile-cors.png et cors.txt |
| 7 Django -5 | aucune insertion | nombre de lignes inchangé | django-negatif.png |
| 8 Mode avion | téléphone uniquement | hors parcours navigateur | sans objet |

Voir aussi mobile-saisie.png et mobile-chargement.png. La référence a8748b73 apparaît dans conteneur.txt à 23:51:08, probabilité 0,8899, durée 281,4 ms. La référence Django 569702ea figure dans journal.txt à 23:42:33, probabilité 0,8899, durée 629 ms. Le test Node a produit c8cd1c79. Le premier appel Node sous charge avait dépassé le délai de huit secondes. Les cinq essais ont ensuite abouti aux résultats attendus en conteneur.

## Réponses

1. Une forêt accepte un nombre négatif et applique ses seuils. Flask v2 contrôle les bornes, Django valide le formulaire et Pydantic protège le contrat de l’API.
2. Flask exige de distribuer le nouveau fichier puis de redémarrer chaque instance. Pour Django, la mise à jour est centralisée dans l’API tant que le contrat reste compatible.
3. models.py définit le stockage, forms.py la validation, views.py l’appel et l’enregistrement, urls.py le routage et admin.py la consultation. L’historique conserve les valeurs saisies et le verdict pour la revue métier. Les traces techniques minimisent les données et conservent la référence.
4. Le navigateur compare protocole, hôte et port. Django appelle depuis le serveur et le client natif échappe à cette politique. Ajouter http://localhost:8090 à ORIGINES_WEB et redémarrer pour une nouvelle page.
5. localhost désigne l’appareil courant. L’émulateur Android joint l’hôte via 10.0.2.2, adresse spéciale absente du navigateur du PC. Flutter peut choisir localhost avec kIsWeb. Sur téléphone utiliser l’adresse LAN du PC et une écoute réseau adaptée.
6. Tester séparément la couche service isole les erreurs HTTP et réseau de l’affichage. Sans délai, un serveur muet laisserait le bouton inactif indéfiniment.
7. Saisie, chargement, résultat et erreur. Pendant l’attente, le bouton désactivé évite les doubles envois.
8. Le port publié, l’adresse, la clé, le contrat JSON et les origines autorisées restent inchangés lors du passage au conteneur.
9. Une clé côté serveur peut rester confidentielle. La clé mobile de démonstration est extractible. Une application publique exige une authentification utilisateur avec jetons courts et révocables, par exemple OAuth avec PKCE.
10. Publier l’API en HTTPS sous un nom de domaine avec certificat reconnu. Utiliser cette URL dans l’application et interdire le trafic en clair.

## Test supplémentaire en conteneur

Le script test_sites.py confirme que la v1 Flask accepte -5 avec une probabilité de 0,0011. La v2 refuse ce montant. Django appelle l’API conteneurisée et conserve la référence 71aec0b1 pour 0,8899. Voir captures/sites.txt. Le test utilise une base éphémère et vérifie que le rejet du montant et une panne du service n’ajoutent aucune ligne. Les deux tests passent.
