# VirusZéro
Simulation fictive de confinement d'un virus. Aucun réseau réel n'est touché.

## Lancer
    python -m pip install -r requirements.txt
    python -m streamlit run app.py

## Tester
    python -m tests.test_moteur

## Rejouer avec la graine
Même scénario, mêmes actions et même graine donnent le même journal.

## Comparer
1. Page Réseau : préparer la décision A, puis la décision B.
2. Page Comparaison : la disponibilité du service passe avant le nombre de postes touchés.
3. Page Journal : exporter les deux journaux.

## Règles du modèle
- Un poste infecté peut contaminer ses voisins à partir du tour suivant.
- Ses fichiers factices sont altérés au tour suivant.
- Le service tombe si son poste est isolé ou ses fichiers altérés.
