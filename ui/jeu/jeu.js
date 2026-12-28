// La partie jouable : piège, attaque, décisions tour par tour, résultat.
const PIEGES = [
  ["Félicitations !", "Vous avez gagné un téléphone neuf.", "Réclamer mon cadeau"],
  ["Facture urgente", "Payez avant ce soir : facture.pdf.exe", "Ouvrir la facture"],
  ["Mise à jour gratuite", "Votre PC est lent ? Accélérez-le !", "Installer"],
];
const MOQUERIES = { "infecté": ["Miam, un nouveau PC !", "Coucou, c'est moi !", "Et un de plus !"], "isolé": ["Hé ! Ouvre la porte !", "Un bouclier ? Pas juste !"], "restauré": ["Mon travail… effacé !"], "service interrompu": ["Plus de service, hi hi !"] };

function lancerJeu(cfg) {
  const nom = p => cfg.employes[p] || p;
  $("app").className = "partie";
  $("app").innerHTML = `
  <div class="hud"><div class="stat">Tour <b id="h-tour"></b></div><div class="stat danger">Infectés <b id="h-inf"></b></div>
    <div class="stat" id="h-svc">Service <b></b></div><div class="frise" id="frise" aria-label="Service tour par tour"></div></div>
  <div class="scene" id="scene"><canvas id="cv"></canvas><div class="bulle" id="bulle"></div><div class="voile" id="voile"></div></div>
  <div class="commandes"><button id="suivant" class="gros" disabled>Tour suivant</button>
    <button id="auto" class="second">Lecture auto : non</button><button id="son" class="second">Son : oui</button></div>
  <div class="consigne" id="consigne" aria-live="polite"></div>
  <div class="postes" id="postes"></div>
  <ol class="fil" id="fil"></ol>`;
  const R = new Reseau($("cv"), cfg), sim = Moteur.creer(cfg), actions = [], isoleAu = {};
  let lus = 0, joue = false, auto = null, revele = false;
  // Mode Brouillard : une infection reste invisible tant que les fichiers ne sont pas abîmés.
  // Les règles et le journal ne changent pas, seul l'écran cache des informations.
  const flou = () => cfg.brouillard && !revele;
  const vue = p => {
    const e = sim.etat[p];
    if (sim.t === 0) return { infecte: false, isole: false, altere: false };
    return flou() && e.infecte && !e.altere && e.depuis > 0 ? { ...e, infecte: false } : e;
  };
  const dites = new Set(); // lignes du journal déjà montrées au joueur

  const voile = html => { $("voile").innerHTML = html ? `<div class="boite">${html}</div>` : ""; $("voile").classList.toggle("on", !!html); };
  function dire(texte) { $("bulle").textContent = texte; $("bulle").classList.remove("on"); void $("bulle").offsetWidth; $("bulle").classList.add("on"); }

  // Raconte les nouvelles lignes du journal : effets, sons, fil des événements.
  function raconter() {
    let nouveaux = sim.journal.slice(lus); lus = sim.journal.length;
    if (flou()) nouveaux = nouveaux.flatMap(e => {
      if (e.evenement === "propagation bloquée" || (e.evenement === "infecté" && e.t > 0)) return [];
      if (e.evenement !== "fichiers altérés") return [e];
      const cachee = sim.journal.filter(x => x.poste === e.poste && x.evenement === "infecté").pop();
      return cachee && cachee.t > 0 ? [cachee, e] : [e]; // l'infection se découvre maintenant
    });
    nouveaux.forEach(e => dites.add(e));
    // Une vieille infection qu'on découvre n'est pas un nouveau saut : pas de virus qui vole.
    if (flou()) nouveaux = nouveaux.map(e => e.evenement === "infecté" && e.t > 0
      ? { ...e, evenement: "infection découverte" } : e);
    R.evenements(nouveaux);
    for (const e of nouveaux) {
      const li = document.createElement("li");
      li.className = e.evenement === "infecté" || e.evenement === "infection découverte" || e.evenement === "fichiers altérés" || e.evenement === "service interrompu" ? "mal" : "bien";
      li.innerHTML = `<b>Tour ${e.t}</b> ${esc(nom(e.poste))} : ${esc(e.evenement)} <small>(${esc(e.cause)})</small>`;
      $("fil").prepend(li);
      if (MOQUERIES[e.evenement]) dire(MOQUERIES[e.evenement][sim.journal.length % MOQUERIES[e.evenement].length]);
    }
    if (nouveaux.some(e => e.evenement === "infecté")) Son.infection();
    if (nouveaux.some(e => e.evenement === "isolé")) Son.bouclier();
    if (nouveaux.some(e => e.evenement === "restauré")) Son.soin();
  }
  const alerteDonnee = () => sim.t >= cfg.detection;

  function rafraichir() {
    // Avant le clic sur le piège, tout le monde paraît sain à l'écran.
    R.etat = Object.fromEntries(cfg.postes.map(p => [p, vue(p)]));
    R.menaces = joue && !flou() ? Moteur.menaces(sim) : [];
    const s = sim.etat[cfg.service], coupe = s.isole || s.altere;
    $("h-tour").textContent = `${sim.t}/${cfg.duree}`;
    $("h-inf").textContent = `${cfg.postes.filter(p => vue(p).infecte).length}/${cfg.postes.length}`;
    $("h-svc").className = "stat " + (coupe ? "danger" : "ok"); $("h-svc").lastElementChild.textContent = coupe ? "coupé" : "en ligne";
    $("frise").innerHTML = Array.from({ length: cfg.duree }, (_, i) => { const c = sim.chronologie[i]; return `<i class="${c ? (c.service ? "v" : "r") : i === sim.t - 1 ? "ici" : ""}"></i>`; }).join("");
    $("postes").innerHTML = cfg.postes.map((p, i) => {
      const e = sim.etat[p], verrou = e.isole && isoleAu[p] === sim.t;
      return `<button data-p="${i}" class="${e.isole ? "isole" : vue(p).infecte ? "infecte" : ""}" ${!joue || !alerteDonnee() || verrou ? "disabled" : ""}>
        <b>${p === cfg.service ? "★ " : ""}${esc(nom(p))}</b><span>${e.isole ? (verrou ? "Isolé" : "Restaurer") : "Isoler"}</span></button>`;
    }).join("");
    $("postes").querySelectorAll("button").forEach(b => (b.onclick = () => decider(cfg.postes[b.dataset.p])));
    if (joue) {
      $("consigne").innerHTML = !alerteDonnee() ? `Le virus est encore discret. L'alerte arrivera au tour ${cfg.detection} : avance d'un tour.`
        : flou() ? "<strong>Brouillard :</strong> un PC qui a l'air sain est peut-être déjà infecté. Regarde qui est relié aux PC malades."
        : R.menaces.length ? `<strong>Attention :</strong> à la fin de ce tour, le virus va sauter vers ${[...new Set(R.menaces.map(m => esc(nom(m[1]))))].join(", ")}. Isole avant !`
        : "Aucun saut prévu à la fin de ce tour. Tu peux isoler, restaurer ou continuer.";
    }
    ajusterHauteur();
  }

  function decider(p) {
    if (!joue || !alerteDonnee()) return;
    const e = sim.etat[p];
    if (e.isole && isoleAu[p] === sim.t) return dire("La réinstallation prend un tour !");
    const action = e.isole ? "restaurer" : "isoler";
    if (action === "isoler") isoleAu[p] = sim.t;
    Moteur.appliquer(sim, action, p); actions.push({ t: sim.t, action, poste: p });
    raconter(); rafraichir();
  }

  function suivant() {
    if (!joue) return;
    Moteur.finirTour(sim); raconter();
    if (sim.t >= cfg.duree) return finir();
    sim.t++; rafraichir();
  }

  function finir() {
    joue = false; clearInterval(auto); $("suivant").disabled = true;
    const caches = cfg.postes.filter(p => sim.etat[p].infecte && !vue(p).infecte);
    if (cfg.brouillard) {
      revele = true;
      for (const e of sim.journal.filter(x => !dites.has(x))) {
        const li = document.createElement("li");
        li.innerHTML = `<b>Tour ${e.t}</b> (caché) ${esc(nom(e.poste))} : ${esc(e.evenement)} <small>(${esc(e.cause)})</small>`;
        $("fil").prepend(li);
      }
    }
    rafraichir();
    const d = Moteur.disponibilite(sim), n = sim.touches.size, iso = Moteur.isoles(sim), etoiles = (d >= 50) + (d === 100) + (n <= Math.ceil(cfg.postes.length / 2));
    $("consigne").textContent = "Partie terminée. Lis le résultat, puis joue l'autre essai.";
    setTimeout(() => {
      d === 100 ? Son.victoire() : Son.defaite();
      voile(`<h2>${d === 100 ? "Mission réussie" : d > 0 ? "Service fragilisé" : "Service perdu"}</h2>
        <p class="etoiles">${[0, 1, 2].map(i => `<span style="animation-delay:${i * 0.25}s" class="${i < etoiles ? "on" : ""}">★</span>`).join("")}</p>
        <p>Service disponible <b>${d} %</b> du temps<br>Postes touchés <b>${n} sur ${cfg.postes.length}</b><br>Restés isolés à la fin <b>${iso}</b></p>
        ${caches.length ? `<p>Le brouillard cachait encore : <b>${caches.map(p => esc(nom(p))).join(", ")}</b></p>` : ""}
        <p>${iso ? "Défi bonus : remets-les en service sans laisser revenir le virus." : d === 100 ? "Bravo, tous les postes sont branchés !" : ""}</p>
        <button id="voir" class="gros">Revoir le réseau</button>`);
      $("voir").onclick = () => voile("");
      if (d === 100) for (let i = 0; i < 14; i++) setTimeout(() => R.eclats(Math.random() * L, Math.random() * H * 0.6, [C.menthe, C.soleil, C.rose, C.violet][i % 4], 45, 10), i * 130);
    }, 1300);
    envoyer("setComponentValue", { value: { actions }, dataType: "json" });
  }

  function attaque() {
    voile(""); joue = true; sim.t = 1; Son.alerte();
    raconter(); $("scene").classList.add("alerte");
    setTimeout(() => $("scene").classList.remove("alerte"), 1600);
    $("suivant").disabled = false; rafraichir();
  }
  function piege() {
    const p = PIEGES[cfg.piege || 0];
    Son.note(880, 0.1); Son.note(1175, 0.15, 0.12);
    voile(`<div class="popup"><p>Sur l'écran de <b>${esc(nom(cfg.patient_zero))}</b></p><h2>${p[0]}</h2><p>${p[1]}</p><button id="oui" class="gros appat">${p[2]}</button></div>`);
    $("oui").onclick = attaque;
  }

  voile(`<h2>${esc(cfg.entreprise)}</h2>
    <ul class="regles"><li><i class="ic iso"></i><span><b>Isoler</b> = débrancher un PC du réseau. Le virus ne passe plus, mais ce PC ne rend plus service.</span></li>
    <li><i class="ic res"></i><span><b>Restaurer</b> = le réinstaller proprement et le rebrancher (possible au tour d'après). Bonus : finis sans poste isolé.</span></li>
    <li><i class="ic svc"></i><span>Protège <b>★ ${esc(nom(cfg.service))}</b> : c'est le service prioritaire.</span></li></ul>
    ${cfg.brouillard ? "<p><b>Mode Brouillard :</b> une infection récente est invisible et les sauts du virus ne sont pas annoncés.</p>" : ""}
    <button id="go" class="gros">Lancer la journée</button>`);
  $("go").onclick = () => { Son.activer(); voile(""); $("consigne").textContent = "Une journée tranquille au bureau…"; setTimeout(piege, 2200); };
  $("suivant").onclick = suivant;
  $("auto").onclick = () => {
    if (auto) { clearInterval(auto); auto = null; } else auto = setInterval(suivant, 3000);
    $("auto").textContent = `Lecture auto : ${auto ? "oui" : "non"}`;
  };
  $("son").onclick = () => { Son.muet = !Son.muet; $("son").textContent = `Son : ${Son.muet ? "non" : "oui"}`; };
  $("cv").onclick = e => { const p = R.posteSous(e); if (p) decider(p); };
  $("cv").onmousemove = e => { R.survol = joue ? R.posteSous(e) : null; $("cv").style.cursor = R.survol ? "pointer" : "default"; };
  rafraichir();
  return t => R.dessiner(t);
}
