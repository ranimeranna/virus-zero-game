// Tout ce qui est dessiné sur les <canvas> : virus, postes, liens et effets.
const C = { nuit: "#1e1452", rose: "#ff4d8d", menthe: "#3df2c9", soleil: "#ffd23f", creme: "#fff7e8", violet: "#7b5cff", gris: "#9b95c4" };
const CALME = matchMedia("(prefers-reduced-motion: reduce)").matches;
const L = 1000, H = 620; // taille logique du dessin

function rond(g, x, y, r, couleur) { g.fillStyle = couleur; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
function boite(g, x, y, w, h, r, couleur) { g.fillStyle = couleur; g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); }

// La mascotte « Zéro » : une boule à piques qui regarde sa cible.
function dessinerVirus(g, x, y, r, temps, regard, couleur = C.rose) {
  g.save(); g.translate(x, y);
  g.strokeStyle = couleur; g.lineCap = "round"; g.lineWidth = r * 0.17;
  for (let i = 0; i < 11; i++) {
    const a = i * Math.PI * 2 / 11 + temps * 0.6, long = r * (1.38 + 0.13 * Math.sin(temps * 4 + i * 2));
    g.beginPath(); g.moveTo(Math.cos(a) * r * 0.8, Math.sin(a) * r * 0.8); g.lineTo(Math.cos(a) * long, Math.sin(a) * long); g.stroke();
    rond(g, Math.cos(a) * long, Math.sin(a) * long, r * 0.14, couleur);
  }
  g.beginPath();
  for (let i = 0; i <= 40; i++) {
    const a = i / 40 * Math.PI * 2, rr = r * (1 + 0.05 * Math.sin(a * 5 + temps * 5));
    g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr);
  }
  g.fillStyle = couleur; g.fill();
  rond(g, -r * 0.35, -r * 0.42, r * 0.16, "#ffffff55");
  const dx = regard ? regard[0] - x : 0, dy = regard ? regard[1] - y : 1, n = Math.hypot(dx, dy) || 1;
  for (const c of [-1, 1]) {
    rond(g, c * r * 0.36, -r * 0.1, r * 0.3, "#fff");
    rond(g, c * r * 0.36 + dx / n * r * 0.12, -r * 0.1 + dy / n * r * 0.12, r * 0.14, C.nuit);
  }
  g.strokeStyle = C.nuit; g.lineWidth = r * 0.12;
  g.beginPath(); g.moveTo(-r * 0.62, -r * 0.55); g.lineTo(-r * 0.14, -r * 0.34); g.moveTo(r * 0.62, -r * 0.55); g.lineTo(r * 0.14, -r * 0.34); g.stroke();
  g.fillStyle = C.nuit; g.beginPath(); g.arc(0, r * 0.3, r * 0.4, 0, Math.PI); g.fill();
  g.fillStyle = "#fff";
  for (const c of [-0.22, 0.1]) { g.beginPath(); g.moveTo(c * r, r * 0.3); g.lineTo((c + 0.12) * r, r * 0.3); g.lineTo((c + 0.06) * r, r * 0.47); g.fill(); }
  g.restore();
}

// Placement des postes : les liens agissent comme des ressorts (toujours le même résultat).
function placer(cfg) {
  const n = cfg.postes.length;
  const P = cfg.postes.map((_, i) => [Math.cos(i * 2 * Math.PI / n + 3.1) * 200, Math.sin(i * 2 * Math.PI / n + 3.1) * 140]);
  const idx = Object.fromEntries(cfg.postes.map((p, i) => [p, i]));
  for (let k = 0; k < 500; k++) {
    const F = P.map(([x, y]) => [-x * 0.004, -y * 0.009]);
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) if (i !== j) {
      const dx = P[i][0] - P[j][0], dy = P[i][1] - P[j][1], d2 = dx * dx + dy * dy + 1;
      F[i][0] += dx / d2 * 900; F[i][1] += dy / d2 * 900;
    }
    for (const [a, b] of cfg.liens) {
      const i = idx[a], j = idx[b], dx = P[j][0] - P[i][0], dy = P[j][1] - P[i][1], d = Math.hypot(dx, dy) || 1;
      const f = (d - 170) * 0.02;
      F[i][0] += dx / d * f; F[i][1] += dy / d * f; F[j][0] -= dx / d * f; F[j][1] -= dy / d * f;
    }
    P.forEach((p, i) => { p[0] += Math.max(-6, Math.min(6, F[i][0])); p[1] += Math.max(-6, Math.min(6, F[i][1])); });
  }
  const xs = P.map(p => p[0]), ys = P.map(p => p[1]);
  const mettre = (v, vs, a, b) => Math.max(...vs) - Math.min(...vs) < 30 ? (a + b) / 2 : a + (v - Math.min(...vs)) / (Math.max(...vs) - Math.min(...vs)) * (b - a);
  return Object.fromEntries(cfg.postes.map((p, i) => [p, [mettre(P[i][0], xs, 95, L - 95), mettre(P[i][1], ys, 95, H - 105)]]));
}

