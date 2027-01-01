# -*- coding: utf-8 -*-
"""Decoupage des atlas MK1212 (remparts et citadelle de Jerusalem) : source unique pour les gabarits Photoshop,
le convertisseur DDS (remplissage des marges) et, ensuite, le generateur d'UV v2.
Coordonnees en pixels Photoshop : y compte depuis le HAUT de l'image (comme les DDS vanilla, ligne 0 = haut).
type : 'champ'  = se raccorde a gauche/droite ET en haut/bas (la geometrie est recoupee en tranches de la hauteur utile)
       'bord'   = se raccorde a gauche/droite seulement (element de hauteur fixe, v compte depuis l'ancre de l'element)
       'unique' = image non repetee (etiree sur l'element)
       'reserve'= vide pour l'instant
"""
import json, os

MARGE = 8  # px de debord en haut et en bas de chaque bande (remplis automatiquement par le convertisseur)

PIERRE = dict(
    nom="jerusalem_citadel_pierre_atlas", w=2048, h=4096, ppm=100, marge=MARGE,
    float_params=[2.0, 4.0],
    zones=[
        dict(id="P1", cle="parapet", y=0, h=256, type="bord",
             titre="PARAPET ET MERLONS",
             usage="faces verticales des parapets, merlons, chaperons (cotes), rebords de cour",
             ancre="v = 0 au niveau du sol du chemin de ronde ou de la cour (bas de la zone utile)",
             conseil="assises regulieres ; ne pas dessiner la forme des merlons (la geometrie la fait) ; "
                     "reperes : bahut des murs 1,00 m / merlons des murs jusqu'a 1,80 m / tours : bahut 0,90 m, merlons jusqu'a 2,00 m",
             reperes_m=[1.0, 1.8, 0.9, 2.0]),
        dict(id="P2", cle="corniche", y=256, h=128, type="bord",
             titre="CORNICHE, GARGOUILLES, CONSOLES",
             usage="corniche sous le chemin de ronde, gargouilles, consoles des breteches et machicoulis",
             ancre="v = 0 au bas de l'element", conseil="moulure en pierre de taille, joints verticaux tous les 0,6 a 1 m"),
        dict(id="P3", cle="cordon", y=384, h=64, type="bord",
             titre="CORDON", usage="cordon au sommet du talus (face avant 0,30 m + chanfreins)",
             ancre="v = 0 au bas du cordon", conseil="pierre de taille lisse"),
        dict(id="P4", cle="claveaux", y=448, h=64, type="bord",
             titre="CLAVEAUX D'ARC", usage="anneau des arcs (largeur 0,35 m) ; U = longueur le long de la courbe",
             ancre="v = 0 a l'intrados de l'anneau", conseil="joints perpendiculaires a la bande tous les 0,35 a 0,45 m : ils deviennent rayonnants sur l'arc"),
        dict(id="P5", cle="dessus", y=512, h=256, type="champ",
             titre="DESSUS ET DESSOUS DE PIERRE",
             usage="dessus des murs, merlons, appuis, ressauts ; intrados des voutes, dessous des encorbellements",
             ancre="projection vue de dessus (ou de dessous)", conseil="dalles ou lits de pierre vus a plat, sans sens marque"),
        dict(id="P6", cle="bossage", y=768, h=1024, type="champ",
             titre="BOSSAGE / PIERRE DE TAILLE",
             usage="tours, angles, piles et trumeaux, blocs des portes, corps des breteches",
             ancre="tranches de 10,08 m depuis y = 0 du modele", conseil="blocs a bossage et ciselure (Boas 2001 pour les tours) ; raccord sur les 4 bords ; le haut et le bas de la zone utile sont un JOINT D'ASSISE continu (chaque tranche est decalee en U)"),
        dict(id="P7", cle="courtine", y=1792, h=1536, type="champ",
             titre="COURTINE / MOELLONS",
             usage="faces des courtines (exterieur et cote ville), murs des cours",
             ancre="tranches de 15,20 m depuis y = 0 du modele", conseil="moellons grossierement equarris (Boas 2001) ; raccord sur les 4 bords ; haut et bas de la zone utile = joint d'assise continu (tranches decalees en U) ; salissures : dans le masque, pas ici"),
        dict(id="P8", cle="fond", y=3328, h=512, type="champ",
             titre="FONDATIONS / TALUS / REMPLOIS",
             usage="talus, glacis, fondations, parois du fosse",
             ancre="tranches de 4,96 m depuis y = 0 ; sur le talus, v suit la pente", conseil="gros blocs de remploi ; haut et bas de la zone utile = joint d'assise continu (tranches decalees en U)"),
        dict(id="P9", cle="chaine", y=3840, h=256, type="chaine", alpha=True,
             titre="CHAINE D'ANGLE (calque transparent)",
             usage="pierres d'angle en harpe posees en calque sur les aretes saillantes des tours, du bastion, du massif et des blocs de porte",
             ancre="couchee : x = hauteur le long de l'arete (gauche = bas, tranche de 10,08 m comme P6) ; y : arete au milieu, face gauche au-dessus, face droite en dessous",
             conseil="peindre debout (bas de la tour en bas, face gauche a gauche) puis rotation 90 degres horaire ; fond TRANSPARENT ; "
                     "les assises suivent exactement celles de P6 (traits) ; long / court en alternance",
             variantes=[[0, 1024], [1024, 2048]], marge_u=8, arete_y=3968, face_a=[3848, 3968], face_b=[3968, 4088],
             long_m=0.90, court_m=0.45),
    ])

