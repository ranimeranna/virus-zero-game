from pathlib import Path
import streamlit as st

ASSETS = Path(__file__).parent.parent / "assets"

def appliquer():
    st.markdown("""<style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@600;800&family=Rajdhani:wght@500;700&display=swap');
    p, label, li, input {font-family:'Rajdhani',sans-serif !important; font-size:1.08rem}
    h1, h2, h3, h1 *, h2 *, h3 * {font-family:'Orbitron',sans-serif !important; letter-spacing:1px}
    h1, h2, h3 {color:#00e5a0 !important}
    .stButton button, .stDownloadButton button {background:#00e5a0; color:#0b1020; border:0; border-radius:6px}
    .stButton button p, .stDownloadButton button p {font-family:'Orbitron',sans-serif !important; font-weight:800; font-size:0.85rem}
    [data-testid="stSidebarNav"] span:not([data-testid="stIconMaterial"]) {font-family:'Orbitron',sans-serif; font-size:0.85rem}
    .carte {background:#151d36; border:1px solid #2b355e; border-left:5px solid #00e5a0; border-radius:6px; padding:16px; margin:6px 0; font-family:'Rajdhani',sans-serif}
    .carte b {font-family:'Orbitron',sans-serif; font-size:24px; color:#00e5a0}
    </style>""", unsafe_allow_html=True)
    points = "".join(
        f'<div><span style="display:inline-block;width:11px;height:11px;border-radius:50%;'
        f'background:{c};margin-right:8px"></span>{nom}</div>'
        for nom, c in [("Sain", "#00e5a0"), ("À risque", "#ff9f1c"), ("Infecté", "#ff3860"),
                       ("Isolé", "#8a93b2"), ("Service à protéger", "#ffd166")])
    st.sidebar.markdown("<h2>VirusZéro</h2>" + points, unsafe_allow_html=True)
