from tkiteasy import *
from random import randint
from random import choice


TAILLE_CASE = 20
PAUSE = 0.3
NBVEC = 8
GEN = 10

COULEURS = ["yellow", "red", "blue", "green", "orange", "purple", "pink"]

DIRECTIONS = {
    ">": [(0,1)],
    "<": [(0,-1)],
    "^": [(-1,0)],
    "v": [(1,0)],
    "1": [(0,-1), (1,0)],
    "2": [(0,1), (1,0)],
    "3": [(0,1), (-1,0)],
    "4": [(0,-1), (-1,0)]
}


class Plan:

    def __init__(self, fichier):
        self.plan = []
        self.voitures = set()
        self.dessins = {}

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


    def lecture_position(self, l, c):
        if l < 0 or l >= self.l:
            return None

        if c < 0 or c >= self.c:
            return None

        return self.plan[l][c]


    def dessiner_voiture(self, position):
        x = position[1] * TAILLE_CASE
        y = position[0] * TAILLE_CASE
        couleur = choice(COULEURS)

        return self.g.dessinerRectangle(
            x, y, TAILLE_CASE, TAILLE_CASE, couleur
        )


    def ajouter_voiture(self, position):
        if position not in self.voitures:
            self.voitures.add(position)
            self.dessins[position] = self.dessiner_voiture(position)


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


    def choix(self, position):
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


    def trouver_entrees(self):
        entrees = []

        for ligne in range(self.l):
            for colonne in range(self.c):
                case = self.plan[ligne][colonne]

                if (
                    (ligne == 0 and case == "v")
                    or (ligne == self.l-1 and case == "^")
                    or (colonne == 0 and case == ">")
                    or (colonne == self.c-1 and case == "<")
                ):
                    entrees.append((ligne, colonne))

        return entrees


    def generer_voitures(self):
        for position in self.entrees:
            if position not in self.voitures:
                if randint(1, 100) <= GEN:
                    self.ajouter_voiture(position)


    def simulation(self):
        self.dessiner_plan()
        self.creer_voitures()

        while True:
            for position in self.voitures.copy():
                self.avancer(position)

            self.generer_voitures()

            self.g.actualiser()
            self.g.pause(PAUSE)

            if self.g.recupererClic() is not None:
                break

        self.g.fermerFenetre()

jeu = Plan("plan.txt")
jeu.simulation()