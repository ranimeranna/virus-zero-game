# Architecture du code

## Langages
- **Python** : le moteur, l'analyse, les pages (avec Streamlit).
- **JavaScript, HTML, CSS** : le mini-jeu et les animations (dessinées sur un `<canvas>`).
- **JSON** : les scénarios.

## Vue d'ensemble
    app.py                 point d'entrée : déclare les 5 pages
    moteur/                les règles (Python pur, sans interface)
      simulation.py        fait avancer le parc et écrit le journal
      scenario.py          charge et vérifie un graphe
      analyse.py           rôles, meilleures mesures, justification, rejeu
    ui/                    tout ce qui s'affiche
      vues/                une page Streamlit par fichier
      etat.py              scénario et essais gardés en mémoire
      composant.py         pont Python <-> JavaScript
      style.py             style des pages
      jeu/                 jeu, duel et animation d'accueil
    scenarios/             les graphes
    tests/                 vérifications automatiques

## Le trajet des données
1. La page **Mission** envoie au jeu le scénario et la table des tirages calculée en Python.
2. Le joueur isole ou restaure ; le jeu avance avec `ui/jeu/moteur.js`.
3. À la fin, le jeu renvoie seulement la **liste des décisions**.
4. Python rejoue ces décisions avec `simuler()` : c'est le **journal officiel**.
5. Les pages **Duel** et **Journal** utilisent uniquement les résultats Python.

## Pourquoi deux moteurs ?
Le jeu doit réagir immédiatement au clic, sans recharger la page : il lui faut les règles en
JavaScript. Le risque est que les deux versions divergent. `tests/test_parite.py` joue 300
parties avec les deux et compare les journaux. Ce test a détecté un écart réel d'arrondi
(62,5 % donnait 62 en Python et 63 en JavaScript), corrigé depuis.

**Si on change une règle, il faut la changer dans les deux fichiers et relancer le test.**

## Fonctions à savoir expliquer
| Fonction | Rôle |
|---|---|
| `tirage()` | hasard reproductible avec SHA-256 |
| `simuler()` | la boucle des tours, renvoie journal et mesures |
| `roles()` | cherche si un poste est le seul passage vers d'autres (parcours de graphe) |
| `meilleures_mesures()` | essaie tous les isolements de 0, 1 ou 2 postes |
| `justifier()` | compare les deux journaux et trouve le premier tour différent |
| `verifier_rejeu()` | rejoue un journal exporté et compare |
