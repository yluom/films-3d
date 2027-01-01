# Bonne année 2027

Un réel vertical de 8,6 secondes pour les vœux du TT Saint Jory, publié sur Instagram le 1er janvier 2027. On joue un point en vue à la
première personne contre un bonhomme fait du logo du club. Il finit par un énorme topspin, et la balle s'arrête devant nous avec le vœu.

Le film fini et sa couverture sont dans la [Release](https://github.com/yluom/films-3d/releases/tag/bonne-annee-2027).

| Fichier | Rôle |
|---|---|
| `film.py` | le film : le point, les caméras, les effets |
| `base.py`, `film-v3.py` | les outils, les mains et la salle, repris par `film.py` |
| `bonhomme.py`, `protos.py`, `variantes.py` | le bonhomme, construit à partir de `logo.svg` |
| `etiquette.py`, `etiquette.png` | l'inscription de la balle |
| `son.py`, `outils-son.py`, `son.wav` | la musique et les bruitages, 140 BPM, chaque frappe sur le rythme |
| `couverture.py`, `couverture-filets.py` | les calques 3D de la couverture |
| `couverture.png` | la couverture finie |

## Refaire le film

Il faut Blender 5.3 et ffmpeg, sur un Mac (`protos.py` charge une police de macOS).

```bash
./rythme.sh                            # toutes les images en tout petit, pour juger le rythme
./rendu.sh br 540 48 brouillon.mp4 20  # brouillon avec le son
./final.sh                             # Full HD, environ 20 minutes, écrit ../bonne-annee-2027-v5.mp4
```

Le titre et la mise en page de la couverture ont été ajoutés avec un autre outil, absent de ce dépôt.

## Droits

La musique et les sons sont entièrement fabriqués par le code, sans enregistrement. Police Montserrat : The Montserrat Project Authors,
[SIL Open Font License 1.1](https://openfontlicense.org). Le nom et le logo du TT Saint Jory appartiennent au club.