# Assises communes a P6 (bossage) et a la chaine d'angle P9 : hauteurs en px (100 px/m) sur une tranche de 10,08 m.
# Le peintre suit ces traits dans P6 et dans P9 pour que les joints de la chaine tombent sur ceux du mur.
ASSISES_P6 = [54, 58, 52, 60, 56, 50, 62, 54, 58, 56, 52, 60, 54, 58, 56, 50, 62, 56]
assert sum(ASSISES_P6) == 1008
PIERRE["assises_p6_px"] = ASSISES_P6

CHEMIN = dict(
    nom="jerusalem_citadel_chemin_atlas", w=2048, h=1024, ppm=100, marge=0,
    float_params=[2.0, 1.0],
    zones=[
        dict(id="C1", cle="dalles", y=0, h=1024, type="champ",
             titre="SOLS : DALLES",
             usage="chemins de ronde, sols des cours (T2, T3, T4), passages, paliers, marches",
             ancre="projection vue de dessus, toute l'image se repete (20,48 x 10,24 m)",
             conseil="dallage use ; raccord sur les 4 bords ; pas de bordure dessinee"),
    ])

BOIS = dict(
    nom="jerusalem_citadel_bois_atlas", w=1024, h=1024, ppm=200, marge=MARGE,
    float_params=[1.0, 1.0],
    zones=[
        dict(id="B1", cle="planches", y=0, h=512, type="champ",
             titre="PLANCHES", usage="bardage et plancher des hourds, couvertures en planches, vantaux simples, escaliers en bois",
             ancre="fil du bois selon U", conseil="planches de 0,20 a 0,30 m, fil horizontal ; raccord sur les 4 bords"),
        dict(id="B2", cle="poutres", y=512, h=256, type="bord",
             titre="POUTRES ET POTEAUX", usage="faces des poutres, poteaux, contrefiches, pannes (U = longueur de la piece)",
             ancre="4 rangees de 0,30 m (variantes)", conseil="fil du bois selon U"),
        dict(id="B3", cle="vantail", y=768, h=256, x=0, w=512, type="unique",
             titre="VANTAIL FERRE", usage="porte de l'escalier (etiree sur l'encadrement)",
             ancre="image entiere = porte entiere", conseil="planches verticales + pentures"),
        dict(id="B4", cle="bout", y=768, h=256, x=512, w=256, type="unique",
             titre="BOIS DE BOUT", usage="sections des poutres", ancre="", conseil="cernes"),
        dict(id="B5", cle="ferrures", y=768, h=256, x=768, w=256, type="unique",
             titre="FERRURES", usage="reserve ferrures (clous, pentures)", ancre="", conseil=""),
    ])

SALETE = dict(
    nom="jerusalem_citadel_dirtmap", w=1024, h=1024, ppm=None, marge=0, float_params=None,
    zones=[dict(id="D1", cle="salete", y=0, h=1024, type="champ", titre="SALETE REPETEE",
                usage="couche de salete du materiau (slot 7 Tiling_dirt_uv2), dosee par le masque",
                ancre="toute l'image se repete", conseil="poussiere ocre, lichens ; sans motif directionnel")])

