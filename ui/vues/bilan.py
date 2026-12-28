"""Page « Duel » : comparer deux décisions et justifier la meilleure avec le journal."""
import json

import streamlit as st

from moteur.analyse import isoler_au_tour, justifier, meilleures_mesures, roles
from moteur.simulation import simuler
from ui.composant import afficher
from ui.style import carte


def _choisir(s, nom, defaut):
    postes = st.multiselect(f"Essai {nom} : postes à isoler", s["postes"], defaut, key=f"iso{nom}{st.session_state.version}")
    tour = st.number_input(f"Essai {nom} : au tour", 1, s["duree"], s["detection"], key=f"tour{nom}{st.session_state.version}")
    reste = st.multiselect(f"Essai {nom} : postes à restaurer ensuite", postes, key=f"res{nom}{st.session_state.version}")
    actions = isoler_au_tour(postes, tour)
    if reste:
        quand = st.number_input(f"Essai {nom} : restaurer au tour", 1, s["duree"], min(s["duree"], tour + 2),
                                key=f"quand{nom}{st.session_state.version}")
        actions += [{"t": quand, "action": "restaurer", "poste": p} for p in reste]
    return actions


def page():
    ss = st.session_state
    s = ss.sc
    st.title("Duel A contre B")

    with st.expander("Comparer deux décisions sans jouer", expanded=len(ss.joue) < 2):
        g, d = st.columns(2)
        with g:
            a = _choisir(s, "A", [s["service"]])
        with d:
            b = _choisir(s, "B", [s["patient_zero"]] if s["patient_zero"] != s["service"] else [])
        if st.button("Lancer le duel", icon=":material/bolt:"):
            ss.actions, ss.joue = {"A": a, "B": b}, {"A", "B"}
            st.rerun()

    if len(ss.joue) < 2:
        st.info("Joue les essais A et B dans Mission, ou choisis deux décisions ci-dessus.")
    else:
        res = {k: simuler(s, ss.actions[k]) for k in "AB"}
        verdict = justifier(s, res["A"], res["B"])
        separation = verdict["differences"][0]["t"] if verdict["differences"] else None
        cle = f"duel{ss.version}-{hash(json.dumps(ss.actions, sort_keys=True))}"
        afficher("duel", cle, **s, separation=separation,
                 essais={k: {c: res[k][c] for c in ("etats", "journal", "chronologie")} for k in "AB"})

        st.header("Résultat à auditer")
        for col, k in zip(st.columns(2), "AB"):
            decisions = "<br>".join(f"tour {x['t']} : {x['action']} {x['poste']}" for x in ss.actions[k]) or "aucune décision"
            col.markdown(carte(f"Essai {k} : {res[k]['disponibilite']} % de service, {res[k]['touches']} poste(s) touché(s), {res[k]['isoles']} isolé(s) à la fin",
                               decisions, "gagne" if verdict["gagnant"] == k else ""), unsafe_allow_html=True)
        st.success(verdict["conclusion"])
        if verdict["alerte"]:
            st.warning(verdict["alerte"])
        st.subheader("La preuve par le journal")
        st.markdown("\n".join(f"- {p}" for p in verdict["preuves"]))
        with st.expander("Tous les événements qui diffèrent"):
            st.dataframe(verdict["differences"] or [{"résultat": "journaux identiques"}], hide_index=True)

    st.header("Aide à la décision")
    st.caption(f"Calculée en isolant au tour {s['detection']}, avec la graine {s['graine']}. "
               "Regarde-la après avoir essayé par toi-même.")
    with st.expander("Rôle de chaque poste dans le graphe"):
        st.dataframe(roles(s), hide_index=True)
    with st.expander("Les meilleures mesures (jusqu'à deux postes isolés)"):
        st.dataframe(meilleures_mesures(s), hide_index=True)
