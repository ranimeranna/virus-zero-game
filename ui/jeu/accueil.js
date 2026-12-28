// L'animation d'ouverture : Zéro saute de PC en PC, puis un bouclier nettoie tout.
function lancerAccueil() {
  $("app").innerHTML = `<div class="affiche"><canvas id="cv"></canvas>
    <h1 aria-label="Virus Zéro">${[..."Virus Zéro"].map((l, i) => `<span style="animation-delay:${i * 0.07}s">${l === " " ? "&nbsp;" : l}</span>`).join("")}</h1>
    <p>Un clic de trop et le virus entre. Arrête-le sans couper le service.</p></div>`;
  const postes = ["a", "b", "c", "d", "e", "f", "g"];
  const cfg = { postes, sansNoms: true, employes: {}, service: "d",
    liens: [["a","b"],["b","c"],["c","d"],["d","e"],["e","f"],["f","g"],["g","a"],["b","d"],["d","f"]] };
  const cv = $("cv"), R = new Reseau(cv, cfg);
  R.pos = { a: [110, 330], b: [230, 500], c: [395, 415], d: [515, 535], e: [640, 410], f: [780, 505], g: [895, 320] };
  const route = ["a", "b", "c", "d", "e", "f", "g"];
  let pas = 0, souris = [500, 300], boss = { x: 860, y: 110 };
  setInterval(() => {
    if (pas < route.length) {
      const p = route[pas];
      R.etat[p] = { infecte: true };
      R.evenements([{ poste: p, evenement: "infecté", cause: pas ? "propagation depuis " + route[pas - 1] : "patient zéro" }]);
    } else if (pas === route.length + 1) {
      postes.forEach(p => { R.etat[p] = { isole: true }; R.onde(...R.pos[p], C.menthe); R.eclats(...R.pos[p], C.menthe, 30); });
    } else if (pas === route.length + 4) { postes.forEach(p => (R.etat[p] = {})); pas = -1; }
    pas++;
  }, 850);
  cv.onmousemove = e => (souris = R.point(e));
  cv.onclick = e => { const [x, y] = R.point(e); R.eclats(x, y, [C.rose, C.soleil, C.menthe][Math.floor(Math.random() * 3)], 60, 11); R.onde(x, y, C.violet); };
  ajusterHauteur();
  return t => {
    R.dessiner(t);
    // Zéro reste dans un coin (du côté de la souris) pour ne pas cacher le titre.
    boss.x += ((souris[0] < 500 ? 80 : 920) - boss.x) * 0.03;
    boss.y = 115 + Math.sin(t * 1.6) * 18;
    dessinerVirus(R.g, boss.x, boss.y, 46, t, souris);
  };
}
