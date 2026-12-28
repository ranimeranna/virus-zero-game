"""Page « Mon entreprise » : choisir, modifier ou importer le graphe des machines."""
import json

import streamlit as st

from moteur.scenario import verifier
from ui import etat


def page():
    st.title("Mon entreprise")
    s = st.session_state.sc
    v = st.session_state.version

    colonnes = st.columns(len(etat.CHOIX))
    for col, (libelle, fichier) in zip(colonnes, etat.CHOIX.items()):
        if col.button(libelle, key=f"demo-{fichier}", width="stretch"):
            etat.charger_demo(fichier)
            st.rerun()
    st.success(f"Scénario actuel : {s['entreprise']}, {len(s['postes'])} postes.")

    with st.expander("Importer le graphe inédit donné par la prof (fichier JSON)"):
        f = st.file_uploader("Scénario JSON", type="json")
        if f and st.button("Charger ce fichier"):
            try:
                x = json.load(f)
                etat.charger(verifier(x.get("scenario", x)))
                st.rerun()
            except (ValueError, TypeError, AttributeError) as e:
                st.error(f"Fichier refusé : {e}")
        st.caption("Exemple de format :")
        st.code((etat.SCENARIOS / "test_abc.json").read_text(encoding="utf-8"), language="json")

    st.header("Modifier à la main")
    nom = st.text_input("Nom de l'entreprise", s["entreprise"], key=f"n{v}")
    g, d = st.columns(2)
    with g:
        st.subheader("Postes")
        pcs = st.data_editor([{"Poste": p, "Employé": s["employes"].get(p, "")} for p in s["postes"]],
                             num_rows="dynamic", key=f"pc{v}")
    noms = [str(r["Poste"]).strip() for r in pcs if r.get("Poste")]
    with d:
        st.subheader("Connexions")
        col = st.column_config.SelectboxColumn(options=noms)
        liens = st.data_editor([{"De": a, "Vers": b} for a, b in s["liens"]], num_rows="dynamic",
                               column_config={"De": col, "Vers": col}, key=f"li{v}")
    index = lambda p: noms.index(p) if p in noms else 0
    c1, c2 = st.columns(2)
    zero = c1.selectbox("Poste infecté en premier", noms, index(s["patient_zero"]), key=f"z{v}")
    service = c2.selectbox("Poste du service prioritaire", noms, index(s["service"]), key=f"s{v}")
    c3, c4, c5, c6 = st.columns(4)
    proba = c3.slider("Chance de propagation", 0.0, 1.0, float(s["probabilite"]), 0.1, key=f"p{v}")
    duree = c4.number_input("Nombre de tours", 1, 30, s["duree"], key=f"d{v}")
    alerte = c5.number_input("Tour de l'alerte", 1, 30, s["detection"], key=f"a{v}",
                             help="Avant ce tour, on ne peut pas encore agir.")
    graine = c6.number_input("Graine", value=s["graine"], step=1, key=f"g{v}")
    if st.button("Valider et lancer la mission", icon=":material/check:"):
        x = {"entreprise": nom, "postes": noms,
             "employes": {str(r["Poste"]).strip(): r.get("Employé") or "" for r in pcs if r.get("Poste")},
             "liens": [[r["De"], r["Vers"]] for r in liens if r.get("De") and r.get("Vers")],
             "patient_zero": zero, "service": service, "probabilite": proba,
             "duree": duree, "graine": graine, "detection": alerte}
        try:
            etat.charger(verifier(x))
        except ValueError as e:
            st.error(str(e))
        else:
            etat.aller("mission")
    st.download_button("Enregistrer ce scénario", json.dumps(s, ensure_ascii=False, indent=2), "scenario.json")
