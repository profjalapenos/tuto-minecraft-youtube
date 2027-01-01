"""Les blocs, les objets, les recettes : des données, aucun calcul."""
import random
from dataclasses import dataclass

@dataclass
class Bloc:
    nom: str
    dessus: int
    cote: int
    dessous: int
    dur: float         # secondes pour le casser
    lueur: int = 0
    niveau: int = 0    # la pioche qu'il faut : 0 aucune, 1 en bois, 2 en pierre


BLOCS = [None,
         Bloc("Herbe", 0, 1, 2, 0.7), Bloc("Terre", 2, 2, 2, 0.6), Bloc("Pierre", 3, 3, 3, 1.3, 0, 1), Bloc("Sable", 4, 4, 4, 0.5),
         Bloc("Tronc", 6, 5, 6, 1.4), Bloc("Feuilles", 7, 7, 7, 0.25), Bloc("Planches", 8, 8, 8, 0.9), Bloc("Cristal", 9, 9, 9, 2.2, 150, 2),
         Bloc("Brique", 10, 10, 10, 1.5, 0, 1), Bloc("Eau", 11, 11, 11, 0), Bloc("Socle", 12, 12, 12, 9999, 0, 9), Bloc("Lampe", 17, 17, 17, 0.3, 255)]
AIR, HERBE, TERRE, PIERRE, SABLE, TRONC, FEUILLES, PLANCHES, CRISTAL, BRIQUE, EAU, SOCLE, LAMPE = range(13)


@dataclass
class Objet:
    nom: str
    tuile: int
    lueur: int = 0
    degats: int = 2
    pioche: int = 0


PIMENT, BRAISE, SABRE_BOIS, SABRE_PIERRE, LAME_BRAISE, PIOCHE_BOIS, PIOCHE_PIERRE, PIOCHE_CRISTAL, POUDRE, BOMBE, LAME_VOLCAN = range(20, 31)
OBJETS = {PIMENT: Objet("Piment", 27), BRAISE: Objet("Braise", 23, 200),
          SABRE_BOIS: Objet("Sabre en bois", 8, 0, 4), SABRE_PIERRE: Objet("Sabre en pierre", 29, 0, 6), LAME_BRAISE: Objet("Lame de braise", 30, 230, 11),
          PIOCHE_BOIS: Objet("Pioche en bois", 8, 0, 3, 1), PIOCHE_PIERRE: Objet("Pioche en pierre", 29, 0, 3, 2), PIOCHE_CRISTAL: Objet("Pioche en cristal", 17, 120, 4, 3),
          POUDRE: Objet("Poudre de Boumignon", 35, 60), BOMBE: Objet("Bombe", 36, 30), LAME_VOLCAN: Objet("Lame du volcan", 37, 255, 14)}
SABRES, PIOCHES = (SABRE_BOIS, SABRE_PIERRE, LAME_BRAISE, LAME_VOLCAN), (PIOCHE_BOIS, PIOCHE_PIERRE, PIOCHE_CRISTAL)
# ce qu'on obtient, combien, et ce que ça coûte ; un outil s'améliore, il ne se refait pas
RECETTES = [(PLANCHES, 3, {TRONC: 1}), (PIOCHE_BOIS, 1, {PLANCHES: 4}), (SABRE_BOIS, 1, {PLANCHES: 3}),
            (PIOCHE_PIERRE, 1, {PIOCHE_BOIS: 1, PIERRE: 5}), (SABRE_PIERRE, 1, {SABRE_BOIS: 1, PIERRE: 4}), (BRIQUE, 2, {TERRE: 2, PIERRE: 1}),
            (LAMPE, 2, {CRISTAL: 1, PLANCHES: 1}), (PIOCHE_CRISTAL, 1, {PIOCHE_PIERRE: 1, CRISTAL: 4}), (BOMBE, 2, {POUDRE: 2, TERRE: 1}),
            (LAME_BRAISE, 1, {SABRE_PIERRE: 1, CRISTAL: 2, BRAISE: 3}), (LAME_VOLCAN, 1, {LAME_BRAISE: 1, POUDRE: 5, BRAISE: 2})]
# ce que le jeu te conseille, tant que tu ne l'as pas eu en main
CONSEILS = [(TRONC, "Casse un tronc d'arbre : reste appuyé avec le clic gauche"), (PLANCHES, "Appuie sur E : l'atelier. Fais des planches"),
            (PIOCHE_BOIS, "Fabrique une pioche en bois"), (SABRE_BOIS, "Fabrique un sabre avant la nuit"), (PIERRE, "Creuse sous la terre pour trouver de la pierre"),
            (POUDRE, "Bats un Boumignon avant qu'il explose : il lâche de la poudre"), (BOMBE, "Fais des bombes avec la poudre, et lance-les au clic droit"),
            (PIOCHE_PIERRE, "Améliore ta pioche avec de la pierre"), (CRISTAL, "Les cristaux bleus sont dans la pierre et les grottes"),
            (LAMPE, "Fais des lampes : les Braisards n'apparaissent pas près d'elles"), (BRAISE, "Bats un Braisard : il lâche de la braise"), (LAME_BRAISE, "Forge la lame de braise"), (LAME_VOLCAN, "Poudre + braise : la lame du volcan")]
# le bruit que fait chaque bloc quand on le tape, le casse ou marche dessus
MATIERES = {HERBE: "herbe", TERRE: "terre", PIERRE: "pierre", SABLE: "sable", TRONC: "bois", FEUILLES: "feuilles", PLANCHES: "bois", CRISTAL: "cristal",
            BRIQUE: "pierre", SOCLE: "pierre", LAMPE: "cristal"}


def fiche(o):
    return OBJETS[o] if o >= 20 else BLOCS[o]


def recolte(bloc, pioche):
    """Ce qui tombe quand on casse un bloc, ou None."""
    if pioche < BLOCS[bloc].niveau:
        return None
    if bloc == HERBE:
        return TERRE
    if bloc == FEUILLES:
        return PIMENT if random.random() < 0.12 else None
    return bloc


VIDE = (AIR, EAU)
