from tkiteasy import *
from random import randint
from random import choice


TAILLE_CASE = 20
PAUSE = 0.3
NBVEC = 8
GEN = 5
DUREE_FEU = 8

COULEURS = ["yellow", "blue", "orange", "purple", "pink", "cyan"]

DIRECTIONS = {
    ">": [(0, 1)],
    "<": [(0, -1)],
    "^": [(-1, 0)],
    "v": [(1, 0)],
    "1": [(0, -1), (1, 0)],
    "2": [(0, 1), (1, 0)],
    "3": [(0, 1), (-1, 0)],
    "4": [(0, -1), (-1, 0)]
}


class Plan:

    def __init__(self, fichier):
        self.plan = []
        self.voitures = set()
        self.dessins = {}

        self.feux = {
            (1, 29): "H",
            (3, 28): "V",
            (10, 29): "H",
            (9, 27): "V"
        }

        self.dessins_feux = {}
        self.tour = 0

        with open(fichier, "r") as f:
            entete = f.readline().strip().split()
            self.c = int(entete[0])
            self.l = int(entete[1])

            for i in range(self.l):
                line = f.readline().strip()
                self.plan.append(line)

        self.g = ouvrirFenetre(
            self.c * TAILLE_CASE,
            self.l * TAILLE_CASE
        )

        self.entrees = self.trouver_entrees()


    # Dessine les routes et les murs du plan.
    def dessiner_plan(self):
        for num_l in range(self.l):
            for num_c in range(self.c):
                case = self.plan[num_l][num_c]
                x = num_c * TAILLE_CASE
                y = num_l * TAILLE_CASE

                if case == "#":
                    couleur = "brown"
                else:
                    couleur = "white"

                self.g.dessinerRectangle(
                    x, y, TAILLE_CASE, TAILLE_CASE, couleur
                )


    # Renvoie le contenu d'une case ou None hors du plan.
    def lecture_position(self, l, c):
        if l < 0 or l >= self.l:
            return None

        if c < 0 or c >= self.c:
            return None

        return self.plan[l][c]


    # Dessine une voiture avec une couleur aléatoire.
    def dessiner_voiture(self, position):
        x = position[1] * TAILLE_CASE + 3
        y = position[0] * TAILLE_CASE + 3
        couleur = choice(COULEURS)

        return self.g.dessinerRectangle(
            x, y, TAILLE_CASE - 6, TAILLE_CASE - 6, couleur
        )


    # Ajoute une voiture si la position est libre.
    def ajouter_voiture(self, position):
        if position not in self.voitures:
            self.voitures.add(position)
            self.dessins[position] = self.dessiner_voiture(position)


    # Crée les voitures initiales sur des cases libres.
    def creer_voitures(self):
        positions_libres = []

        for ligne in range(self.l):
            for colonne in range(self.c):
                if self.plan[ligne][colonne] in DIRECTIONS:
                    positions_libres.append((ligne, colonne))

        for i in range(min(NBVEC, len(positions_libres))):
            position = choice(positions_libres)
            positions_libres.remove(position)

            self.ajouter_voiture(position)


    # Choisit une direction possible pour la voiture.
    def choix(self, position):

        # La voiture s'arrête si le feu est rouge.
        if position in self.feux:
            if not self.etat_feu(position):
                return (0, 0)

        case = self.lecture_position(position[0], position[1])
        directions_possibles = []

        if case in DIRECTIONS:
            for dl, dc in DIRECTIONS[case]:
                nouv_l = position[0] + dl
                nouv_c = position[1] + dc

                case_suivante = self.lecture_position(nouv_l, nouv_c)

                if case_suivante != "#" and (nouv_l, nouv_c) not in self.voitures:
                    directions_possibles.append((dl, dc))

        if directions_possibles:
            return choice(directions_possibles)

        return (0, 0)


    # Déplace une voiture ou la supprime si elle sort du plan.
    def avancer(self, position):
        direction = self.choix(position)

        if direction == (0, 0):
            return

        nouv_l = position[0] + direction[0]
        nouv_c = position[1] + direction[1]
        nouvelle_position = (nouv_l, nouv_c)

        dessin = self.dessins.pop(position)
        self.voitures.remove(position)

        if self.lecture_position(nouv_l, nouv_c) is None:
            self.g.supprimer(dessin)

        else:
            self.voitures.add(nouvelle_position)
            self.dessins[nouvelle_position] = dessin

            dx = direction[1] * TAILLE_CASE
            dy = direction[0] * TAILLE_CASE

            self.g.deplacer(dessin, dx, dy)


    # Recherche les entrées situées au bord du plan.
    def trouver_entrees(self):
        entrees = []

        for ligne in range(self.l):
            for colonne in range(self.c):
                case = self.plan[ligne][colonne]

                if (
                    (ligne == 0 and case == "v")
                    or (ligne == self.l - 1 and case == "^")
                    or (colonne == 0 and case == ">")
                    or (colonne == self.c - 1 and case == "<")
                ):
                    entrees.append((ligne, colonne))

        return entrees


    # Génère de nouvelles voitures selon la probabilité GEN.
    def generer_voitures(self):
        for position in self.entrees:
            if position not in self.voitures:
                if randint(1, 100) <= GEN:
                    self.ajouter_voiture(position)


    # ==========================================
    # ETAPE 3 : FEUX ROUGES
    # ==========================================

    # Renvoie True si le feu est vert, False s'il est rouge.
    def etat_feu(self, position):
        phase = (self.tour // DUREE_FEU) % 2

        if phase == 0:
            return self.feux[position] == "H"

        else:
            return self.feux[position] == "V"


    # Dessine les feux sous forme de disques colorés.
    def dessiner_feux(self):
        for position in self.feux:
            x = position[1] * TAILLE_CASE
            y = position[0] * TAILLE_CASE

            if self.etat_feu(position):
                couleur = "green"
            else:
                couleur = "red"

            fond = self.g.dessinerDisque(
                x + 6, y + 6, 6, "black"
            )

            feu = self.g.dessinerDisque(
                x + 6, y + 6, 4, couleur
            )

            self.dessins_feux[position] = (fond, feu)


    # Supprime les anciens feux et les redessine.
    def actualiser_feux(self):
        for fond, feu in self.dessins_feux.values():
            self.g.supprimer(fond)
            self.g.supprimer(feu)

        self.dessins_feux.clear()
        self.dessiner_feux()


    # ==========================================
    # SIMULATION
    # ==========================================

    def simulation(self):
        self.dessiner_plan()
        self.creer_voitures()
        self.dessiner_feux()

        while True:
            for position in self.voitures.copy():
                self.avancer(position)

            self.generer_voitures()

            self.tour += 1
            self.actualiser_feux()

            self.g.actualiser()
            self.g.pause(PAUSE)

            if self.g.recupererClic() is not None:
                break

        self.g.fermerFenetre()


# ==========================================
# PROGRAMME PRINCIPAL
# ==========================================

jeu = Plan("plan.txt")
jeu.simulation()