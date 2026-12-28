"""Charger et vérifier un scénario (le graphe des machines)."""
import json


def _exiger(condition, message):
    if not condition:
        raise ValueError(message)


def verifier(x):
    """Complète les champs facultatifs et refuse un scénario incohérent."""
    for champ in ("postes", "liens", "patient_zero", "service", "probabilite", "duree", "graine"):
        _exiger(champ in x, f"Champ manquant : {champ}")
    x.setdefault("entreprise", "Mon entreprise")
    x.setdefault("employes", {})
    x.setdefault("detection", 1)  # premier tour où l'on peut agir
    noms = x["postes"]
    _exiger(2 <= len(noms) <= 12, "Il faut entre 2 et 12 postes.")
    _exiger(len(set(noms)) == len(noms), "Deux postes ont le même nom.")
    _exiger(all("|" not in str(n) for n in noms), "Le caractère | est interdit dans un nom de poste.")
    _exiger(all(len(l) == 2 and l[0] != l[1] and set(l) <= set(noms) for l in x["liens"]),
            "Un lien est incorrect.")
    _exiger(x["patient_zero"] in noms, "Choisis le patient zéro.")
    _exiger(x["service"] in noms, "Choisis le poste du service prioritaire.")
    x["duree"], x["graine"], x["detection"] = int(x["duree"]), int(x["graine"]), int(x["detection"])
    x["probabilite"] = float(x["probabilite"])
    _exiger(1 <= x["duree"] <= 30, "La durée doit être entre 1 et 30 tours.")
    _exiger(0 <= x["probabilite"] <= 1, "La probabilité doit être entre 0 et 1.")
    _exiger(1 <= x["detection"] <= x["duree"], "Le tour d'alerte doit être dans la durée.")
    return x


def lire(chemin):
    with open(chemin, encoding="utf-8") as f:
        return verifier(json.load(f))