# ---------------------------------------------------------------------------------------------------------------
# Ajouts du 2026-11-30 : vantaux des portes, destruction (cassure / blocage, gravats), calques transparents.
# Mesure sur les modeles livres (docs/17 section 6) : les vantaux sont ceux de la porte vanilla (bronze_gates_2, 512 px pour
# 9 x 8,5 m) ; les etats endommages / detruits utilisent eastern_damage_bricks_all (briques romaines) et eastern_wall_rubble.

VANTAUX = dict(
    nom="jerusalem_citadel_vantaux_atlas", w=2048, h=1024, ppm=113.8, marge=0,
    float_params=[2.0, 1.0],
    zones=[
        dict(id="V1", cle="vantail_ext", y=0, h=968, x=0, w=1024, type="unique",
             titre="PORTE FERMEE, FACE EXTERIEURE",
             usage="les deux vantaux des portes de ville (tour-porte, porte de Damas, porte simple), vus de l'exterieur ; porte 9 x 8,5 m",
             ancre="image entiere = porte entiere (x -4,5 .. +4,5 m, y 0 .. 8,5 m) ; 113,8 px/m",
             conseil="planches verticales, bandes de fer horizontales, clous, joint vertical au milieu (x = 512) ; le haut suit l'arc dans la geometrie, peindre jusqu'en haut"),
        dict(id="V2", cle="vantail_int", y=0, h=968, x=1024, w=1024, type="unique",
             titre="PORTE FERMEE, FACE INTERIEURE",
             usage="les deux vantaux vus de la ville",
             ancre="image entiere = porte entiere VUE DE LA VILLE : la gauche de V2 est derriere la droite de V1 ; 113,8 px/m",
             conseil="cadre, traverses et echarpes, barre de fermeture ; meme joint au milieu (x = 1536)"),
        dict(id="V3", cle="chant", y=968, h=56, x=0, w=1024, type="bord",
             titre="CHANTS DES VANTAUX",
             usage="tranches des vantaux (epaisseur 0,5 m) : dessus, dessous, cotes",
             ancre="U = longueur du chant", conseil="bois de fil, ferrures en bord"),
        dict(id="V4", cle="eclats", y=968, h=56, x=1024, w=1024, type="bord",
             titre="BOIS ECLATE",
             usage="porte enfoncee (etat endommage) : planches cassees, echardes (remplace barbarian_forts_splinteredwood)",
             ancre="U = longueur de la piece", conseil="fibres arrachees, bois clair a coeur"),
    ])

CASSURE = dict(
    nom="jerusalem_citadel_cassure", w=2048, h=1024, ppm=100, marge=0,
    float_params=[2.0, 1.0],
    zones=[
        dict(id="X1", cle="blocage", y=0, h=1024, type="champ",
             titre="CASSURE : COEUR DU MUR (MOELLONS ET MORTIER)",
             usage="faces de coupe des breches (etats endommage, detruit, animations), morceaux tombes, dessus du mur casse ; remplace eastern_damage_bricks_all",
             ancre="projection par la face (axe dominant), 20,48 x 10,24 m, toute l'image se repete",
             conseil="moellons irreguliers noyes dans le mortier (choix de jeu : la composition du coeur des murs n'est pas sourcee) ; quelques pierres de parement arrachees ; raccord sur les 4 bords"),
    ])

GRAVATS = dict(
    nom="jerusalem_citadel_gravats", w=2048, h=2048, ppm=100, marge=0,
    float_params=[2.0, 2.0],
    zones=[
        dict(id="G1", cle="gravats", y=0, h=2048, type="champ",
             titre="GRAVATS (EBOULIS)",
             usage="butte de la destruction, tas au pied de la breche, gravats sur le chemin de ronde ; remplace eastern_wall_rubble",
             ancre="projection vue de dessus, 20,48 x 20,48 m, toute l'image se repete",
             conseil="pierres cassees de 0,1 a 0,6 m, eclats, morceaux de mortier, poussiere ocre ; sans motif directionnel ; raccord sur les 4 bords"),
    ])

