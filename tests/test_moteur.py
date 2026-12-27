import json
from moteur.simulation import simuler

def charger(nom):
    with open(f"scenarios/{nom}.json", encoding="utf-8") as f:
        return json.load(f)

def isoler(p):
    return [{"t": 1, "action": "isoler", "poste": p}]

def test_abc():
    s = charger("test_abc")
    a, b = simuler(s, isoler("A")), simuler(s, isoler("B"))
    assert (a["touches"], a["disponibilite"]) == (1, 100)
    assert (b["touches"], b["disponibilite"]) == (1, 0)

def test_meme_graine_meme_journal():
    s = charger("entreprise")
    assert simuler(s, [])["journal"] == simuler(s, [])["journal"]

if __name__ == "__main__":
    test_abc()
    test_meme_graine_meme_journal()
    print("Tous les tests passent")
