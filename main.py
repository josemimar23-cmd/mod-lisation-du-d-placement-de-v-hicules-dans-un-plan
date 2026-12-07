from tkiteasy import *
from pprint import pprint
from random import randint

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
MARGE=3
XFEN=c*TAILLE_CASE
YFEN=l*TAILLE_CASE
PAUSE=0.3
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


class Voiture:

    def __init__(self, position, direction):
        self.position = position
        self.direction = direction
        self.actif = True

    def choix(self, plan):
        case=lecture_position(plan, self.position[0], self.position[1])
        if case in DIRECTIONS:
            self.direction= DIRECTIONS[case][randint(0, len(DIRECTIONS[case])-1)]
        else:
            self.direction = (0, 0)

    def avancer(self, plan):
        nouv_l=self.position[0]+self.direction[0]
        nouv_c=self.position[1]+self.direction[1]
        case_suivante=lecture_position(plan, nouv_l, nouv_c)

        if case_suivante is None:
            self.position=(nouv_l, nouv_c)
            self.actif=False
        elif case_suivante!="#":
            self.position=(nouv_l, nouv_c)
        else:
            self.actif=False

def dessiner_voiture(g, voiture, MARGE):
     x=voiture.position[1]*TAILLE_CASE+MARGE
     y=voiture.position[0]*TAILLE_CASE+MARGE
     taille_voiture=TAILLE_CASE-2*MARGE
     return g.dessinerRectangle(x, y, taille_voiture, taille_voiture, "yellow")

def deplacer_voiture(g, dessin_voiture, voiture):
    dx=voiture.direction[1]*TAILLE_CASE
    dy=voiture.direction[0]*TAILLE_CASE
    return g.deplacer(dessin_voiture, dx, dy)
                


while True:
    ligne_dep=randint(0, l-1)
    col_dep=randint(0, c-1)
    case_dep=lecture_position(plan, ligne_dep, col_dep)
    if case_dep in DIRECTIONS:
        position_dep=(ligne_dep, col_dep)
        break

pprint(plan)

voiture = Voiture(position_dep, (0, 0))
print("Position de départ :", voiture.position, "Case :", case_dep)

dessiner_plan(g, plan, l, c)
dessin_voiture=dessiner_voiture(g, voiture, MARGE)

while voiture.actif==True:
    position_avant = voiture.position
    voiture.choix(plan)
    print("Direction choisie :", voiture.direction)

    voiture.avancer(plan)
    print("Après avancer -> position :", voiture.position, "| actif :", voiture.actif)

    if voiture.position != position_avant:
        deplacer_voiture(g, dessin_voiture, voiture)
        g.actualiser()
    g.pause(PAUSE)

g.attendreClic()
g.fermerFenetre()