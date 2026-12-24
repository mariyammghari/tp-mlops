# TP09 · Déploiement

1. L’image contient le système de fichiers et la commande de lancement. Un conteneur en est une instance avec son propre état. Après édition du code, reconstruire, attribuer un nouveau tag et remplacer l’instance.
2. Les versions figées rendent le chargement du modèle reproductible. Une autre version de scikit-learn peut interpréter différemment les objets sérialisés ou refuser le chargement.
3. Les durées mesurées par valider.py sont exprimées en secondes. Comparer 1.1 et cache2 après préchauffage. Copier les dépendances en premier permet de réutiliser la couche pip. Copier tout le projet avant pip invalide cette couche à chaque modification du code.
4. RUN s’exécute pendant la construction et CMD au lancement. L’écoute sur 0.0.0.0 accepte les connexions sur les interfaces du conteneur. EXPOSE documente le port. Il faut aussi le publier.
5. Le Deployment réconcilie le nombre de répliques et orchestre les versions. Le Service offre une adresse stable et sélectionne les pods étiquetés app=fraude-api. Avec app=fraude, aucun de ces pods ne recevrait le trafic.
6. Le démarrage et le chargement de la forêt précèdent la réussite de /health. Sans sonde, le Service peut envoyer des requêtes trop tôt. La version 2.1 échoue sur le nom du modèle, les anciens pods prêts peuvent continuer à servir.
7. preStop attend cinq secondes avant l’arrêt pour laisser se propager le retrait du pod des points de terminaison et limiter les connexions interrompues. Le retour arrière restaure la révision fonctionnelle.
8. Les observations de déploiement sont consignées dans le journal de validation lorsqu’elles ont effectivement été obtenues.

| Avantage | Indicateur |
|---|---|
| Cohérence | 0,8899 en local pour 2 340, contrôle automatique Docker puis Service |
| Portabilité | sauvegarde et rechargement de la même image par docker save et load |
| Évolutivité | répartition par hôte, 2 puis 4 répliques, remplacement d’un pod et retour à 2 |

Depuis fraude-api, lancer python valider.py sur un cluster kind de TP dédié. Le script utilise un kubeconfig isolé et prépare les versions 2.0 et 2.1 dans un répertoire temporaire.

## Mesures du poste

La requête locale puis Docker et le Service Kubernetes renvoient tous 0,8899. Les traces de déploiement sont dans cluster.txt et les captures de résultats dans coherence.png et replicas.png. Les postes Windows et Docker avaient des horloges décalées. Le script cluster.py a donc lancé kubectl dans le nœud kind avec son certificat local. Les versions ont été construites sur la base 1.0 sans modifier les sources de travail.

Sur deux pods, les deux hôtes ont traité 18 et 10 appels. Après le passage à quatre, les comptes sont 7, 5, 6 et 4. Après suppression du pod terminé par j6vcc, le contrôleur a créé zwl42. Le déploiement est revenu à deux répliques. Pendant la mise à jour vers 2.0, les 89 réponses se répartissent entre trois hôtes, avec zéro erreur. Le suivi complémentaire est dans suivi.txt.

Pendant la tentative 2.1, le client a compté 1 erreur sur 21 intervalles. La révision défectueuse a été annulée et le retour à la 2.0 est confirmé.

Après édition du code, la reconstruction prend 15.22 s avec le bon ordre et 390.24 s avec COPY . . avant pip. La seconde durée comprend les téléchargements et reflète aussi la charge du poste.

## Retour arrière et transport

La commande docker load a confirmé le rechargement de fraude-api:1.0 après export. Le test de la version 2.1 a produit FileNotFoundError sur models/modele.pkl. Au premier essai 141 réponses de la 2.0 et une erreur, puis au second 64 réponses et deux erreurs. Les deux retours arrière ont abouti. Aucun succès ne provient de la version cassée. Le client regroupe les exceptions dans un compteur. Il ne permet pas d’attribuer précisément les erreurs à la sonde ou au délai réseau de deux secondes. La charge simultanée de la machine est un facteur possible. Il faudrait conserver le type des exceptions et mesurer les latences pour trancher. Voir cluster.txt et second-essai.txt.
