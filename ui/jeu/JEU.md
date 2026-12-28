# Dossier ui/jeu

| Fichier | Rôle |
|---|---|
| `index.html` | charge les scripts |
| `main.js` | reçoit la configuration et lance le bon écran ; boucle d'animation |
| `moteur.js` | les règles, identiques au moteur Python |
| `dessin.js` | virus, ordinateurs, boucliers, particules, ondes de choc |
| `jeu.js` | déroulement d'une partie |
| `duel.js` | rejeu côte à côte des essais A et B |
| `accueil.js` | animation d'ouverture |
| `commun.js` | sons (générés par le navigateur), outils |
| `style.css` | habillage et animations CSS |

## L'animation
`requestAnimationFrame` redessine le `<canvas>` environ 60 fois par seconde. La méthode
`Reseau.evenements()` transforme chaque ligne du journal en effet : le virus saute de la
source à la cible, un bouclier apparaît à l'isolement, etc. L'écran montre donc exactement
ce que le journal raconte.

## Mode Brouillard
Activé depuis la page Mission. Une infection reste invisible jusqu'à l'altération des fichiers,
et les prochains sauts ne sont pas annoncés. Tout est révélé à la fin. Les règles, le journal et
la comparaison A/B sont identiques : ce mode est un bonus, pas une demande de l'énoncé.
