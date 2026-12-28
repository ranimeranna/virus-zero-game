"""Point d'entrée : déclare les pages. Lancer avec : streamlit run app.py"""
import streamlit as st

from ui import etat
from ui.style import appliquer
from ui.vues import accueil, bilan, entreprise, journal, mission

st.set_page_config(page_title="Virus Zéro", page_icon="🦠", layout="wide")
appliquer()
etat.initialiser()

PAGES = {
    "accueil": st.Page(accueil.page, title="Accueil", icon=":material/home:", url_path="accueil", default=True),
    "entreprise": st.Page(entreprise.page, title="Mon entreprise", icon=":material/apartment:", url_path="entreprise"),
    "mission": st.Page(mission.page, title="Mission", icon=":material/sports_esports:", url_path="mission"),
    "bilan": st.Page(bilan.page, title="Duel A contre B", icon=":material/compare_arrows:", url_path="bilan"),
    "journal": st.Page(journal.page, title="Journal", icon=":material/receipt_long:", url_path="journal"),
}
st.session_state.pages = PAGES
st.navigation(list(PAGES.values())).run()
