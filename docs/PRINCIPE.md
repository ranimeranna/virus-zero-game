# Le principe du projet

## L'histoire
Une entreprise fictive a des ordinateurs reliés entre eux. L'un d'eux est infecté (le
**patient zéro**). Le virus peut passer d'un poste à ses voisins. Un des postes assure un
**service prioritaire** (serveur de ventes, dossiers patients...) qui doit continuer à répondre.

## Le graphe
Un poste est un **sommet**, une connexion est un **lien**. Exemple : `A — B — C`.
Le virus ne peut aller de A à C qu'en passant par B : B est un **poste intermédiaire**.

## Les deux décisions
- **Isoler** : couper les connexions d'un poste (comme débrancher son câble réseau).
  Le virus ne passe plus, mais le poste ne rend plus de service aux autres.
- **Restaurer** : réinstaller un poste isolé depuis une sauvegarde saine et le rebrancher.
  Il redevient sain, ses fichiers aussi, mais il peut être réinfecté.

## Le temps
La simulation avance par **tours**. À chaque tour, dans cet ordre :
1. les décisions du joueur sont appliquées ;
2. chaque poste infecté avant ce tour tente de contaminer ses voisins ;
3. les fichiers factices des postes infectés avant ce tour sont altérés ;
4. on vérifie si le service répond (ni isolé, ni fichiers altérés).

## La graine
La propagation a une probabilité. Pour pouvoir rejouer, le hasard est calculé à partir de
`(graine, tour, source, cible)`. Même graine et mêmes décisions donnent le même journal.
Les essais A et B affrontent donc le même hasard : seule la décision change.

## Mesurer le résultat
- **Disponibilité** : pourcentage des tours où le service prioritaire répond.
- **Postes touchés** : nombre de postes infectés au moins une fois.

- **Postes isolés à la fin** : postes encore débranchés quand la partie se termine.

Notre règle : **1. la disponibilité, 2. les postes touchés, 3. à égalité, les postes restés isolés**.
Les deux premiers critères viennent de l'énoncé. Le troisième est notre ajout : il donne un
intérêt à la restauration.

## Les limites du modèle (à dire à l'oral)
- Le virus est abstrait : aucun code malveillant, aucun réseau réel.
- Un poste isolé compte comme « service coupé ».
- La restauration est immédiate et toujours réussie.
- Le « tour de l'alerte » représente le temps mis pour détecter l'attaque.
