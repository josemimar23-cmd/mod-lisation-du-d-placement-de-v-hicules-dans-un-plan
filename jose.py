from tkiteasy import *
from random import randint
from random import choice
import matplotlib.pyplot as plt


TAILLE_CASE = 20
MARGE = 3
PAUSE = 0.3
NBVEC = 30
GEN = 45
DUREE_FEU = 10
PAUSE_MIN = 0.02
PAUSE_MAX = 1.0
FACTEUR_PAUSE = 1.5
SEUIL_BLOCAGE = 20

POSITION_FEU_SECONDAIRE = (3, 5)
POSITION_FEU_PRINCIPAL = (2, 4)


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


# Vérifie la cohérence des paramètres globaux.
# Renvoie True si les paramètres sont corrects, False sinon.
def verifier_parametres():

    if TAILLE_CASE <= 0:
        print("TAILLE_CASE doit être positive.")
        return False

    if MARGE < 0 or MARGE * 2 >= TAILLE_CASE:
        print("MARGE est incorrecte.")
        return False

    if type(NBVEC) != int or NBVEC < 0:
        print("NBVEC doit être un entier positif ou nul.")
        return False

    if not 0 <= GEN <= 100:
        print("GEN doit être compris entre 0 et 100.")
        return False

    if type(DUREE_FEU) != int or DUREE_FEU <= 0:
        print("DUREE_FEU doit être un entier strictement positif.")
        return False

    if not 0 < PAUSE_MIN <= PAUSE <= PAUSE_MAX:
        print("Les paramètres de pause sont incohérents.")
        return False

    if FACTEUR_PAUSE <= 1:
        print("FACTEUR_PAUSE doit être supérieur à 1.")
        return False

    if len(COULEURS) == 0:
        print("La liste des couleurs est vide.")
        return False

    if type(SEUIL_BLOCAGE) != int or SEUIL_BLOCAGE <= 0:
        print("SEUIL_BLOCAGE doit être un entier strictement positif.")
        return False

    return True


