# Tuto YouTube : un jeu comme Minecraft, en Python

Le code de la vidéo de Mr Jalapeños « Comment Minecraft est fabriqué ». Tout est à nous : le code, les textures, les sons et les monstres.
Projet non officiel, sans lien avec Mojang ni Microsoft.

## Lancer

Il faut Python 3.10 ou plus récent, et raylib :

```
pip install raylib
```

(Windows : `py -m pip install raylib`. Mac : `python3 -m pip install raylib`.)

Puis, dans le dossier d'une étape ou dans `jeu-complet` :

```
python jeu.py
```

## Les six étapes

| Dossier | Ce qu'on ajoute |
|---|---|
| `etape-1` | La fenêtre, et la boucle du jeu |
| `etape-2` | La classe `Monde` : un dictionnaire de blocs, et une seed |
| `etape-3` | Ce qu'on voit : seulement les blocs à l'air libre, avec leurs textures |
| `etape-4` | Toi : les classes `Vivant` et `Joueur`, pour marcher, sauter, tomber |
| `etape-5` | Creuser et poser |
| `etape-6` | Les monstres : la classe `Creature`, et le Boumignon |

Souris pour regarder, `Z Q S D` pour marcher, espace pour sauter, clic gauche pour casser, clic droit pour poser, Échap pour quitter.

## `jeu-complet`

Les mêmes idées en plus grand : la lumière, le jour et la nuit, le butin, l'atelier, les bombes, les sons.
`E` ouvre l'atelier. `dessins.py` refabrique les textures et les sons.

Tu veux ton propre pack ? Change les images de `packs/`.
