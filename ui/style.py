"""L'habillage des pages Streamlit (le jeu a son propre style dans ui/jeu/style.css)."""
import streamlit as st


def appliquer():
    st.markdown("""<style>
    @import url('https://fonts.googleapis.com/css2?family=Lilita+One&family=Nunito:wght@500;800&display=swap');
    .stApp {background:radial-gradient(circle at 80% -10%, #3a2496 0, #140c3d 45%)}
    p, label, li, input {font-family:'Nunito',sans-serif}
    h1, h2, h3 {font-family:'Lilita One',sans-serif !important; font-weight:400 !important; color:#fff7e8}
    h1 {text-shadow:0 4px 0 #ff4d8d}
    .stButton button, .stDownloadButton button {background:#ffd23f; color:#1e1452; border:0; border-radius:14px; box-shadow:0 4px 0 #c79300}
    .stButton button:hover, .stDownloadButton button:hover {color:#1e1452; transform:translateY(-2px)}
    .stButton button p, .stDownloadButton button p {font-family:'Lilita One',sans-serif; font-size:1.05rem}
    [data-testid="stSidebar"] {background:#1e1452}
    .carte {background:#1e1452; border:2px solid #7b5cff; border-radius:18px; padding:16px 20px; margin:6px 0; height:100%}
    .carte b {font-family:'Lilita One',sans-serif; font-weight:400; font-size:1.5rem; display:block}
    .gagne {border-color:#3df2c9; box-shadow:0 0 30px #3df2c955}
    </style>""", unsafe_allow_html=True)
    legende = "".join(
        f'<div><span style="display:inline-block;width:13px;height:13px;border-radius:4px;background:{c};margin-right:8px"></span>{nom}</div>'
        for nom, c in [("PC sain", "#fff7e8"), ("En danger", "#ff9f1c"), ("Infecté", "#ff4d8d"),
                       ("Isolé (bouclier)", "#3df2c9"), ("★ Service prioritaire", "#ffd23f")])
    st.sidebar.markdown("<h2>Virus Zéro</h2>" + legende, unsafe_allow_html=True)
    st.sidebar.caption("Simulation fictive : aucun réseau réel n'est touché.")


def carte(titre, texte, classe=""):
    return f'<div class="carte {classe}"><b>{titre}</b>{texte}</div>'
