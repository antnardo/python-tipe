"""Lancer de rayons en trois dimensions : l'image que voit un observateur.

On remonte la lumière : un rayon part de l'œil pour chaque pixel, et l'on cherche d'où
vient la lumière qui arrive par ce chemin. Tous les rayons sont calculés ensemble : p et
u sont des tableaux de points et de directions unitaires, une ligne par rayon.

L'exemple est dans boule.py, les vérifications dans rayons3d_preuves.py. Pour une
lentille ou un télescope, rayons.py, à deux dimensions, suffit.

Références :
    A. Appel, AFIPS Spring Joint Computer Conference, 37 (1968) : partir de l'œil
    T. Whitted, Commun. ACM 23, 343 (1980) : réflexions et réfractions successives
"""

from collections.abc import Callable
from typing import NamedTuple

import numpy as np

MIROIR = "miroir"
DECALAGE = 1e-6  # un rayon ne retouche pas la surface qu'il vient de quitter (m)


class Sphere(NamedTuple):
    """Boule de verre, bille réfléchissante ou boule colorée."""

    centre: tuple
    rayon: float
    matiere: float | str | Callable  # indice, MIROIR, ou couleur(points)

    def distance(self, p, u):
        """Distance au premier point touché, np.inf si le rayon passe à côté."""
        d = p - self.centre
        b = np.sum(d * u, axis=1)
        discriminant = b**2 - np.sum(d * d, axis=1) + self.rayon**2
        racine = np.sqrt(np.maximum(discriminant, 0))
        proche, loin = -b - racine, -b + racine
        t = np.where(proche > DECALAGE, proche, loin)
        return np.where((discriminant > 0) & (t > DECALAGE), t, np.inf)

    def normale(self, points):
        return (points - self.centre) / self.rayon


class Plan(NamedTuple):
    """Plan infini : un sol, un mur."""

    point: tuple
    direction: tuple  # normale unitaire, du côté éclairé
    matiere: str | Callable

    def distance(self, p, u):
        with np.errstate(divide="ignore", invalid="ignore"):
            t = (np.subtract(self.point, p) @ self.direction) / (u @ self.direction)
        return np.where(t > DECALAGE, t, np.inf)

    def normale(self, points):
        return np.broadcast_to(np.array(self.direction, float), points.shape)


# ---------- Lois de l'optique ----------


def reflechir(u, normales):
    """Directions réfléchies."""
    return u - 2 * np.sum(u * normales, axis=1, keepdims=True) * normales


def refracter(u, normales, rapport):
    """Directions réfractées, et part R de l'énergie réfléchie (formules de Fresnel).

    normales : tournées vers le rayon incident. rapport : n1 / n2, un par rayon.
    La lumière est supposée non polarisée. En réflexion totale, R vaut 1.
    """
    cos1 = -np.sum(u * normales, axis=1)
    cos2_carre = 1 - rapport**2 * (1 - cos1**2)
    cos2 = np.sqrt(np.maximum(cos2_carre, 0))
    perpendiculaire = (rapport * cos1 - cos2) / (rapport * cos1 + cos2)
    parallele = (cos1 - rapport * cos2) / (cos1 + rapport * cos2)
    R = np.where(cos2_carre > 0, (perpendiculaire**2 + parallele**2) / 2, 1.0)
    v = rapport[:, None] * u + (rapport * cos1 - cos2)[:, None] * normales
    return v, R


# ---------- Rendu ----------


def premier_touche(p, u, objets):
    """Distance et numéro du premier objet touché par chaque rayon."""
    distances = np.array([objet.distance(p, u) for objet in objets])
    return distances.min(axis=0), distances.argmin(axis=0)


