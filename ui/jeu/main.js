// Point d'entrée : Streamlit envoie `cfg`, on lance le bon écran (accueil, jeu ou duel).
let lance = false;
addEventListener("message", ev => {
  if (ev.data.type !== "streamlit:render") return;
  if (lance) return ajusterHauteur();
  lance = true;
  const cfg = ev.data.args.cfg;
  const image = { accueil: lancerAccueil, jeu: lancerJeu, duel: lancerDuel }[cfg.mode](cfg);
  requestAnimationFrame(function boucle(ms) { image(ms / 1000); requestAnimationFrame(boucle); });
  new ResizeObserver(ajusterHauteur).observe($("app"));
});
envoyer("componentReady", { apiVersion: 1 });
