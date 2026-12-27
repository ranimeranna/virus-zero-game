import copy, hashlib

def tirage(graine, t, src, dst):
    n = hashlib.sha256(f"{graine}|{t}|{src}|{dst}".encode()).digest()[:8]
    return int.from_bytes(n, "big") / 2**64

def simuler(s, actions):
    neuf = lambda: {"infecte": False, "isole": False, "altere": False, "depuis": None}
    etat = {p: neuf() for p in s["postes"]}
    journal, touches, etats, bloques, ok, avant = [], set(), [], set(), 0, True
    def noter(t, p, ev, cause):
        journal.append({"t": t, "poste": p, "evenement": ev, "cause": cause})
    def infecter(t, p, cause):
        etat[p].update(infecte=True, depuis=t)
        touches.add(p)
        noter(t, p, "infecté", cause)
    infecter(0, s["patient_zero"], "patient zéro")
    etats.append(copy.deepcopy(etat))
    for t in range(1, s["duree"] + 1):
        for a in actions:
            if a["t"] == t:
                if a["action"] == "isoler":
                    etat[a["poste"]]["isole"] = True
                    noter(t, a["poste"], "isolé", "décision utilisateur")
                else:
                    etat[a["poste"]] = neuf()
                    noter(t, a["poste"], "restauré", "décision utilisateur")
        for src in s["postes"]:
            e = etat[src]
            if not e["infecte"] or e["depuis"] >= t:
                continue
            for lien in s["liens"]:
                if src not in lien:
                    continue
                dst = lien[1] if lien[0] == src else lien[0]
                if etat[dst]["infecte"]:
                    continue
                if e["isole"] or etat[dst]["isole"]:
                    if (src, dst) not in bloques:
                        noter(t, dst, "propagation bloquée", f"isolement entre {src} et {dst}")
                        bloques.add((src, dst))
                elif tirage(s["graine"], t, src, dst) < s["probabilite"]:
                    infecter(t, dst, f"propagation depuis {src}")
        for p, e in etat.items():
            if e["infecte"] and not e["altere"] and e["depuis"] < t:
                e["altere"] = True
                noter(t, p, "fichiers altérés", f"infecté au tour {e['depuis']}")
        svc = etat[s["service"]]
        marche = not svc["isole"] and not svc["altere"]
        ok += marche
        if marche != avant:
            noter(t, s["service"], "service rétabli" if marche else "service interrompu",
                  "poste isolé" if svc["isole"] else "poste restauré" if marche else "fichiers altérés")
            avant = marche
        etats.append(copy.deepcopy(etat))
    return {"etats": etats, "journal": journal, "touches": len(touches),
            "disponibilite": round(100 * ok / s["duree"])}
