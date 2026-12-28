"""Le pont entre Python et le dossier ui/jeu (HTML, CSS, JavaScript)."""
from pathlib import Path

import streamlit.components.v1 as components

_composant = components.declare_component("virus_zero", path=str(Path(__file__).parent / "jeu"))


def afficher(mode, cle, **cfg):
    return _composant(cfg={"mode": mode, **cfg}, key=cle, default=None)

