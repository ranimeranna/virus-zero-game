"""Page « Mission » : le mini-jeu. Il renvoie la liste des décisions prises."""
import streamlit as st

from moteur.simulation import simuler, tous_les_tirages
from ui import etat
from ui.composant import afficher


def page():
    ss = st.session_state
    s = ss.sc
    st.title(f"Mission chez {s['entreprise']} : essai {ss.essai}")
    if ss.essai in ss.joue:
        st.caption("Cet essai est déjà enregistré. Si tu le rejoues jusqu'au bout, il sera remplacé.")
    brouillard = st.toggle("Mode Brouillard (défi)", value=ss.get("brouillard", False),
                           help="Les infections récentes sont cachées. Changer ce réglage recommence la partie.")
    ss.brouillard = brouillard
    res = afficher("jeu", f"jeu{ss.version}-{ss.essai}-{ss.partie}-{int(brouillard)}",
                   **s, brouillard=brouillard, tirages=tous_les_tirages(s), piege=ss.partie % 3)
    if res:
        ss.actions[ss.essai] = res["actions"]
        ss.joue.add(ss.essai)
        with st.expander("Journal officiel de cette partie (calculé par Python)"):
            st.dataframe(simuler(s, res["actions"])["journal"], hide_index=True)

    c1, c2, c3 = st.columns(3)
    if c1.button("Recommencer cet essai", icon=":material/restart_alt:", width="stretch"):
        ss.partie += 1
        st.rerun()
    autre = "B" if ss.essai == "A" else "A"
    if c2.button(f"Jouer l'essai {autre}", icon=":material/swap_horiz:", width="stretch"):
        ss.essai = autre
        ss.partie += 1
        st.rerun()
    if len(ss.joue) == 2 and c3.button("Voir le duel", icon=":material/compare_arrows:", width="stretch"):
        etat.aller("bilan")
