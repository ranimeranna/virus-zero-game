"""Tests du moteur. Lancer avec : python -m tests.test_moteur"""
from moteur.analyse import justifier, meilleures_mesures, roles, verifier_rejeu
from moteur.scenario import lire, verifier
from moteur.simulation import simuler


def charger(nom):
    return lire(f"scenarios/{nom}.json")


def isoler(*postes, t=1):
    return [{"t": t, "action": "isoler", "poste": p} for p in postes]


def test_abc_le_cas_de_la_prof():
    s = charger("test_abc")
    a, b = simuler(s, isoler("A")), simuler(s, isoler("B"))
    assert (a["touches"], a["disponibilite"]) == (1, 100)
    assert (b["touches"], b["disponibilite"]) == (1, 0)
    v = justifier(s, a, b)
    assert v["gagnant"] == "A" and v["alerte"], "Même nombre de postes, mais A garde le service"


def test_moins_de_postes_touches_n_est_pas_toujours_meilleur():
    s = charger("hopital")
    serveur, wifi = simuler(s, isoler("SRV", t=2)), simuler(s, isoler("WIFI", t=2))
    assert serveur["touches"] < wifi["touches"]
    assert serveur["disponibilite"] < wifi["disponibilite"]
    meilleur = meilleures_mesures(s)[0]
    assert meilleur["isoler"] == "SEC + WIFI" and meilleur["service (%)"] == 100


def test_meme_graine_meme_journal():
    s = charger("entreprise")
    assert simuler(s, [])["journal"] == simuler(s, [])["journal"]


def test_restaurer_remet_le_service():
    s = charger("test_abc")
    r = simuler(s, isoler("B") + [{"t": 3, "action": "restaurer", "poste": "B"}])
    evenements = [e["evenement"] for e in r["journal"]]
    assert "service interrompu" in evenements and "service rétabli" in evenements


def test_restaurer_departage_a_egalite():
    s = charger("hopital")
    couper = isoler("ACC", "WIFI", "SEC", t=2)
    remettre = couper + [{"t": 3, "action": "restaurer", "poste": p} for p in ("ACC", "WIFI", "SEC")]
    a, b = simuler(s, couper), simuler(s, remettre)
    assert (a["disponibilite"], a["touches"], a["isoles"]) == (100, 3, 3)
    assert (b["disponibilite"], b["touches"], b["isoles"]) == (100, 3, 0)
    assert justifier(s, a, b)["gagnant"] == "B"


def test_rejeu_et_fichier_modifie():
    s = charger("entreprise")
    actions = {"A": isoler("B", t=2)}
    export = {"scenario": s, "actions": actions,
              "journal": [{"essai": "A", **e} for e in simuler(s, actions["A"])["journal"]]}
    assert verifier_rejeu(export) == {"A": True}
    export["journal"].pop()
    assert verifier_rejeu(export) == {"A": False}


def test_roles_et_scenario_incorrect():
    lignes = {l["poste"]: l for l in roles(charger("test_abc"))}
    assert "seul passage vers C" in lignes["B"]["rôle"]
    try:
        verifier({"postes": ["A", "B"], "liens": [["A", "Z"]], "patient_zero": "A",
                  "service": "B", "probabilite": 1, "duree": 3, "graine": 1})
    except ValueError:
        return
    raise AssertionError("Un lien vers un poste inconnu doit être refusé")


if __name__ == "__main__":
    tests = [f for n, f in list(globals().items()) if n.startswith("test_")]
    for test in tests:
        test()
        print("OK ", test.__name__)
    print(f"{len(tests)} tests passent")
