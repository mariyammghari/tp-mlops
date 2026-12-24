# Fiche modele - detection-fraude (foret du TP 3)

## Usage prevu
Signaler une transaction pour verification humaine. Le client recoit une raison et un contrefactuel.

## Usages exclus
Blocage definitif sans revue humaine (loi 09-08, art. 11). Octroi de credit.

## Donnees
transactions.csv, 5 000 lignes, 11,4 % de fraudes, version DVC du TP 4.

## Performances (test, 1 250 transactions)
F1 0.8636 - precision 0.8769 - rappel 0.8507.

## Explicabilite
SHAP (TreeExplainer) par decision ; graphiques globaux journalises dans MLflow.
Variables les plus influentes : montant, puis anciennete, nuit, freq_24h.

## Equite (groupe A/B fictif du TP)
Fausses alertes : A 1,08 % ; B 2,13 %. Variable proxy identifiee : anciennete.

## Alternatives interpretables mesurees
Logistique + log(montant) : F1 0.8593. EBM : F1 0.8538.

## Limites connues
- Donnees d'entrainement limitees (5 000 lignes, 11,4 % de fraudes) : le modele peut mal generaliser a de nouveaux schemas de fraude.
- Seulement 4 variables (montant, anciennete, freq_24h, nuit) : pas de contexte (lieu, appareil, beneficiaire).
- Ecart de fausses alertes entre groupes (B 2,13 % contre A 1,08 %) via la variable proxy anciennete : a surveiller et a corriger avant mise en production.
- Explications locales approchees (LIME) instables : on ne communique que les contributions stables (montant, nuit).
- Groupe A/B fictif : l'equite reelle doit etre mesuree sur des donnees reelles.
- Pas de suivi de la derive des donnees en production.

## Revue
Auteurs : Mariyam Mghari et binome - revue prevue dans 6 mois.
