// Outils partagés : échange avec Streamlit, sons, texte.
const $ = id => document.getElementById(id);
const esc = x => String(x).replace(/[&<>"]/g, c => "&#" + c.charCodeAt(0) + ";");
const envoyer = (type, donnees = {}) => parent.postMessage({ isStreamlitMessage: true, type: "streamlit:" + type, ...donnees }, "*");
const ajusterHauteur = () => envoyer("setFrameHeight", { height: $("app").offsetHeight + 8 });

const Son = {
  ctx: null, muet: false,
  activer() { this.ctx = this.ctx || new AudioContext(); this.ctx.resume(); },
  note(f, duree = 0.15, quand = 0, forme = "triangle", glisse = 0) {
    if (!this.ctx || this.muet) return;
    const o = this.ctx.createOscillator(), g = this.ctx.createGain(), t = this.ctx.currentTime + quand;
    o.type = forme; o.frequency.setValueAtTime(f, t);
    if (glisse) o.frequency.exponentialRampToValueAtTime(glisse, t + duree);
    g.gain.setValueAtTime(0.09, t); g.gain.exponentialRampToValueAtTime(0.001, t + duree);
    o.connect(g); g.connect(this.ctx.destination); o.start(t); o.stop(t + duree);
  },
  alerte() { [0, 0.22, 0.44].forEach(q => this.note(880, 0.18, q, "square", 440)); },
  infection() { this.note(300, 0.35, 0, "sawtooth", 60); },
  bouclier() { this.note(300, 0.3, 0, "triangle", 1200); },
  soin() { [523, 659, 784].forEach((f, i) => this.note(f, 0.18, i * 0.08)); },
  victoire() { [523, 659, 784, 1046].forEach((f, i) => this.note(f, 0.3, i * 0.13)); },
  defaite() { [392, 330, 262].forEach((f, i) => this.note(f, 0.35, i * 0.22, "sawtooth")); },
};
