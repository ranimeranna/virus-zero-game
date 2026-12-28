// Le duel : rejoue côte à côte les essais A et B calculés par Python.
function lancerDuel(cfg) {
  const nom = p => cfg.employes[p] || p;
  $("app").innerHTML = `<div class="duel">${["A", "B"].map(k => `<section class="camp"><header><h2>Essai ${k}</h2><p id="s${k}"></p></header>
    <div class="scene"><canvas id="c${k}"></canvas></div><div class="frise" id="f${k}"></div><ol class="fil court" id="l${k}"></ol></section>`).join("")}</div>
    <div class="consigne" id="consigne" aria-live="polite"></div>
    <div class="commandes"><button id="avant" class="second">Tour précédent</button><button id="play" class="gros">Rejouer le duel</button><button id="apres" class="second">Tour suivant</button></div>`;
  const R = { A: new Reseau($("cA"), cfg), B: new Reseau($("cB"), cfg) };
  let t = 0, lecture = null;
  function aller(n, effets = true) {
    t = Math.max(0, Math.min(cfg.duree, n));
    for (const k of "AB") {
      const res = cfg.essais[k], jour = res.journal.filter(e => e.t === t);
      R[k].etat = res.etats[t];
      if (effets) R[k].evenements(jour); else R[k].sauts = [];
      const fait = res.chronologie.slice(0, t), ok = fait.filter(c => c.service).length;
      $("s" + k).innerHTML = `service <b>${Math.round(100 * ok / cfg.duree)} %</b> acquis, <b>${Object.values(res.etats[t]).filter(e => e.infecte).length}</b> infecté(s), <b>${Object.values(res.etats[t]).filter(e => e.isole).length}</b> isolé(s)`;
      $("f" + k).innerHTML = res.chronologie.map((c, i) => `<i class="${i < t ? (c.service ? "v" : "r") : ""}"></i>`).join("");
      $("l" + k).innerHTML = jour.map(e => `<li><b>${esc(nom(e.poste))}</b> : ${esc(e.evenement)} <small>(${esc(e.cause)})</small></li>`).join("") || "<li>Rien de nouveau.</li>";
    }
    $("consigne").innerHTML = t === 0 ? "Même graine, même virus au départ. Seules les décisions changent."
      : t === cfg.separation ? `<strong>Tour ${t} : les deux histoires se séparent ici.</strong>` : `Tour ${t} sur ${cfg.duree}`;
    ajusterHauteur();
  }
  const stop = () => { clearInterval(lecture); lecture = null; $("play").textContent = "Rejouer le duel"; };
  $("play").onclick = () => {
    if (lecture) return stop();
    Son.activer(); if (t >= cfg.duree) aller(0, false);
    $("play").textContent = "Pause";
    lecture = setInterval(() => { aller(t + 1); if (t >= cfg.duree) stop(); }, 1700);
  };
  $("apres").onclick = () => { stop(); aller(t + 1); };
  $("avant").onclick = () => { stop(); aller(t - 1, false); };
  aller(0);
  return temps => { R.A.dessiner(temps); R.B.dessiner(temps); };
}