def eclairer(points, normales, objets, soleil, ambiante=0.35):
    """Éclairement d'une surface mate : loi de Lambert, avec les ombres portées.

    Le verre ne fait pas d'ombre, et l'on ne calcule pas la lumière qu'il concentre.
    """
    opaques = [objet for objet in objets if not isinstance(objet.matiere, float)]
    direct = np.maximum(normales @ soleil, 0)
    if opaques:
        vers_soleil = np.broadcast_to(soleil, points.shape)
        direct[np.isfinite(premier_touche(points, vers_soleil, opaques)[0])] = 0
    return ambiante + (1 - ambiante) * direct


def lumiere(p, u, objets, ciel, soleil, rebonds=8, poids=None):
    """Couleur reçue le long de chaque rayon : rouge, vert, bleu, entre 0 et 1.

    ciel : fonction des directions, pour les rayons qui ne touchent rien.
    soleil : direction unitaire vers le Soleil.
    rebonds : nombre maximal de réflexions et de réfractions successives.
    poids : part de chaque rayon dans l'image ; sous 1/1000, on l'abandonne.
    """
    poids = np.ones(len(p)) if poids is None else poids
    couleurs = np.zeros_like(p)
    t, numeros = premier_touche(p, u, objets)
    perdus = np.isinf(t)
    couleurs[perdus] = ciel(u[perdus])

    def suivre(choix, points, directions, part):
        """Ajoute la lumière des rayons issus de points, multipliée par part."""
        utiles = poids[choix] * part > 1e-3
        choix = choix[utiles]
        if rebonds and len(choix):
            suite = lumiere(
                points[utiles],
                directions[utiles],
                objets,
                ciel,
                soleil,
                rebonds - 1,
                poids[choix] * part[utiles],
            )
            couleurs[choix] += part[utiles, None] * suite

    for numero, objet in enumerate(objets):
        choix = np.flatnonzero((numeros == numero) & ~perdus)
        if not len(choix):
            continue
        v = u[choix]
        points = p[choix] + t[choix, None] * v
        normales = objet.normale(points)
        entrant = np.sum(v * normales, axis=1) < 0
        face = np.where(entrant[:, None], normales, -normales)
        if objet.matiere == MIROIR:
            suivre(choix, points, reflechir(v, face), np.full(len(choix), 0.9))
        elif callable(objet.matiere):
            eclairement = eclairer(points, face, objets, soleil)
            couleurs[choix] = objet.matiere(points) * eclairement[:, None]
        else:
            n = objet.matiere
            transmis, R = refracter(v, face, np.where(entrant, 1 / n, n))
            suivre(choix, points, reflechir(v, face), R)
            suivre(choix, points, transmis, 1 - R)
    return couleurs


def viser(oeil, cible, champ, largeur, hauteur):
    """Directions des rayons issus de l'œil, une par pixel, ligne après ligne.

    champ : angle horizontal de l'image (rad). L'axe z est vertical.
    """
    avant = np.subtract(cible, oeil, dtype=float)
    avant /= np.linalg.norm(avant)
    droite = np.cross(avant, [0, 0, 1])
    droite /= np.linalg.norm(droite)
    haut = np.cross(droite, avant)
    pixel = 2 * np.tan(champ / 2) / largeur
    x = pixel * (np.arange(largeur) - (largeur - 1) / 2)
    y = -pixel * (np.arange(hauteur) - (hauteur - 1) / 2)
    x, y = np.meshgrid(x, y)
    u = avant + x.reshape(-1, 1) * droite + y.reshape(-1, 1) * haut
    return u / np.linalg.norm(u, axis=1, keepdims=True)


def photographier(oeil, cible, champ, taille, objets, ciel, soleil, finesse=2):
    """Image (hauteur, largeur, 3). finesse² rayons par pixel, pour lisser les bords."""
    largeur, hauteur = taille
    u = viser(oeil, cible, champ, finesse * largeur, finesse * hauteur)
    p = np.broadcast_to(np.array(oeil, float), u.shape)
    image = lumiere(p, u, objets, ciel, np.array(soleil) / np.linalg.norm(soleil))
    image = image.reshape(hauteur, finesse, largeur, finesse, 3).mean(axis=(1, 3))
    return np.clip(image, 0, 1)
