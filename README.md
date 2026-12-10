# Hex & Hell

**Hex & Hell** est un roguelike en 2D mêlant magie, combats et bullet hell, dans un univers infernal en pixel art.

Incarnez un mage, affrontez des hordes de démons et développez votre puissance en combinant différentes améliorations et sorts au fil de votre aventure.

Chaque partie est différente. Chaque choix influence votre manière de jouer.

**Un seul objectif : survivre jusqu'au boss final et le vaincre.**

---

## 🎮 Comment jouer ?

### Déroulement d'une partie

Vous commencez votre aventure avec une attaque de base et deux emplacements de sorts vides.

1. Éliminez tous les ennemis de la salle.
2. Approchez-vous des trois portes situées en haut de la salle.
3. Placez-vous devant une porte pour qu'elle s'ouvre et révèle sa récompense.
4. Comparez les différentes récompenses en vous déplaçant devant chaque porte.
5. Franchissez la porte de votre choix pour récupérer son amélioration et accéder à la salle suivante.

Chaque porte propose une récompense différente. Vous ne pouvez en choisir qu'une seule par salle.

À chaque changement de salle, vous passez au **Tier** supérieur. Les ennemis deviennent progressivement plus résistants et plus dangereux.

Les salles sont sélectionnées aléatoirement parmi celles disponibles pour chaque Tier.

### Progression

| Tier | Contenu |
|:----:|---------|
| 0 | Première salle |
| 1 | Difficulté croissante |
| 2 | Difficulté croissante |
| 3 | Difficulté croissante |
| 4 | Dernière salle avant le boss |
| 5 | Boss final |

La version actuelle contient un seul boss.

Vaincre ce dernier vous permet de remporter la partie.

En cas de mort définitive, votre progression et vos améliorations sont perdues. Vous devrez recommencer une nouvelle partie.

---

## ⚔️ Système de combat

### Attaque principale

Votre personnage tire dans la direction vers laquelle il est orienté.

Maintenez la touche de tir pour attaquer en continu. Pendant le tir, votre direction de visée reste verrouillée, ce qui vous permet de vous déplacer librement tout en continuant à tirer dans la même direction.

Relâchez la touche de tir pour changer votre orientation.

> Tirer réduit votre vitesse de déplacement de 20 %. Pensez à relâcher votre attaque pour esquiver plus facilement.

### Sorts

Vous disposez de deux emplacements de sorts actifs.

Les sorts peuvent être obtenus grâce aux récompenses proposées par les portes. Chaque sort possède ses propres effets et son propre temps de recharge.

Si vous récupérez un nouveau sort alors que vos deux emplacements sont occupés, l'un de vos sorts sera remplacé aléatoirement.

### Améliorations

Au cours de votre aventure, vous pourrez obtenir plusieurs types de récompenses.

- **Statistiques** — Augmentation des dégâts, de la vie maximale, de la vitesse de déplacement, de la cadence de tir, etc.
- **Attaques élémentaires** — Modification de votre attaque principale et de ses propriétés.
- **Améliorations spéciales** — Modification du comportement de vos projectiles et de vos capacités.
- **Sorts actifs** — Nouvelles capacités utilisables en combat.
- **Consommables** — Effets immédiats, comme la récupération de points de vie.

Combinez vos améliorations pour créer votre propre build.

### Éléments

Six éléments sont actuellement présents dans le jeu.

| Élément |
|---------|
| 🔥 Feu |
| ❄️ Glace |
| ⚡ Foudre |
| 🌪️ Air |
| 🩸 Sang |
| ☢️ Radiation |

---

## ⌨️ Commandes

### Clavier

| Touche | Action |
|--------|--------|
| `Z Q S D` | Se déplacer |
| `W A S D` | Se déplacer (QWERTY) |
| `↑` `←` `↓` `→` | Se déplacer |
| `L` ou `Espace` | Tirer (maintenir pour tirer en continu) |
| `J` | Utiliser le premier sort |
| `K` | Utiliser le deuxième sort |
| `Tab` | Afficher ou masquer les améliorations obtenues |
| `Échap` | Mettre en pause ou reprendre la partie |

### Navigation dans les menus

| Touche | Action |
|--------|--------|
| `↑` / `↓` ou `Z` / `S` | Naviguer dans le menu |
| `Entrée` | Valider une sélection |
| `Espace` | Valider dans le menu principal |
| `Échap` | Revenir depuis les paramètres ou fermer la pause |

### Manette

Le jeu dispose également d'une prise en charge expérimentale des manettes.

| Contrôle | Action |
|----------|--------|
| Stick gauche | Se déplacer |
| Bouton 0 | Tirer / Valider |
| Bouton 2 | Utiliser le premier sort |
| Bouton 1 | Utiliser le deuxième sort |

> [!IMPORTANT]
> La version stable V1 disponible sur la branche `main` est principalement prévue pour être jouée au clavier.
> La compatibilité avec les manettes est encore en cours de développement et certaines fonctionnalités peuvent ne pas fonctionner correctement.

---

## 🛠️ Mode Debug

Un mode debug est disponible pour tester les différentes mécaniques du jeu, expérimenter des combinaisons d'améliorations ou explorer les salles.

Appuyez sur `F3` ou `3` en pleine partie pour l'activer ou le désactiver.

### Fonctionnalités

- Invulnérabilité aux attaques ennemies.
- Augmentation de la vitesse de déplacement.
- Dégâts de tir extrêmement élevés.
- Affichage des hitbox.
- Affichage des zones d'interaction des portes.
- Affichage permanent des récompenses des portes.
- Affichage des FPS et du nombre d'entités.
- Accès à l'ensemble des améliorations.
- Possibilité de vider instantanément une salle.

### Commandes du mode Debug

| Touche | Action |
|--------|--------|
| `F3` ou `3` | Activer / Désactiver le mode debug |
| `V` | Ouvrir / Fermer le menu des améliorations |
| `←` | Sélectionner l'amélioration précédente |
| `→` | Sélectionner l'amélioration suivante |
| `Entrée` | Obtenir l'amélioration sélectionnée |
| `B` | Éliminer tous les ennemis de la salle actuelle |

Le menu des améliorations suspend temporairement la partie pendant votre sélection.

> [!NOTE]
> Les améliorations obtenues grâce au mode debug sont conservées jusqu'à la fin de la partie, même après sa désactivation.

---

## 💡 Conseils

- Maintenez votre tir pour attaquer tout en reculant.
- Utilisez les déplacements en diagonale pour esquiver les projectiles.
- Consultez les trois récompenses avant de choisir une porte.
- Adaptez vos améliorations aux capacités que vous possédez déjà.
- Gardez un œil sur les temps de recharge de vos sorts.
- Utilisez `Tab` pour consulter votre build pendant la partie.
- Préservez vos points de vie pour le combat final.

---

## 🚧 État du jeu

**Version actuelle : V1 — Stable**

- 5 salles de combat par partie avant le boss
- 20 configurations de salles de combat
- 1 boss final
- 6 éléments
- 23 améliorations, sorts et récompenses
- Support clavier
- Support manette expérimental
- Mode debug

Hex & Hell est toujours en cours de développement.
De nouveaux ennemis, boss, sorts, améliorations et fonctionnalités viendront enrichir le jeu au fil des prochaines versions.

---

## 📖 Améliorations

Retrouvez toutes les améliorations, leurs effets et leurs caractéristiques dans le [Codex de Hex & Hell](./Ameliorations.md).

---

**Good luck, Mage. Welcome to Hell.**