# Balle de match

Le clip « Balle de match » du TT Saint Jory : le gymnase ferme pour remplacer ses vieilles lampes par des panneaux LED, puis la
lumière revient sur une balle de match. Tout est du code, rendu par [Bloodshot](https://github.com/anomalyco/bloodshot)
(images, animation, son et montage).

Chaque commit correspond à une étape du travail. Les versions importantes portent une étiquette :

| Étiquette | Version |
|---|---|
| `realiste-v1` | premier film réaliste, horizontal, 24,8 s |
| `realiste-vertical` | version réaliste verticale, gestes refaits |
| `cartoon-v1` | version dessin animé, 28 s |
| `cartoon-v2` | deuxième montage du dessin animé, 26,8 s |

Les films finis sont dans les [Releases](../../releases).

## Contenu

| Dossier | Ce qu'on y trouve |
|---|---|
| `src/examples/flagship/balle_de_match/` | joueurs, gestes, échange, caméras, effets, son, titres |
| `src/examples/flagship/salle_stj/` | gymnase, table, panneaux LED, show lumière, public |
| `assets/club/` | images du club, tenues, bannières, sons |
| `assets/cartoon/` | personnages du dessin animé (à partir de `cartoon-v1`), fabriqués par `perso/export.py` dans Blender |
| `assets/makehuman/` | base des corps, MakeHuman, CC0 |
| `outils/`, `perso/`, scripts `.sh` | rendu, contrôle automatique des gestes, fabrication des personnages et des sons |

## Refaire un rendu

Le dépôt contient seulement ce qui s'ajoute à Bloodshot. La version de Bloodshot utilisée est notée dans `VERSION-BLOODSHOT.txt`.

```bash
git clone https://github.com/anomalyco/bloodshot && git -C bloodshot checkout dfe2abf
cp -R balle-de-match/{src,assets,outils,perso} bloodshot/   # perso/ existe à partir de cartoon-v1
cp balle-de-match/*.sh bloodshot/
cd bloodshot && ./scripts/bloodshot build balle_de_match
```

Avant la compilation, installer les outils de Bloodshot comme l'explique son `docs/setup.md`. Les quatre versions étiquetées ont été
recompilées à partir de ce dépôt, avec une image de contrôle chacune.

Dans quelques scripts, `/chemin/vers/stj-3d` est à remplacer par le vrai dossier de travail.

## Différences avec le dossier de travail

- Le joueur réaliste du dépôt est un personnage inventé. Une variante personnalisée du joueur n'est pas publiée, et le code a été
  adapté pour s'en passer.
- Les photos de référence, les images intermédiaires, les brouillons et les programmes compilés ne sont pas publiés.
- Entre deux tours de la version 2 du dessin animé, seul le code avait été sauvegardé : les images et les sons de cette version
  arrivent ensemble au tour 13.

## Droits

Les crédits obligatoires (musique et sons) sont dans [CREDITS.md](CREDITS.md). Bloodshot est sous licence MIT. Le nom, le logo et la tenue
du TT Saint Jory appartiennent au club.