CALQUES = dict(
    nom="jerusalem_citadel_calques", w=2048, h=2048, ppm=100, marge=0, alpha=True,
    float_params=[2.0, 2.0],
    zones=[dict(id="K1", cle="impacts", y=0, h=512, type="cases", cases=(256, 256),
                titre="IMPACTS DE PROJECTILES (16 cases de 2,56 m)",
                usage="eclats de parement autour d'un impact de pierre de jet, sur les etats intact et endommage",
                ancre="une case = un impact, pose a plat sur le mur (2 cm devant)", conseil="fond TRANSPARENT ; centre creuse, eclats rayonnants"),
           dict(id="K2", cle="fissures", y=512, h=512, type="cases", cases=(512, 512),
                titre="FISSURES (4 cases de 5,12 m)", usage="fissures autour des breches et sous les impacts",
                ancre="une case = une fissure", conseil="fond TRANSPARENT ; la fissure suit les joints puis traverse les pierres"),
           dict(id="K3", cle="enduit", y=1024, h=512, type="cases", cases=(1024, 512),
                titre="ENDUIT DE CHAUX LACUNAIRE (2 cases de 10,24 x 5,12 m)", usage="restes d'enduit sur les murs cote ville, cours, passages",
                ancre="une case = une plaque", conseil="fond TRANSPARENT ; bords decoupes, epaisseur visible (choix de jeu)"),
           dict(id="K4", cle="suie", y=1536, h=512, x=0, w=1024, type="cases", cases=(512, 512),
                titre="SUIE (2 cases de 5,12 m)", usage="traces de feu au-dessus des breches et des baies (avec les fumees d'incendie des etats endommage et detruit)",
                ancre="une case = une trainee, le bas de la case au bas du feu", conseil="degrade de transparence : A TESTER EN JEU (si le mode alpha 1 decoupe net, la suie sera faite en taches)"),
           dict(id="K5", cle="reprises", y=1536, h=512, x=1024, w=512, type="cases", cases=(512, 512),
                titre="REPRISES (1 case)", usage="pierres remplacees, plus claires, posees sur les vieux parements",
                ancre="une case = une reprise", conseil="fond TRANSPARENT ; memes assises que P6 / P7"),
           dict(id="K6", cle="reserve", y=1536, h=512, x=1536, w=512, type="reserve",
                titre="RESERVE", usage="libre", ancre="", conseil=""),
    ])

ATLAS = [PIERRE, CHEMIN, BOIS, SALETE, VANTAUX, CASSURE, GRAVATS, CALQUES]

# Regle de placage des champs (UV v2, a programmer dans les generateurs) : une face plus haute que la zone utile est recoupee en
# tranches de la hauteur utile ; chaque tranche recoit un decalage U pris au hasard (graine = cle du batiment + numero de tranche).
# Comme le haut et le bas de la zone utile sont un joint d'assise continu, le raccord vertical reste propre quel que soit le
# decalage : seuls les joints verticaux changent de place d'une tranche a l'autre, comme dans un vrai appareil.
TRANCHES = dict(P6=10.08, P7=15.20, P8=4.96, C1=10.24, X1=10.24, G1=20.48, decalage_u="aleatoire par tranche")

def zone_px(atlas, z):
    """(x0, y0, x1, y1) de la zone et (y0, y1) de sa partie utile (hors marges)"""
    x0 = z.get("x", 0); x1 = x0 + z.get("w", atlas["w"])
    m = atlas["marge"] if z["type"] in ("champ", "bord", "chaine") else 0
    return (x0, z["y"], x1, z["y"] + z["h"]), (z["y"] + m, z["y"] + z["h"] - m)

if __name__ == "__main__":
    out = []
    for a in ATLAS:
        for z in a["zones"]:
            (x0, y0, x1, y1), (u0, u1) = zone_px(a, z)
            z["utile_px"] = [u0, u1]
            if a["ppm"]:
                z["utile_m"] = round((u1 - u0) / a["ppm"], 3); z["largeur_m"] = round((x1 - x0) / a["ppm"], 3)
        out.append(a)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "atlas_layout_mk1212.json"), "w"), ensure_ascii=False, indent=1)
    for a in out:
        print(a["nom"], a["w"], "x", a["h"])
        for z in a["zones"]:
            print("  ", z["id"], z["cle"].ljust(10), z["type"].ljust(7), "y", z["y"], "h", z["h"], "utile", z["utile_px"], z.get("utile_m"), "m")
