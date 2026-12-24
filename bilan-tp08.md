# TP08 · Pourquoi la transaction est-elle signalée ?

La version de travail des données multiplie les montants par 1,3. Le paiement de référence de 1 800 MAD correspond donc à 2 340 dans la forêt existante. Les résultats Python proviennent de la sortie conservée dans reports. Les captures Orange et les contributions XGBoost sont issues des essais locaux.

| Outil | P | Deux effets principaux | Échelle et méthode | Code |
|---|---:|---|---|---|
| Forêt et TreeSHAP | 0,8899 | nuit +0,3577, montant +0,3555 | probabilité, décomposition exacte | Python |
| LIME, 2 000 voisins, graine 3 | 0,8899 | montant +0,455, nuit +0,205 | règles locales approchées | Python |
| EBM | 0,984 | montant +5,68, nuit +4,36 | log-cote additive exacte avant arrondi | Python |
| Orange Explain, mesure | 0,91 | montant +0,38, nuit +0,35 | SHAP, fond échantillonné | interface |
| H2O XGBoost, mesure | 0,975 | nuit +3,384, montant +3,023 | log-cote, contributions des arbres | Python |

1. « Madame Benali, le paiement a été signalé principalement en raison de son montant élevé et de son horaire nocturne. À caractéristiques identiques, en journée, le risque estimé serait passé de 89 % à environ 10 %. » Il s’agit d’une simulation. Atteindre 92 mois d’ancienneté n’est pas réalisable au moment de la décision.
2. MDI classe montant, ancienneté, fréquence, nuit. La permutation échange fréquence et ancienneté. SHAP place nuit devant fréquence. Une variable binaire propose peu de coupures et peut recevoir peu de gain cumulé (0,093). La permutation mesure la baisse de F1 (0,193) quand on rompt aussi ses interactions. Les unités diffèrent.
3. Le montant et la nuit restent positifs sur dix essais. L’ancienneté à 500 voisins et la fréquence à 2 000 changent de signe. Ne communiquer que des effets robustes aux graines, au voisinage et cohérents avec SHAP. Les dix lignes figurent dans reports/xai.txt.
4. Le statut de l’enquête domine la permutation (0,754). Disponible après la transaction, il révèle une partie de la cible. Le saut de F1 de 0,8636 à 0,9323 impose de contrôler les dates de disponibilité.
5. Pour un blocage contestable, je privilégie la logistique avec logarithme du montant, plus facile à auditer pour un écart de F1 de 0,0043. Je vérifierais le rappel et le coût des faux positifs au seuil retenu, avec revue humaine.
6. Le groupe B contient davantage de comptes récents. L’ancienneté sert indirectement d’indicateur du groupe. Je surveillerais l’écart de taux de faux positifs parmi les clients honnêtes, avec une borne minimale de rappel.

| Groupe | Alertes | Faux positifs | Rappel |
|---|---:|---:|---:|
| A | 7,83 % | 1,08 % | 84,62 % |
| B | 15,06 % | 2,13 % | 85,51 % |

7. Fixer le dossier, la classe et le fond de comparaison, regrouper les colonnes indicatrices, comparer signes et rangs. Pour H2O, appliquer la sigmoïde à la somme avec la constante, jamais séparément à chaque terme.
8. La part dominante vaut 0,754 / 1,186 = 63,6 % sur les valeurs arrondies. Le contrôle de concentration reste utile même si une variable est admise par erreur. Une colonne renommée hors liste reste également interdite.
9. Conserver la transaction et ses unités sous accès contrôlé, l’horodatage, la version DVC, le modèle, le commit, les versions des bibliothèques, la base SHAP, les contributions, le seuil et la fiche MLflow. Le score seul ne permet pas de reproduire le calcul.


## H2O Windows

Le moteur de cette installation a écarté XGBoost. Le meilleur GBM de la recherche donne 0,968. Montant +4,407 et nuit +3,648 dominent en log-cote. Voir reports/h2o.txt et reports/h2o_gbm.png. Le calcul XGBoost a ensuite été réalisé séparément sous Linux.

## Analyse Orange

Sur 3 750 transactions d’apprentissage et 1 250 de contrôle, la forêt reproductible de 100 arbres donne 0,91483. Sur cinq permutations, les pertes d’AUC sont d’environ 0,275 pour le montant, 0,094 pour la nuit, 0,083 pour la fréquence et 0,058 pour l’ancienneté. Le nuage SHAP fait ressortir le montant et la courbe ICE montre une hausse moyenne du risque avec des profils individuels distincts. La valeur de base est 0,11. Le montant apporte +0,38, les deux indicatrices de nuit environ +0,18 et +0,17, l’ancienneté +0,09. Les arrondis expliquent les écarts de somme. La modalité nuit est décomposée en deux colonnes. Le découpage et le nombre d’arbres diffèrent de la forêt Python, mais les deux principaux facteurs sont les mêmes. Voir les quatre captures dans workflows/.

## Vérification MLflow

La base locale contient une exécution terminée xai-foret-v1 (6c8bdb8f1701489b88845d91b4873232), avec F1 = 0,8636 et écart des taux de fausses alertes = 0,0105. Les deux exécutions Prefect sont documentées dans reports/prefect_normal.txt et reports/prefect_fuite.txt. Le refus de statut_enquete est le comportement attendu.

## Contrôle XGBoost sous Linux

Le serveur Java H2O Linux a été exécuté en conteneur avec les données initiales et le client Python du projet. Les log-cotes se somment avec le biais avant application de la sigmoïde. La figure est dans reports/h2o_shap.png.

```
modele explique : XGBoost_2_AutoML_1_20261225_00814
  variable  scaled_importance
   montant              1.000
anciennete              0.533
  freq_24h              0.487
      nuit              0.285
Mme Benali (log-cote) : {'montant': 3.023, 'anciennete': 0.456, 'freq_24h': -0.723, 'nuit': 3.384, 'BiasTerm': -2.463}
P(fraude) = 0.975
graphique ecrit
```
