"""Vérifie que le moteur du jeu (JavaScript) et celui de Python écrivent le même journal.

Nécessite Node.js. Lancer avec : python -m tests.test_parite
"""
import json
import random
import shutil
import subprocess

from moteur.scenario import lire
from moteur.simulation import simuler, tous_les_tirages

SCRIPT = """
const M = require('./ui/jeu/moteur.js');
const cas = JSON.parse(require('fs').readFileSync(0, 'utf8'));
console.log(JSON.stringify(cas.map(c => M.simuler(c.cfg, c.actions))));
"""


def test_parite(essais=300):
    alea = random.Random(0)
    cas = []
    for i in range(essais):
        s = lire(f"scenarios/{['entreprise', 'hopital', 'test_abc'][i % 3]}.json")
        s["graine"] = alea.randrange(10_000)
        s["probabilite"] = alea.choice([0.3, 0.6, 1.0])
        actions = [{"t": alea.randint(1, s["duree"]), "action": alea.choice(["isoler", "restaurer"]),
                    "poste": alea.choice(s["postes"])} for _ in range(alea.randint(0, 6))]
        actions.sort(key=lambda a: a["t"])
        cas.append({"scenario": s, "cfg": {**s, "tirages": tous_les_tirages(s)}, "actions": actions})
    sortie = subprocess.run(["node", "-e", SCRIPT], input=json.dumps(cas), capture_output=True,
                            text=True, encoding="utf-8", check=True).stdout
    for c, js in zip(cas, json.loads(sortie)):
        py = simuler(c["scenario"], c["actions"])
        for champ in ("journal", "touches", "disponibilite", "isoles"):
            assert js[champ] == py[champ], (champ, c["scenario"]["entreprise"], c["actions"], js[champ], py[champ])
    return essais


if __name__ == "__main__":
    if shutil.which("node"):
        print(f"Python et JavaScript donnent le même journal sur {test_parite()} parties")
    else:
        print("Node.js n'est pas installé : test ignoré")
