"""Page d'accueil : l'animation d'ouverture et les explications de base."""
import streamlit as st

from ui import etat
from ui.composant import afficher
from ui.style import carte


def page():
    afficher("accueil", "affiche")
    if st.button("Jouer maintenant", icon=":material/play_arrow:"):
        etat.aller("mission")
    st.header("Trois mots à connaître")
    mots = [("Isoler", "Débrancher un poste du réseau. Le virus ne peut plus entrer ni sortir, "
                       "mais le poste ne rend plus aucun service."),
            ("Restaurer", "Réinstaller un poste isolé depuis une sauvegarde saine, puis le rebrancher. "
                          "Il redevient sain, mais il peut être réinfecté."),
            ("Graine", "Un numéro qui fixe le hasard. Même graine et mêmes décisions donnent "
                       "exactement la même histoire.")]
    for col, (titre, texte) in zip(st.columns(3), mots):
        col.markdown(carte(titre, texte), unsafe_allow_html=True)
    st.header("Comment jouer")
    st.markdown("1. **Mon entreprise** : choisis un scénario ou dessine le tien.\n"
                "2. **Mission** : joue l'essai A, puis l'essai B avec une autre décision.\n"
                "3. **Duel A contre B** : regarde les deux histoires côte à côte et la conclusion.\n"
                "4. **Journal** : exporte la preuve et rejoue-la.")
