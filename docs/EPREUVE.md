# Préparer l'épreuve de validation

## Le cas A - B - C
Graphe `A — B — C`, A infecté au départ, B porte le service. Graine 7.

| Décision au tour 1 | Service disponible | Postes touchés |
|---|---|---|
| isoler A | 100 % | 1 |
| isoler B | 0 % | 1 |

**01. Rejouer avec la même graine** : page Duel, « Comparer deux décisions sans jouer »,
puis export JSON dans la page Journal et « Rejouer un journal ».

**02. Comparer** : les deux décisions touchent 1 poste. Seule la disponibilité diffère.

**03. Justifier avec le journal** :
- isoler A : `tour 1, B, propagation bloquée (isolement entre A et B)`, aucune ligne
  « service interrompu » ;
- isoler B : même blocage, mais `tour 1, B, service interrompu (poste isolé)`.

Conclusion : isoler A. Les deux arrêtent le virus, une seule garde le service.

## « Le meilleur scénario est celui qui compte le moins de postes touchés » : faux
Clinique, alerte au tour 2 :

| Décision | Service disponible | Postes touchés |
|---|---|---|
| isoler SRV (le serveur) | 13 % | **3** |
| isoler WIFI | 25 % | 7 |
| isoler SEC et WIFI | **100 %** | **3** |

Comparer isoler SRV et isoler WIFI : la première touche moins de postes, mais garde moins
longtemps le service, puisqu'elle coupe elle-même le poste qu'on voulait protéger. La bonne
mesure est de couper les deux chemins **avant** le serveur.

Nuance honnête : le nombre de postes touchés reste un critère utile, mais après la
disponibilité. Une autre organisation pourrait choisir de couper le service pour sauver les
données : c'est un choix de priorité, à annoncer.

## Pourquoi restaurer ? (notre troisième critère)
Clinique, alerte au tour 2 :

| Décisions | Service | Touchés | Isolés à la fin |
|---|---|---|---|
| tour 2 : isoler ACC, WIFI, SEC | 100 % | 3 | 3 |
| les mêmes, puis tour 3 : restaurer les trois | 100 % | 3 | **0** |

La seconde est meilleure : le virus a disparu et tout le monde retravaille. Il faut nettoyer
**aussi la source** (ACC) : sinon, les postes restaurés sont réinfectés.

## Si la prof donne un graphe inédit
1. Page **Mon entreprise** : saisir le graphe (ou importer un JSON au format de `test_abc.json`).
2. Page **Duel** : ouvrir « Rôle de chaque poste » et repérer l'intermédiaire.
3. Choisir deux décisions, lancer le duel.
4. Lire « La preuve par le journal » et le reformuler avec vos mots.
5. Exporter le journal et le rejouer.

Ne présentez pas le tableau des meilleures mesures comme une vérité absolue : il teste au
plus deux isolements, au tour de l'alerte, pour une graine donnée.

## Questions probables
- **Pourquoi la graine ?** Pour que deux décisions affrontent le même hasard et que
  n'importe qui puisse vérifier le résultat.
- **Pourquoi SHA-256 ?** Il donne le même nombre à partir des mêmes données, sur toute machine.
- **Qu'est-ce qu'un point de passage obligé ?** Un poste dont le retrait coupe d'autres postes
  du patient zéro. C'est ce que calcule `roles()`.
- **Est-ce un vrai virus ?** Non : uniquement des états dans un programme.