class Plan:

    def __init__(self, fichier):
        self.plan = []
        self.voitures = set()
        self.dessins = {}
        self.couleurs = {}
        self.attentes = {}

        self.feux = {
            (0, 27): "V",
            (1, 29): "R",
            (2, 26): "R",
            (3, 28): "V",
            (6, 26): "V",
            (10, 29): "V"
        }

        self.feu_supplementaire = False
        self.dessins_feux = {}
        self.tour = 0

        self.pause_tour = PAUSE
        self.en_pause = False

        with open(fichier, "r") as f:
            entete = f.readline().strip().split()
            self.c = int(entete[0])
            self.l = int(entete[1])

            for _ in range(self.l):
                line = f.readline().strip()
                self.plan.append(line)

        self.plan_valide = self.verifier_plan()

        if not self.plan_valide:
            return

        self.blocages = [[0] * self.c for _ in range(self.l)]

        self.g = ouvrirFenetre(
            self.c * TAILLE_CASE,
            self.l * TAILLE_CASE
        )

        self.entrees = self.trouver_entrees()


    # Vérifie les dimensions, les symboles et les feux du plan.
    # Renvoie True si le plan est correct, False sinon.
    def verifier_plan(self):

        if self.l <= 0 or self.c <= 0:
            print("Dimensions du plan incorrectes.")
            return False

        for ligne in self.plan:
            if len(ligne) != self.c:
                print("Dimensions du plan incohérentes.")
                return False

            for case in ligne:
                if case != "#" and case not in DIRECTIONS:
                    print("Symbole inconnu dans le plan.")
                    return False

        for position in self.feux:
            l, c = position

            if self.lecture_position(l, c) not in DIRECTIONS:
                print("Feu placé hors de la route :", position)
                return False

            if self.feux[position] not in ("V", "R"):
                print("Etat initial du feu incorrect.")
                return False

        return True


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


    # Dessine une voiture avec la couleur donnée.
    def dessiner_voiture(self, position, couleur):
        x = position[1] * TAILLE_CASE + MARGE
        y = position[0] * TAILLE_CASE + MARGE

        return self.g.dessinerRectangle(
            x, y,
            TAILLE_CASE - 2 * MARGE,
            TAILLE_CASE - 2 * MARGE,
            couleur
        )


    # Ajoute une voiture et initialise sa couleur et son attente.
    def ajouter_voiture(self, position):
        if position not in self.voitures:
            self.voitures.add(position)

            self.couleurs[position] = choice(COULEURS)
            self.attentes[position] = 0

            self.dessins[position] = self.dessiner_voiture(
                position, self.couleurs[position]
            )


    # Crée les voitures initiales sur des cases libres.
    def creer_voitures(self):
        positions_libres = []

        for ligne in range(self.l):
            for colonne in range(self.c):
                if self.plan[ligne][colonne] in DIRECTIONS:
                    positions_libres.append((ligne, colonne))

        for _ in range(min(NBVEC, len(positions_libres))):
            position = choice(positions_libres)
            positions_libres.remove(position)

            self.ajouter_voiture(position)


    # Choisit une direction possible pour la voiture.
    def choix(self, position):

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


    # ==========================================
    # VISUALISATION DES BLOCAGES PROLONGES
    # ==========================================

    # Comptabilise l'attente et colore en noir les voitures bloquées.
    def bloquer_voiture(self, position):
        ligne, colonne = position

        self.blocages[ligne][colonne] += 1
        self.attentes[position] += 1

        if self.attentes[position] == SEUIL_BLOCAGE:
            self.g.supprimer(self.dessins[position])

            self.dessins[position] = self.dessiner_voiture(
                position, "black"
            )


    # Déplace la voiture et restaure sa couleur initiale.
    def deplacer_voiture(self, position, nouvelle_position):
        couleur = self.couleurs.pop(position)
        attente = self.attentes.pop(position)
        dessin = self.dessins.pop(position)

        self.voitures.remove(position)

        l, c = nouvelle_position

        if self.lecture_position(l, c) is None:
            self.g.supprimer(dessin)
            return

        self.voitures.add(nouvelle_position)
        self.couleurs[nouvelle_position] = couleur
        self.attentes[nouvelle_position] = 0

        if attente >= SEUIL_BLOCAGE:
            self.g.supprimer(dessin)
            dessin = self.dessiner_voiture(nouvelle_position, couleur)

        else:
            dx = (c - position[1]) * TAILLE_CASE
            dy = (l - position[0]) * TAILLE_CASE
            self.g.deplacer(dessin, dx, dy)

        self.dessins[nouvelle_position] = dessin


    # Fait avancer une voiture ou comptabilise son blocage.
    def avancer(self, position):
        direction = self.choix(position)

        if direction == (0, 0):
            self.bloquer_voiture(position)

        else:
            nouv_l = position[0] + direction[0]
            nouv_c = position[1] + direction[1]

            nouvelle_position = (nouv_l, nouv_c)

            self.deplacer_voiture(position, nouvelle_position)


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
    # FEUX ROUGES
    # ==========================================

    # Renvoie True si le feu est vert, False sinon.
    def etat_feu(self, position):
        phase = (self.tour // DUREE_FEU) % 2

        if phase == 0:
            return self.feux[position] == "V"

        else:
            return self.feux[position] == "R"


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


    # Supprime les anciens dessins et redessine les feux actifs.
    def actualiser_feux(self):
        for fond, feu in self.dessins_feux.values():
            self.g.supprimer(fond)
            self.g.supprimer(feu)

        self.dessins_feux.clear()
        self.dessiner_feux()


    # ==========================================
    # FEUX SUPPLEMENTAIRES INTERACTIFS
    # ==========================================

    # Active ou désactive uniquement les deux feux supplémentaires.
    def ajouter_feu(self):
        secondaire = POSITION_FEU_SECONDAIRE
        principal = POSITION_FEU_PRINCIPAL

        if self.feu_supplementaire:
            self.feux.pop(secondaire)
            self.feux.pop(principal)

            self.feu_supplementaire = False
            print("Feux supplémentaires désactivés.")

        else:
            if secondaire == principal:
                print("Les positions des feux doivent être différentes.")
                return

            if secondaire in self.feux or principal in self.feux:
                print("Un feu permanent existe déjà.")
                return

            if self.lecture_position(secondaire[0], secondaire[1]) not in DIRECTIONS:
                print("Position du feu secondaire incorrecte.")
                return

            if self.lecture_position(principal[0], principal[1]) not in DIRECTIONS:
                print("Position du feu principal incorrecte.")
                return

            self.feux[secondaire] = "V"
            self.feux[principal] = "R"

            self.feu_supplementaire = True
            print("Feux supplémentaires activés.")

        self.actualiser_feux()


    # ==========================================
    # CARTE DE CHALEUR
    # ==========================================

    # Affiche le nombre de tours d'arrêt sur chaque case.
    def afficher_carte_chaleur_blocages(self):
        grille = []

        for l in range(self.l):
            ligne = []

            for c in range(self.c):
                if self.plan[l][c] == "#":
                    ligne.append(-1)
                else:
                    ligne.append(self.blocages[l][c])

            grille.append(ligne)

        palette = plt.cm.YlOrRd.copy()
        palette.set_under("dimgray")

        maximum = max(max(ligne) for ligne in grille)

        plt.imshow(
            grille,
            cmap=palette,
            vmin=0,
            vmax=max(1, maximum),
            interpolation="nearest"
        )

        plt.colorbar(label="Tours d'arrêt / blocage")

        plt.title(
            "Carte des arrêts et blocages après "
            + str(self.tour) + " tours"
        )

        plt.show()


    # ==========================================
    # CONTROLE DE LA SIMULATION
    # ==========================================

    # Modifie la vitesse, la pause ou les feux supplémentaires.
    def traiter_touche(self, touche):

        if touche == "Up":
            self.pause_tour = max(
                PAUSE_MIN, self.pause_tour / FACTEUR_PAUSE
            )

            print("Pause :", round(self.pause_tour, 3), "s")

        elif touche == "Down":
            self.pause_tour = min(
                PAUSE_MAX, self.pause_tour * FACTEUR_PAUSE
            )

            print("Pause :", round(self.pause_tour, 3), "s")

        elif touche == "space":
            self.en_pause = not self.en_pause

            print(
                "Simulation en pause"
                if self.en_pause
                else "Simulation reprise"
            )

        elif touche == "f" or touche == "F":
            self.ajouter_feu()


    # Effectue un tour de simulation.
    def tour_de_jeu(self):
        for position in self.voitures.copy():
            self.avancer(position)

        self.generer_voitures()

        self.tour += 1
        self.actualiser_feux()


    # Lance la simulation jusqu'au clic de l'utilisateur.
    def simulation(self):
        self.dessiner_plan()
        self.creer_voitures()
        self.dessiner_feux()

        while True:
            self.traiter_touche(self.g.recupererTouche())

            if not self.en_pause:
                self.tour_de_jeu()

            self.g.actualiser()

            self.g.pause(
                0.05 if self.en_pause else self.pause_tour
            )

            if self.g.recupererClic() is not None:
                break

        self.g.fermerFenetre()
        self.afficher_carte_chaleur_blocages()


# ==========================================
# PROGRAMME PRINCIPAL
# ==========================================

if verifier_parametres():
    jeu = Plan("plan.txt")

    if jeu.plan_valide:
        jeu.simulation()