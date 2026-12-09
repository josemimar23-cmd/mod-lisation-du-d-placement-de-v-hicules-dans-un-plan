from tkiteasy import *
from pprint import pprint
from random import randint
from random import choice

DIRECTIONS={
            ">": [(0,1)],
            "<": [(0,-1)],
            "^": [(-1,0)],
            "v": [(1,0)],
            "1": [(0,-1), (1,0)],
            "2":[(0,1), (1,0)],
            "3":[(0,1), (-1,0)],
            "4":[(0,-1), (-1,0)]
            }
plan=[]
with open("plan.txt", "r") as f:
    entete = f.readline().strip().split()
    c=int(entete[0])
    l=int(entete[1])

    for i in range(l):
        line=f.readline().strip()
        plan.append(line)


TAILLE_CASE=20
XFEN=c*TAILLE_CASE
YFEN=l*TAILLE_CASE
PAUSE=0.3
NBVEC=8
GEN=10

g=ouvrirFenetre(XFEN, YFEN)

def dessiner_plan(g, plan, l, c):
    for num_l in range(l):
        for num_c in range(c):
            case=plan[num_l][num_c]
            x=num_c*TAILLE_CASE
            y=num_l*TAILLE_CASE
            if case=="#":
                g.dessinerRectangle(x, y, TAILLE_CASE, TAILLE_CASE, "brown")
            else:
                g.dessinerRectangle(x, y, TAILLE_CASE, TAILLE_CASE, "white")


def lecture_position(plan, l, c):
    nbre_l=len(plan)
    if l<0 or l>=nbre_l:
        return None
    nbre_c=len(plan[l])
    if c<0 or c>=nbre_c:
        return None
    return plan[l][c] 

def position_occupee(position, voitures):
    for voiture in voitures:
        if voiture.actif and voiture.position==position:
            return True
    return False 


class Voiture:

    def __init__(self, position, direction):
        self.position = position
        self.direction = direction
        self.actif = True
        self.dessin=None

    def choix(self, plan, voitures):
        case=lecture_position(plan, self.position[0], self.position[1])
        directions_possibles=[]

        if case in DIRECTIONS:
            for dl, dc in DIRECTIONS[case]:
                nouv_l=self.position[0]+dl
                nouv_c=self.position[1]+dc
                case_suivante=lecture_position(plan, nouv_l, nouv_c)
                if case_suivante!="#" and not position_occupee((nouv_l, nouv_c), voitures):
                    directions_possibles.append((dl, dc))
        if directions_possibles:
            self.direction= choice(directions_possibles)
        else:
            self.direction = (0, 0)

    def avancer(self, plan, voitures):
        nouv_l=self.position[0]+self.direction[0]
        nouv_c=self.position[1]+self.direction[1]
        case_suivante=lecture_position(plan, nouv_l, nouv_c)

        if case_suivante is None:
            self.position=(nouv_l, nouv_c)
            self.actif=False
        elif case_suivante!="#" and not position_occupee((nouv_l, nouv_c), voitures):
            self.position=(nouv_l, nouv_c)
       

def dessiner_voiture(g, voiture):
     x=voiture.position[1]*TAILLE_CASE
     y=voiture.position[0]*TAILLE_CASE
     taille_voiture=TAILLE_CASE
     return g.dessinerRectangle(x, y, taille_voiture, taille_voiture, "yellow")

def deplacer_voiture(g, dessin_voiture, voiture):
    dx=voiture.direction[1]*TAILLE_CASE
    dy=voiture.direction[0]*TAILLE_CASE
    return g.deplacer(dessin_voiture, dx, dy)

def creer_voitures(plan, l, c, NBVEC):
    voitures=[]
    positions_libres=[]
    for ligne in range(l):
        for colonne in range(c):
            if plan[ligne][colonne] in DIRECTIONS:
                positions_libres.append((ligne, colonne))
    for i in range(min(NBVEC, len(positions_libres))):
        position_dep=choice(positions_libres)
        positions_libres.remove(position_dep)
        
        voiture=Voiture(position_dep, (0, 0))
        voitures.append(voiture)
    return voitures

def trouver_entrees(plan, l, c):
    entrees=[]
    
    for ligne in range(l):
        for colonne in range(c):
            case=plan[ligne][colonne]

            if (
                (ligne==0 and case =="v")
                or (ligne==l-1 and case =="^")
                or (colonne==0 and case ==">")
                or (colonne==c-1 and case =="<")
            ):
                entrees.append((ligne, colonne))
    return entrees

def generer_voitures(g, voitures, entrees):
    for position in entrees:

        if not position_occupee(position, voitures):

            if randint(1, 100) <= GEN:
                voiture=Voiture(position, (0, 0))
                voiture.dessin= dessiner_voiture(g, voiture)
                voitures.append(voiture)

dessiner_plan(g, plan, l, c)

voitures=creer_voitures(plan, l, c, NBVEC)
entrees=trouver_entrees(plan, l, c)

for voiture in voitures:
    voiture.dessin=dessiner_voiture(g, voiture)

while True:

    for voiture in voitures:
        position_avant = voiture.position
        voiture.choix(plan, voitures)
        voiture.avancer(plan, voitures)

        if not voiture.actif:
            g.supprimer(voiture.dessin)

        elif voiture.position != position_avant:
            deplacer_voiture(g, voiture.dessin, voiture)
    voitures = [voiture for voiture in voitures if voiture.actif]

    generer_voitures(g, voitures, entrees)
    g.actualiser()
    g.pause(PAUSE)

    if g.recupererClic() is not None:
        break       
g.fermerFenetre()

dessiner_plan(g, plan, l, c)
voitures = creer_voitures(plan, l, c, NBVEC)
entrees = trouver_entrees(plan, l, c)

for voiture in voitures:
    voiture.dessin = dessiner_voiture(g, voiture)

while True:
    for voiture in voitures:
        position_avant = voiture.position
        voiture.choix(plan, voitures)
        voiture.avancer(plan, voitures)

        if not voiture.actif:
            g.supprimer(voiture.dessin)
        elif voiture.position != position_avant:
            deplacer_voiture(g, voiture.dessin, voiture)

    voitures = [v for v in voitures if v.actif]
    generer_voitures(g, voitures, entrees)

    g.actualiser()
    g.pause(PAUSE)

    if g.recupererClic() is not None:
        break

g.fermerFenetre()

