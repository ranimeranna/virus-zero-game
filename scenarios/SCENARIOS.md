# Dossier scenarios

| Fichier | Usage | Ce qu'il montre |
|---|---|---|
| `entreprise.json` | démo 1 (NovaTech) | propagation aléatoire (0,6), 8 postes |
| `hopital.json` | démo 2 (clinique) | moins de postes touchés ne veut pas dire meilleur |
| `test_abc.json` | cas de vérification de l'énoncé | isoler A contre isoler B |
| `universite.json` | défi | trois chemins vers le serveur, restauration |

## Champs
- `postes`, `liens` : le graphe (2 à 12 postes).
- `patient_zero`, `service` : premier infecté et poste prioritaire.
- `probabilite` (0 à 1), `duree` (tours), `graine`.
- `detection` (facultatif) : premier tour où l'on peut agir.
- `employes`, `entreprise` (facultatifs) : noms affichés.
