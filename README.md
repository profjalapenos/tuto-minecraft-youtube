# Tuto YouTube : un jeu comme Minecraft, en Python

Le code de [la vidéo de Mr Jalapeños](https://www.youtube.com/watch?v=Ljk8zCvBiDQ) : six étapes, puis le jeu complet.

## Lancer le jeu

1. Installe [Python](https://www.python.org/downloads/) 3.10 ou plus. Sur Mac, celui d'origine est trop vieux : `python3 --version` pour vérifier.
2. Télécharge le projet : bouton vert **Code**, puis **Download ZIP**.
3. Ouvre un terminal dans le dossier, et tape :

**Windows**

```
py -m pip install raylib
cd jeu-complet
py jeu.py
```

**Mac et Linux**

```
python3 -m venv .venv
source .venv/bin/activate
pip install raylib
cd jeu-complet
python jeu.py
```

Sur Ubuntu ou Debian, si la première ligne rate : `sudo apt install python3-venv`.

Tu as déjà [uv](https://docs.astral.sh/uv/) ? Une seule ligne, dans `jeu-complet` : `uv run --python 3.12 --with raylib python jeu.py`

Pour voir une étape de la vidéo, remplace `jeu-complet` par `etape-1`, `etape-2`…

## Les touches

| Touche | Action |
|---|---|
| Souris | Regarder |
| `Z Q S D` (ou `W A S D`) | Marcher |
| Espace | Sauter |
| Clic gauche / clic droit | Casser / poser |
| `E` | L'atelier (jeu complet) |
| Échap | Quitter |

## Les étapes

1. La fenêtre
2. Le monde
3. Ce qu'on voit
4. Toi
5. Creuser et poser
6. Les monstres

Projet non officiel, sans lien avec Mojang ni Microsoft. Le code, les textures, les sons et les monstres sont faits maison.
