import copy, csv, io, json
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from moteur.simulation import simuler, tirage
from ui.style import appliquer

st.set_page_config(page_title="VirusZéro", page_icon=":material/shield:", layout="wide")
appliquer()
MASCOTTE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">
<path d="M100 12L165 48L155 125L100 165L45 125L35 48Z" fill="#222c52" stroke="#00e5a0" stroke-width="4"/>
<path d="M52 68L148 68L138 100L112 94L100 104L88 94L62 100Z" fill="#05080f"/>
<path d="M62 78L90 86M138 78L110 86" stroke="#00e5a0" stroke-width="7"/>
<path d="M80 128H120M88 140H112" stroke="#4a5a8a" stroke-width="5"/>
<path d="M45 140L20 190H180L155 140L100 180Z" fill="#151d36" stroke="#4a5a8a" stroke-width="3"/></svg>"""
EXEMPLE = {"entreprise": "NovaTech", "postes": ["A", "B", "C"], "employes": {"A": "Sami", "B": "Serveur", "C": "Lina"},
           "liens": [["A", "B"], ["B", "C"]], "patient_zero": "A", "service": "B",
           "probabilite": 1.0, "duree": 6, "graine": 7}
JEU = components.declare_component("jeu_virus", path=str(Path(__file__).parent / "ui" / "jeu"))
ss = st.session_state

def charger(sc):
    ss.sc = copy.deepcopy(sc)
    ss.actions, ss.joue = {"A": [], "B": []}, set()
    ss.d, ss.n = "A", 0
    ss.v = ss.get("v", 0) + 1

def verifier(x):
    x.setdefault("employes", {})
    x.setdefault("entreprise", "Mon entreprise")
    noms = x["postes"]
    assert 2 <= len(noms) <= 12, "Il faut entre 2 et 12 postes."
    assert len(set(noms)) == len(noms), "Deux postes ont le même nom."
    assert all(len(l) == 2 and l[0] != l[1] and set(l) <= set(noms) for l in x["liens"]), "Un lien est incorrect."
    assert x["patient_zero"] in noms and x["service"] in noms, "Choisis le patient zéro et le service."
    assert int(x["duree"]) > 0 and 0 <= float(x["probabilite"]) <= 1, "Durée ou probabilité incorrecte."
    int(x["graine"])
    return x

if "sc" not in ss:
    charger(EXEMPLE)

def accueil():
    a, b = st.columns([3, 1])
    a.title("VirusZéro : défends ton entreprise")
    a.write("Un employé peut tomber dans un piège. Le virus avance de poste en poste. "
            "Ton rôle : l'arrêter sans couper le service important.")
    b.image(MASCOTTE, width=200)
    etapes = [("1. Ton entreprise", "Saisis tes postes, les employés et les connexions."),
              ("2. La mission", "Déclenche le piège puis isole des postes, tour par tour."),
              ("3. Le bilan", "Joue deux fois (A et B) et compare tes décisions.")]
    for col, (titre, txt) in zip(st.columns(3), etapes):
        col.markdown(f'<div class="carte"><b>{titre}</b><br>{txt}</div>', unsafe_allow_html=True)
    st.caption("Simulation fictive : aucun réseau réel n'est analysé.")
    if st.button("Commencer", icon=":material/play_arrow:"):
        st.switch_page(P_ENT)

def entreprise():
    st.title("Mon entreprise")
    s = ss.sc
    nom = st.text_input("Nom de l'entreprise", s["entreprise"], key=f"n{ss.v}")
    g, d = st.columns(2)
    with g:
        st.subheader("Postes")
        pcs = st.data_editor([{"Poste": p, "Employé": s["employes"].get(p, "")} for p in s["postes"]],
                             num_rows="dynamic", key=f"pc{ss.v}")
    noms = [str(r["Poste"]).strip() for r in pcs if r.get("Poste")]
    with d:
        st.subheader("Connexions")
        col = st.column_config.SelectboxColumn(options=noms)
        liens = st.data_editor([{"De": a, "Vers": b} for a, b in s["liens"]], num_rows="dynamic",
                               column_config={"De": col, "Vers": col}, key=f"li{ss.v}")
    c1, c2 = st.columns(2)
    index = lambda p: noms.index(p) if p in noms else 0
    zero = c1.selectbox("Poste infecté en premier", noms, index(s["patient_zero"]), key=f"z{ss.v}")
    service = c2.selectbox("Poste du service important", noms, index(s["service"]), key=f"s{ss.v}")
    c3, c4, c5 = st.columns(3)
    proba = c3.slider("Chance de propagation", 0.0, 1.0, float(s["probabilite"]), 0.1, key=f"p{ss.v}")
    duree = c4.number_input("Nombre de tours", 1, 30, int(s["duree"]), key=f"d{ss.v}")
    graine = c5.number_input("Graine", value=int(s["graine"]), step=1, key=f"g{ss.v}")
    if st.button("Valider et lancer la mission", icon=":material/check:"):
        x = {"entreprise": nom, "postes": noms,
             "employes": {str(r["Poste"]).strip(): r.get("Employé") or "" for r in pcs if r.get("Poste")},
             "liens": [[r["De"], r["Vers"]] for r in liens if r.get("De") and r.get("Vers")],
             "patient_zero": zero, "service": service, "probabilite": proba,
             "duree": int(duree), "graine": int(graine)}
        try:
            charger(verifier(x))
            st.switch_page(P_MIS)
        except AssertionError as e:
            st.error(str(e))
    with st.expander("Importer un fichier ou revenir à l'exemple"):
        f = st.file_uploader("Scénario JSON", type="json")
        if f and st.button("Importer"):
            try:
                x = json.load(f)
                charger(verifier(x.get("scenario", x)))
                st.rerun()
            except Exception:
                st.error("Fichier invalide.")
        if st.button("Charger l'exemple"):
            charger(EXEMPLE)
            st.rerun()

def mission():
    s = ss.sc
    st.title(f"Mission : {s['entreprise']}")
    st.caption(f"Essai {ss.d}")
    tirages = {f"{n}|{x}|{y}": tirage(s["graine"], n, x, y)
               for n in range(1, s["duree"] + 1) for a, b in s["liens"] for x, y in ((a, b), (b, a))}
    res = JEU(cfg={**s, "tirages": tirages, "piege": ss.n % 3}, key=f"jeu{ss.v}-{ss.d}-{ss.n}", default=None)
    if res:
        ss.actions[ss.d] = res["actions"]
        ss.joue.add(ss.d)
        r = simuler(s, ss.actions[ss.d])
        with st.expander("Voir ce qui s'est passé (journal)"):
            st.dataframe(r["journal"], hide_index=True)
    c1, c2 = st.columns(2)
    if c1.button("Jouer l'autre essai" if res else "Recommencer", icon=":material/restart_alt:"):
        if res:
            ss.d = "B" if ss.d == "A" else "A"
        ss.n += 1
        st.rerun()
    if len(ss.joue) == 2 and c2.button("Comparer A et B", icon=":material/compare_arrows:"):
        st.switch_page(P_CMP)

def comparer():
    st.title("Bilan")
    s = ss.sc
    if len(ss.joue) < 2:
        st.info("Termine les essais A et B dans Mission pour les comparer.")
    else:
        res = {d: simuler(s, ss.actions[d]) for d in "AB"}
        for col, d in zip(st.columns(2), "AB"):
            col.markdown(f'<div class="carte">Essai {d}<br><b>{res[d]["disponibilite"]} %</b> de service<br>'
                         f'<b>{res[d]["touches"]}</b> postes touchés</div>', unsafe_allow_html=True)
            col.dataframe(ss.actions[d] or [{"action": "aucune"}], hide_index=True)
        note = [(res[d]["disponibilite"], -res[d]["touches"]) for d in "AB"]
        st.success("Égalité." if note[0] == note[1] else
                   f"L'essai {'A' if note[0] > note[1] else 'B'} est préférable : service d'abord, puis postes touchés.")
        st.subheader("Pourquoi les essais divergent")
        st.dataframe(sorted([{"essai": d, **e} for d, o in ("AB", "BA") for e in res[d]["journal"]
                             if e not in res[o]["journal"]], key=lambda e: e["t"]), hide_index=True)
    st.subheader("Conseil : isoler un seul poste au tour 1")
    lignes = []
    for p in s["postes"]:
        r = simuler(s, [{"t": 1, "action": "isoler", "poste": p}])
        lignes.append({"poste": p, "service (%)": r["disponibilite"], "touchés": r["touches"]})
    st.dataframe(sorted(lignes, key=lambda x: (-x["service (%)"], x["touchés"])), hide_index=True)

def journal():
    st.title("Journal")
    s = ss.sc
    lignes = [{"essai": d, "graine": s["graine"], **e} for d in "AB" if d in ss.joue
              for e in simuler(s, ss.actions[d])["journal"]]
    if not lignes:
        st.info("Termine au moins un essai.")
        return
    st.dataframe(lignes, hide_index=True)
    f = io.StringIO()
    w = csv.DictWriter(f, fieldnames=list(lignes[0]))
    w.writeheader()
    w.writerows(lignes)
    st.download_button("Exporter CSV", f.getvalue().encode("utf-8-sig"), "journal.csv")
    st.download_button("Exporter JSON", json.dumps({"scenario": s, "actions": ss.actions, "journal": lignes},
                       ensure_ascii=False, indent=2), "journal.json")

P_ACC = st.Page(accueil, title="Accueil", icon=":material/home:", default=True)
P_ENT = st.Page(entreprise, title="Mon entreprise", icon=":material/apartment:")
P_MIS = st.Page(mission, title="Mission", icon=":material/sports_esports:")
P_CMP = st.Page(comparer, title="Bilan", icon=":material/compare_arrows:")
P_JRN = st.Page(journal, title="Journal", icon=":material/receipt_long:")
st.navigation([P_ACC, P_ENT, P_MIS, P_CMP, P_JRN]).run()