class Reseau {
  constructor(canvas, cfg) {
    this.cv = canvas; this.g = canvas.getContext("2d"); this.cfg = cfg; this.pos = placer(cfg);
    this.etat = {}; cfg.postes.forEach(p => (this.etat[p] = { infecte: false, isole: false, altere: false }));
    this.menaces = []; this.particules = []; this.ondes = []; this.sauts = []; this.textes = [];
    this.secousse = 0; this.survol = null;
    const d = Math.min(devicePixelRatio || 1, 2); canvas.width = L * d; canvas.height = H * d; this.d = d;
  }
  point(e) { const r = this.cv.getBoundingClientRect(); return [(e.clientX - r.left) * L / r.width, (e.clientY - r.top) * H / r.height]; }
  posteSous(e) { const [x, y] = this.point(e); return this.cfg.postes.find(p => Math.hypot(x - this.pos[p][0], y - this.pos[p][1]) < 66) || null; }
  eclats(x, y, couleur, n = 30, force = 7) {
    for (let i = 0; i < n; i++) {
      const a = Math.random() * 7, v = 1 + Math.random() * force;
      this.particules.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, vie: 1, couleur, r: 2 + Math.random() * 5 });
    }
  }
  onde(x, y, couleur) { this.ondes.push({ x, y, couleur, r: 20, vie: 1 }); }
  texte(x, y, texte, couleur) { this.textes.push({ x, y, texte, couleur, vie: 1 }); }

  // Transforme les lignes du journal en effets visuels.
  evenements(liste) {
    for (const e of liste) {
      const [x, y] = this.pos[e.poste];
      if (e.evenement === "infecté") {
        const source = e.cause.startsWith("propagation depuis ") ? this.pos[e.cause.slice(19)] : [x, -90];
        this.sauts.push({ de: source, vers: [x, y], k: 0 });
      } else if (e.evenement === "infection découverte") { this.onde(x, y, C.rose); this.texte(x, y - 90, "Découvert !", C.rose); }
      else if (e.evenement === "isolé") { this.onde(x, y, C.menthe); this.eclats(x, y, C.menthe, 24); this.texte(x, y - 90, "Isolé !", C.menthe); }
      else if (e.evenement === "restauré") { this.onde(x, y, C.soleil); this.eclats(x, y, C.soleil, 40, 5); this.texte(x, y - 90, "Comme neuf !", C.soleil); }
      else if (e.evenement === "propagation bloquée") this.texte(x, y - 90, "Bloqué !", C.menthe);
      else if (e.evenement === "service interrompu") { this.texte(x, y - 118, "Service coupé !", C.rose); this.secousse = 16; }
      else if (e.evenement === "service rétabli") this.texte(x, y - 118, "Service rétabli", C.soleil);
    }
  }

  dessiner(temps) {
    const g = this.g, P = this.pos;
    g.setTransform(this.d, 0, 0, this.d, 0, 0); g.clearRect(0, 0, L, H);
    if (this.secousse > 0.5 && !CALME) { g.translate((Math.random() - 0.5) * this.secousse, (Math.random() - 0.5) * this.secousse); this.secousse *= 0.9; }

    for (const [a, b] of this.cfg.liens) {
      const coupe = this.etat[a].isole || this.etat[b].isole, sale = this.etat[a].infecte && this.etat[b].infecte;
      g.lineWidth = 5; g.strokeStyle = coupe ? "#3df2c955" : sale ? "#ff4d8daa" : "#7b5cff99";
      g.setLineDash(coupe ? [4, 14] : []);
      g.beginPath(); g.moveTo(...P[a]); g.lineTo(...P[b]); g.stroke(); g.setLineDash([]);
      const mx = (P[a][0] + P[b][0]) / 2, my = (P[a][1] + P[b][1]) / 2;
      if (coupe) { g.strokeStyle = C.menthe; g.lineWidth = 5; g.beginPath(); g.moveTo(mx - 9, my - 9); g.lineTo(mx + 9, my + 9); g.moveTo(mx + 9, my - 9); g.lineTo(mx - 9, my + 9); g.stroke(); }
      else for (let i = 0; i < 2; i++) { // paquets de données qui circulent
        const k = (temps * 0.25 + i / 2) % 1, q = i ? 1 - k : k;
        rond(g, P[a][0] + (P[b][0] - P[a][0]) * q, P[a][1] + (P[b][1] - P[a][1]) * q, 4, sale ? C.rose : C.menthe);
      }
    }

    for (const [a, b] of this.menaces) { // le virus prépare son saut
      g.strokeStyle = C.rose; g.lineWidth = 6; g.setLineDash([14, 12]); g.lineDashOffset = -temps * 70;
      g.beginPath(); g.moveTo(...P[a]); g.lineTo(...P[b]); g.stroke(); g.setLineDash([]);
      const k = 0.36 + 0.07 * Math.sin(temps * 6);
      dessinerVirus(g, P[a][0] + (P[b][0] - P[a][0]) * k, P[a][1] + (P[b][1] - P[a][1]) * k, 14, temps, P[b]);
    }

    this.cfg.postes.forEach((p, i) => this.poste(p, i, temps));

    this.sauts = this.sauts.filter(s => {
      s.k += 0.028;
      const x = s.de[0] + (s.vers[0] - s.de[0]) * s.k, y = s.de[1] + (s.vers[1] - s.de[1]) * s.k - Math.sin(Math.PI * s.k) * 110;
      this.particules.push({ x, y, vx: 0, vy: 0.5, vie: 0.6, couleur: C.rose, r: 9 });
      dessinerVirus(g, x, y, 24, temps * 4, s.vers);
      if (s.k < 1) return true;
      this.eclats(...s.vers, C.rose, 46, 9); this.onde(...s.vers, C.rose); this.secousse = 12;
      return false;
    });
    this.ondes = this.ondes.filter(o => {
      o.r += 6; o.vie -= 0.025; g.globalAlpha = Math.max(0, o.vie); g.strokeStyle = o.couleur; g.lineWidth = 8 * o.vie;
      g.beginPath(); g.arc(o.x, o.y, o.r, 0, 7); g.stroke(); g.globalAlpha = 1; return o.vie > 0;
    });
    this.particules = this.particules.filter(q => {
      q.x += q.vx; q.y += q.vy; q.vy += 0.12; q.vie -= 0.022; g.globalAlpha = Math.max(0, q.vie);
      rond(g, q.x, q.y, Math.max(0, q.r * q.vie), q.couleur); g.globalAlpha = 1; return q.vie > 0;
    });
    this.textes = this.textes.filter(t => {
      t.y -= 0.5; t.vie -= 0.009; g.globalAlpha = Math.max(0, Math.min(1, t.vie * 2));
      g.font = "30px 'Lilita One', sans-serif"; g.textAlign = "center"; g.lineWidth = 6; g.strokeStyle = C.nuit;
      g.strokeText(t.texte, t.x, t.y); g.fillStyle = t.couleur; g.fillText(t.texte, t.x, t.y); g.globalAlpha = 1; return t.vie > 0;
    });
  }

  poste(p, i, temps) {
    const g = this.g, e = this.etat[p], [x, y] = this.pos[p], service = p === this.cfg.service;
    const cache = this.sauts.some(s => s.vers[0] === x && s.vers[1] === y); // le virus n'est pas encore arrivé
    const infecte = e.infecte && !cache, risque = this.menaces.some(m => m[1] === p);
    const flotte = CALME ? 0 : Math.sin(temps * 1.8 + i) * 3;
    g.save(); g.translate(x, y + flotte);
    if (this.survol === p) g.scale(1.1, 1.1);
    const halo = g.createRadialGradient(0, 0, 10, 0, 0, 82);
    halo.addColorStop(0, infecte ? "#ff4d8d88" : service ? "#ffd23f66" : "#7b5cff55"); halo.addColorStop(1, "#00000000");
    rond(g, 0, 0, 82, halo);
    if (service) { // battement du service prioritaire
      const k = (temps * 0.9) % 1;
      g.strokeStyle = e.isole || e.altere ? C.rose : C.soleil; g.globalAlpha = 1 - k; g.lineWidth = 4;
      g.beginPath(); g.arc(0, 0, 52 + k * 34, 0, 7); g.stroke(); g.globalAlpha = 1;
    }
    if (risque) { g.strokeStyle = "#ff9f1c"; g.lineWidth = 5; g.setLineDash([10, 9]); g.lineDashOffset = temps * 40; g.beginPath(); g.arc(0, 0, 60, 0, 7); g.stroke(); g.setLineDash([]); }

    // l'ordinateur et son visage
    boite(g, -8, 22, 16, 16, 3, C.gris); boite(g, -28, 36, 56, 9, 4, C.gris);
    boite(g, -46, -36, 92, 62, 12, infecte ? C.rose : service ? C.soleil : C.creme);
    boite(g, -39, -29, 78, 48, 7, infecte ? "#4a0f3a" : "#2b1d70");
    const trait = infecte ? C.rose : e.isole ? C.gris : C.menthe;
    g.strokeStyle = trait; g.lineWidth = 4; g.lineCap = "round";
    for (const c of [-17, 17]) {
      if (infecte) { g.beginPath(); g.moveTo(c - 6, -18); g.lineTo(c + 6, -6); g.moveTo(c + 6, -18); g.lineTo(c - 6, -6); g.stroke(); }
      else if (e.isole) { g.beginPath(); g.moveTo(c - 7, -11); g.lineTo(c + 7, -11); g.stroke(); }
      else rond(g, c, -12, (temps + i * 1.7) % 4 < 0.15 ? 1 : risque ? 8 : 6, trait);
    }
    g.beginPath();
    if (infecte) for (let k = 0; k <= 6; k++) g.lineTo(-18 + k * 6, 8 + (k % 2) * 6);
    else if (risque) g.arc(0, 9, 6, 0, 7);
    else g.arc(0, 0, 13, 0.6, Math.PI - 0.6);
    g.stroke();
    if (e.altere && !cache) for (let k = 0; k < 4; k++) boite(g, -39 + Math.random() * 50, -29 + Math.random() * 42, 8 + Math.random() * 26, 4, 0, k % 2 ? C.rose : C.menthe);
    if (infecte) for (let k = 0; k < 3; k++) {
      const a = temps * 2.2 + k * 2.09;
      dessinerVirus(g, Math.cos(a) * 62, Math.sin(a) * 40, 9, temps * 3, [0, 0]);
    }
    if (e.isole) { // bouclier hexagonal
      g.rotate(CALME ? 0 : Math.sin(temps) * 0.08);
      g.beginPath();
      for (let k = 0; k < 6; k++) g.lineTo(Math.cos(k * Math.PI / 3) * 66, Math.sin(k * Math.PI / 3) * 66);
      g.closePath(); g.fillStyle = "#3df2c930"; g.fill(); g.strokeStyle = C.menthe; g.lineWidth = 5; g.stroke();
    }
    g.restore();
    if (this.cfg.sansNoms) return;

    const nom = `${service ? "★ " : ""}${this.cfg.employes[p] || p}`;
    g.font = "22px 'Lilita One', sans-serif"; g.textAlign = "center";
    const w = g.measureText(nom).width + 22;
    boite(g, x - w / 2, y + 54, w, 30, 15, service ? C.soleil : "#140c3dee");
    g.fillStyle = service ? C.nuit : C.creme; g.fillText(nom, x, y + 76);
    if (p !== (this.cfg.employes[p] || p)) { g.font = "15px Nunito, sans-serif"; g.fillStyle = C.gris; g.fillText(p, x, y + 100); }
  }
}
