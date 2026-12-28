# Dossier moteur

Le cœur du projet, en Python pur : on peut le tester sans interface.

- `simulation.py` : `simuler(scenario, actions)` renvoie `etats` (un instantané par tour),
  `journal` (tour, poste, événement, cause), `chronologie`, `touches`, `disponibilite`, `isoles` (postes encore débranchés à la fin).
- `scenario.py` : refuse un graphe incohérent avec un message clair, ajoute les champs facultatifs.
- `analyse.py` : rôle des postes, meilleures mesures, conclusion justifiée, rejeu d'un export.

Une décision s'écrit `{"t": 2, "action": "isoler", "poste": "B"}`.
