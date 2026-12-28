# Virus Zéro — P2

Virus Zéro est un jeu éducatif qui simule un incident viral **fictif** dans un parc
informatique. Il permet de comparer deux décisions de confinement et de justifier la
meilleure à partir d'un journal vérifiable. Aucun réseau réel n'est touché.

Projet réalisé en binôme par **Asma et Ranim**.

## Fonctionnalités

- faire évoluer un parc de postes reliés par un graphe ;
- isoler ou restaurer un poste à un tour choisi ;
- comparer deux décisions dans un duel, avec la même graine ;
- mesurer la disponibilité du service, les postes touchés et les postes isolés ;
- consulter, exporter et rejouer le journal d'une partie ;
- charger, importer ou modifier un scénario fictif ;
- jouer en mode Brouillard, qui cache les infections récentes.

Les décisions sont comparées d'abord sur la disponibilité du service, puis sur le
nombre de postes touchés. En cas d'égalité, on compte les postes restés isolés.

## Installation et lancement

```text
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

L'application est ensuite accessible à l'adresse <http://localhost:8501>.

## Tests

```text
python -m tests.test_moteur
python -m tests.test_parite
```

Le test de parité compare les moteurs Python et JavaScript. Il nécessite Node.js.

## Organisation des dossiers

| Dossier ou fichier | Rôle |
|---|---|
| `app.py` | Point d'entrée de l'application Streamlit |
| `moteur/` | Règles de simulation, analyse et validation des scénarios |
| `ui/` | Pages Streamlit et mini-jeu HTML/CSS/JavaScript |
| `scenarios/` | Scénarios fictifs au format JSON |
| `tests/` | Tests du moteur Python et de la parité JavaScript |
| `docs/` | Principe, architecture et préparation de la validation |
| `.streamlit/` | Configuration Streamlit |
| `requirements.txt` | Dépendances Python |

Les scénarios `entreprise.json` et `hopital.json` sont les deux scénarios de
démonstration. `test_abc.json` est le cas de vérification et `universite.json`
est le scénario de défi.

## Documentation

- [`docs/PRINCIPE.md`](docs/PRINCIPE.md) : sujet, règles et limites du modèle ;
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) : organisation et trajet des données ;
- [`docs/EPREUVE.md`](docs/EPREUVE.md) : préparation de la validation ;
- les fichiers `.md` présents dans chaque dossier : explication de son contenu.
