"""Analyser les résultats : rôle des postes, meilleure mesure, justification, rejeu."""
from itertools import combinations

from moteur.simulation import simuler, voisins


def note(resultat):
    """Règle de décision : 1. le service, 2. les postes touchés (les deux critères de l'énoncé),
    puis, à égalité seulement, 3. les postes restés isolés à la fin (notre ajout)."""
    return (resultat["disponibilite"], -resultat["touches"], -resultat["isoles"])


def isoler_au_tour(postes, t):
    return [{"t": t, "action": "isoler", "poste": p} for p in postes]


def _accessibles(s, depart, retire):
    vus, pile = {depart}, [depart]
    while pile:
        for v in voisins(s, pile.pop()):
            if v != retire and v not in vus:
                vus.add(v)
                pile.append(v)
    return vus


def roles(s):
    """Pour chaque poste : à quoi il sert dans le graphe et ce que donne son isolement."""
    zero, t = s["patient_zero"], s.get("detection", 1)
    lignes = []
    for p in s["postes"]:
        description = []
        if p == zero:
            description.append("patient zéro")
        if p == s["service"]:
            description.append("assure le service")
        if p != zero:
            proteges = [q for q in s["postes"]
                        if q != p and q in _accessibles(s, zero, None) and q not in _accessibles(s, zero, p)]
            if proteges:
                description.append("seul passage vers " + ", ".join(proteges))
            elif len(voisins(s, p)) <= 1:
                description.append("bout de chaîne")
            else:
                description.append("intermédiaire contournable")
        r = simuler(s, isoler_au_tour([p], t))
        lignes.append({"poste": p, "rôle": " ; ".join(description),
                       "service (%)": r["disponibilite"], "postes touchés": r["touches"]})
    return sorted(lignes, key=lambda l: (-l["service (%)"], l["postes touchés"]))


def meilleures_mesures(s, maximum=2, combien=5):
    """Teste « ne rien faire » et tous les isolements de 1 à `maximum` postes au tour d'alerte."""
    t = s.get("detection", 1)
    essais = []
    for k in range(maximum + 1):
        for groupe in combinations(s["postes"], k):
            r = simuler(s, isoler_au_tour(groupe, t))
            essais.append((note(r), -k, groupe, r))
    essais.sort(key=lambda e: (e[0], e[1]), reverse=True)
    return [{"isoler": " + ".join(g) or "rien", "service (%)": r["disponibilite"],
             "postes touchés": r["touches"], "isolés à la fin": r["isoles"]} for _, _, g, r in essais[:combien]]


def _phrase(e):
    return f"tour {e['t']} : poste {e['poste']}, {e['evenement']} ({e['cause']})"


def differences(a, b):
    """Événements présents dans un journal et absents de l'autre, dans l'ordre du temps."""
    lignes = [{"essai": nom, **e} for nom, x, y in (("A", a, b), ("B", b, a))
              for e in x["journal"] if e not in y["journal"]]
    return sorted(lignes, key=lambda e: e["t"])


def justifier(s, a, b):
    """Construit une conclusion à partir des deux journaux, pas seulement des totaux."""
    res = {"A": a, "B": b}
    diff = differences(a, b)
    gagnant = None if note(a) == note(b) else ("A" if note(a) > note(b) else "B")
    preuves = []
    if diff:
        t = diff[0]["t"]
        preuves.append(f"Les deux histoires se séparent au tour {t}.")
        for nom in "AB":
            premiers = [e for e in diff if e["essai"] == nom and e["t"] == t]
            if premiers:
                preuves.append(f"Essai {nom}, {_phrase(premiers[0])}.")
    for nom in "AB":
        coupures = [e for e in res[nom]["journal"] if e["evenement"] == "service interrompu"]
        if coupures:
            preuves.append(f"Essai {nom}, le service tombe au {_phrase(coupures[0])}.")
        else:
            preuves.append(f"Essai {nom}, le service {s['service']} n'est jamais interrompu.")

    alerte = None
    if gagnant:
        perdant = "B" if gagnant == "A" else "A"
        g, p = res[gagnant], res[perdant]
        if p["touches"] <= g["touches"] and g["disponibilite"] > p["disponibilite"]:
            compte = (f"les deux essais en touchent {p['touches']}" if p["touches"] == g["touches"] else
                      f"l'essai {perdant} en touche {p['touches']} contre {g['touches']}")
            alerte = (f"Compter seulement les postes touchés serait trompeur : {compte}, "
                      f"mais l'essai {perdant} ne garde le service que "
                      f"{p['disponibilite']} % du temps contre {g['disponibilite']} %.")
    if gagnant is None:
        conclusion = "Les deux décisions se valent sur les trois critères."
    else:
        g, p = res[gagnant], res["B" if gagnant == "A" else "A"]
        conclusion = (f"L'essai {gagnant} est préférable : {g['disponibilite']} % de service, "
                      f"{g['touches']} poste(s) touché(s), {g['isoles']} resté(s) isolé(s) à la fin.")
        if (g["disponibilite"], g["touches"]) == (p["disponibilite"], p["touches"]):
            conclusion += (f" Service et postes touchés sont égaux : l'essai {gagnant} l'emporte "
                           "parce qu'il remet plus de postes en service.")
    return {"gagnant": gagnant, "conclusion": conclusion, "preuves": preuves,
            "alerte": alerte, "differences": diff}


def verifier_rejeu(export):
    """Rejoue un journal exporté et dit, pour chaque essai, s'il est retrouvé à l'identique."""
    s = export["scenario"]
    bilan = {}
    for essai in sorted({l["essai"] for l in export["journal"]}):
        attendu = [{k: l[k] for k in ("t", "poste", "evenement", "cause")}
                   for l in export["journal"] if l["essai"] == essai]
        bilan[essai] = simuler(s, export["actions"][essai])["journal"] == attendu
    return bilan
