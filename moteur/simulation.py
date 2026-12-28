"""Le moteur : fait évoluer le parc tour par tour et écrit le journal.

Aucune bibliothèque d'interface ici : ce fichier peut être testé seul.
Les mêmes règles existent en JavaScript dans ui/jeu/moteur.js (pour le jeu) ;
tests/test_parite.py vérifie que les deux donnent exactement le même journal.
"""
import copy
import hashlib


def tirage(graine, t, src, dst):
    """Nombre entre 0 et 1, toujours le même pour (graine, tour, source, cible).

    C'est ce qui permet de rejouer : on n'utilise pas random.random().
    Comme le tirage ne dépend pas des décisions, les essais A et B affrontent
    le même hasard. Seule la décision change.
    """
    n = hashlib.sha256(f"{graine}|{t}|{src}|{dst}".encode()).digest()[:8]
    return int.from_bytes(n, "big") / 2**64


def tous_les_tirages(s):
    """Table des tirages envoyée au jeu : le JavaScript n'invente aucun hasard."""
    return {f"{t}|{x}|{y}": tirage(s["graine"], t, x, y)
            for t in range(1, s["duree"] + 1) for a, b in s["liens"] for x, y in ((a, b), (b, a))}


def voisins(scenario, poste):
    return [b if a == poste else a for a, b in scenario["liens"] if poste in (a, b)]


def poste_neuf():
    return {"infecte": False, "isole": False, "altere": False, "depuis": None}


def simuler(s, actions):
    """Rejoue tout le scénario `s` avec la liste de décisions `actions`.

    Une décision : {"t": 2, "action": "isoler" ou "restaurer", "poste": "B"}
    Ordre dans un tour : décisions -> propagation -> fichiers -> service.
    """
    etat = {p: poste_neuf() for p in s["postes"]}
    journal, touches, bloques, chronologie = [], set(), set(), []
    en_marche = True

    def noter(t, poste, evenement, cause):
        journal.append({"t": t, "poste": poste, "evenement": evenement, "cause": cause})

    def infecter(t, poste, cause):
        etat[poste].update(infecte=True, depuis=t)
        touches.add(poste)
        noter(t, poste, "infecté", cause)

    infecter(0, s["patient_zero"], "patient zéro")
    etats = [copy.deepcopy(etat)]

    for t in range(1, s["duree"] + 1):
        # 1. Décisions de l'utilisateur
        for a in actions:
            if a["t"] != t:
                continue
            if a["action"] == "isoler":
                etat[a["poste"]]["isole"] = True
                noter(t, a["poste"], "isolé", "décision utilisateur")
            else:  # restaurer = réinstaller depuis une sauvegarde saine et rebrancher
                etat[a["poste"]] = poste_neuf()
                noter(t, a["poste"], "restauré", "décision utilisateur")

        # 2. Propagation (un poste ne contamine qu'à partir du tour suivant)
        for src in s["postes"]:
            e = etat[src]
            if not e["infecte"] or e["depuis"] >= t:
                continue
            for dst in voisins(s, src):
                if etat[dst]["infecte"]:
                    continue
                if e["isole"] or etat[dst]["isole"]:
                    if (src, dst) not in bloques:
                        noter(t, dst, "propagation bloquée", f"isolement entre {src} et {dst}")
                        bloques.add((src, dst))
                elif tirage(s["graine"], t, src, dst) < s["probabilite"]:
                    infecter(t, dst, f"propagation depuis {src}")

        # 3. Les fichiers factices d'un poste infecté sont altérés au tour suivant
        for p, e in etat.items():
            if e["infecte"] and not e["altere"] and e["depuis"] < t:
                e["altere"] = True
                noter(t, p, "fichiers altérés", f"infecté au tour {e['depuis']}")

        # 4. Le service prioritaire répond-il pendant ce tour ?
        svc = etat[s["service"]]
        marche = not svc["isole"] and not svc["altere"]
        if marche != en_marche:
            if marche:
                noter(t, s["service"], "service rétabli", "poste restauré")
            else:
                noter(t, s["service"], "service interrompu",
                      "poste isolé" if svc["isole"] else "fichiers altérés")
            en_marche = marche
        chronologie.append({"t": t, "service": marche,
                            "infectes": sum(x["infecte"] for x in etat.values())})
        etats.append(copy.deepcopy(etat))

    ok = sum(c["service"] for c in chronologie)
    return {"etats": etats, "journal": journal, "chronologie": chronologie,
            "touches": len(touches), "isoles": sum(x["isole"] for x in etat.values()),
            "disponibilite": int(100 * ok / s["duree"] + 0.5)}  # arrondi comme en JavaScript
