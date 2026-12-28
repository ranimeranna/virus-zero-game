"""La mémoire de la session : scénario en cours et décisions des essais A et B."""
import copy
from pathlib import Path

import streamlit as st

from moteur.scenario import lire

SCENARIOS = Path(__file__).parent.parent / "scenarios"
CHOIX = {"NovaTech (démo 1)": "entreprise", "Clinique (démo 2)": "hopital", "A - B - C (vérification)": "test_abc",
         "Université (défi)": "universite"}


def charger(scenario):
    """Change de scénario et remet les essais à zéro."""
    ss = st.session_state
    ss.sc = copy.deepcopy(scenario)
    ss.actions, ss.joue = {"A": [], "B": []}, set()
    ss.essai, ss.partie = "A", 0
    ss.version = ss.get("version", 0) + 1


def charger_demo(nom):
    charger(lire(SCENARIOS / f"{nom}.json"))


def initialiser():
    if "sc" not in st.session_state:
        charger_demo("entreprise")


def aller(page):
    st.switch_page(st.session_state.pages[page])
