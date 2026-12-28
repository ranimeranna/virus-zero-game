// Les mêmes règles que moteur/simulation.py, découpées tour par tour pour le jeu.
// tests/test_parite.py vérifie que les deux moteurs écrivent le même journal.
(function (global) {
  const neuf = () => ({ infecte: false, isole: false, altere: false, depuis: null });
  const voisins = (cfg, p) => cfg.liens.filter(l => l.includes(p)).map(l => (l[0] === p ? l[1] : l[0]));

  function noter(sim, poste, evenement, cause) {
    sim.journal.push({ t: sim.t, poste, evenement, cause });
  }
  function infecter(sim, poste, cause) {
    Object.assign(sim.etat[poste], { infecte: true, depuis: sim.t });
    sim.touches.add(poste);
    noter(sim, poste, "infecté", cause);
  }
  function creer(cfg) {
    const sim = { cfg, t: 0, etat: {}, journal: [], touches: new Set(), bloques: new Set(), enMarche: true, chronologie: [] };
    cfg.postes.forEach(p => (sim.etat[p] = neuf()));
    infecter(sim, cfg.patient_zero, "patient zéro");
    return sim;
  }
  function appliquer(sim, action, poste) {
    if (action === "isoler") {
      sim.etat[poste].isole = true;
      noter(sim, poste, "isolé", "décision utilisateur");
    } else {
      sim.etat[poste] = neuf();
      noter(sim, poste, "restauré", "décision utilisateur");
    }
  }
  const tire = (sim, a, b) => sim.cfg.tirages[`${sim.t}|${a}|${b}`] < sim.cfg.probabilite;

  // Les sauts que le virus va tenter à la fin du tour en cours.
  function menaces(sim) {
    const liste = [];
    for (const src of sim.cfg.postes) {
      const e = sim.etat[src];
      if (!e.infecte || e.isole || e.depuis >= sim.t) continue;
      for (const dst of voisins(sim.cfg, src)) {
        const d = sim.etat[dst];
        if (!d.infecte && !d.isole && tire(sim, src, dst)) liste.push([src, dst]);
      }
    }
    return liste;
  }
  function finirTour(sim) {
    const { cfg, etat, t } = sim;
    for (const src of cfg.postes) {
      const e = etat[src];
      if (!e.infecte || e.depuis >= t) continue;
      for (const dst of voisins(cfg, src)) {
        if (etat[dst].infecte) continue;
        if (e.isole || etat[dst].isole) {
          const cle = `${src}|${dst}`;
          if (!sim.bloques.has(cle)) {
            noter(sim, dst, "propagation bloquée", `isolement entre ${src} et ${dst}`);
            sim.bloques.add(cle);
          }
        } else if (tire(sim, src, dst)) infecter(sim, dst, `propagation depuis ${src}`);
      }
    }
    for (const p of cfg.postes) {
      const e = etat[p];
      if (e.infecte && !e.altere && e.depuis < t) {
        e.altere = true;
        noter(sim, p, "fichiers altérés", `infecté au tour ${e.depuis}`);
      }
    }
    const svc = etat[cfg.service];
    const marche = !svc.isole && !svc.altere;
    if (marche !== sim.enMarche) {
      if (marche) noter(sim, cfg.service, "service rétabli", "poste restauré");
      else noter(sim, cfg.service, "service interrompu", svc.isole ? "poste isolé" : "fichiers altérés");
      sim.enMarche = marche;
    }
    sim.chronologie.push({ t, service: marche, infectes: cfg.postes.filter(p => etat[p].infecte).length });
  }
  const disponibilite = sim => Math.round(100 * sim.chronologie.filter(c => c.service).length / sim.cfg.duree);

  const isoles = sim => sim.cfg.postes.filter(p => sim.etat[p].isole).length;

  function simuler(cfg, actions) {
    const sim = creer(cfg);
    while (sim.t < cfg.duree) {
      sim.t++;
      actions.filter(a => a.t === sim.t).forEach(a => appliquer(sim, a.action, a.poste));
      finirTour(sim);
    }
    return { journal: sim.journal, touches: sim.touches.size, isoles: isoles(sim), disponibilite: disponibilite(sim) };
  }

  const api = { creer, appliquer, menaces, finirTour, disponibilite, isoles, simuler, voisins };
  if (typeof module !== "undefined") module.exports = api;
  else global.Moteur = api;
})(this);
