"""Page « Journal » : consulter, exporter et rejouer."""
import csv
import io
import json

import streamlit as st

from moteur.analyse import verifier_rejeu
from moteur.scenario import verifier
from moteur.simulation import simuler


def page():
    ss = st.session_state
    s = ss.sc
    st.title("Journal")
    lignes = [{"essai": k, "graine": s["graine"], **e} for k in "AB" if k in ss.joue
              for e in simuler(s, ss.actions[k])["journal"]]
    if not lignes:
        st.info("Termine au moins un essai pour remplir le journal.")
    else:
        st.dataframe(lignes, hide_index=True)
        f = io.StringIO()
        w = csv.DictWriter(f, fieldnames=list(lignes[0]))
        w.writeheader()
        w.writerows(lignes)
        export = {"scenario": s, "actions": {k: ss.actions[k] for k in sorted(ss.joue)}, "journal": lignes}
        c1, c2 = st.columns(2)
        c1.download_button("Exporter en CSV (tableur)", f.getvalue().encode("utf-8-sig"), "journal.csv")
        c2.download_button("Exporter en JSON (rejouable)", json.dumps(export, ensure_ascii=False, indent=2), "journal.json")

    st.header("Rejouer un journal à partir de sa graine")
    fichier = st.file_uploader("Dépose un journal.json exporté", type="json")
    if fichier:
        try:
            export = json.load(fichier)
            verifier(export["scenario"])
            bilan = verifier_rejeu(export)
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            st.error(f"Ce fichier n'est pas un journal exporté valide : {e}")
        else:
            for essai, identique in bilan.items():
                message = f"Essai {essai}, graine {export['scenario']['graine']} : "
                if identique:
                    st.success(message + "rejoué à l'identique, ligne par ligne.")
                else:
                    st.error(message + "le rejeu diffère. Le fichier a été modifié.")
