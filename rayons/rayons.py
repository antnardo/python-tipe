"""Tracé de rayons lumineux, à travers des surfaces puis dans un indice variable.

Tout se passe dans un plan. Un rayon est un point p et une direction unitaire u. Les
lois de Snell-Descartes sont écrites avec des vecteurs : ni angle, ni signe à choisir.

Les exemples sont dans lentille.py et mirage.py, les vérifications dans
rayons_preuves.py. Pour l'image d'une scène en trois dimensions, voir rayons3d.py.

Références :
    G. H. Spencer, M. V. R. K. Murty, J. Opt. Soc. Am. 52, 672 (1962) : surfaces
    A. Sharma, D. V. Kumar, A. K. Ghatak, Appl. Opt. 21, 984 (1982) : indice variable
"""

from typing import NamedTuple

import numpy as np
from scipy.integrate import solve_ivp


class Surface(NamedTuple):
    """Dioptre ou miroir, plan ou sphérique, centré sur l'axe (Ox)."""

    sommet: float  # abscisse du sommet (m)
    rayon: float  # rayon algébrique (m) : centre en sommet + rayon ; np.inf si plan
    indice: float | None  # indice du milieu qui suit ; None pour un miroir
    demi_hauteur: float = np.inf  # au-delà, le rayon est arrêté (m)


# ---------- Lois de Snell-Descartes ----------


def refracter(u, normale, n1, n2):
    """Direction réfractée, ou None en cas de réflexion totale."""
    if u @ normale > 0:  # la normale doit faire face au rayon
        normale = -normale
    cos1 = -u @ normale
    rapport = n1 / n2
    cos2_carre = 1 - rapport**2 * (1 - cos1**2)
    if cos2_carre < 0:
        return None
    return rapport * u + (rapport * cos1 - np.sqrt(cos2_carre)) * normale


def reflechir(u, normale):
    """Direction réfléchie."""
    return u - 2 * (u @ normale) * normale


# ---------- Surfaces ----------


def intersection(p, u, surface):
    """Point d'impact et normale, ou None si le rayon manque la surface."""
    sommet = np.array([surface.sommet, 0])
    if np.isinf(surface.rayon):
        if u[0] == 0:
            return None
        impact = p + (surface.sommet - p[0]) / u[0] * u
        normale = np.array([1.0, 0])
    else:
        centre = sommet + np.array([surface.rayon, 0])
        d = p - centre
        discriminant = (d @ u) ** 2 - d @ d + surface.rayon**2
        if discriminant < 0:
            return None
        # Deux points d'intersection : on garde celui qui est du côté du sommet
        distances = -(d @ u) + np.array([-1, 1]) * np.sqrt(discriminant)
        points = [p + distance * u for distance in distances]
        impact = min(points, key=lambda point: abs(point[0] - surface.sommet))
        normale = (impact - centre) / abs(surface.rayon)
    if abs(impact[1]) > surface.demi_hauteur:
        return None
    return impact, normale


def tracer(p, u, surfaces, indice=1.0):
    """Suit un rayon à travers des surfaces, prises dans l'ordre.

    indice : celui du milieu de départ. Renvoie la liste des points de passage et la
    direction finale. Celle-ci vaut None si le rayon s'est perdu.
    """
    p, u = np.array(p, float), np.array(u, float)
    u /= np.linalg.norm(u)
    points = [p]
    for surface in surfaces:
        rencontre = intersection(p, u, surface)
        if rencontre is None:
            return points, None
        p, normale = rencontre
        points.append(p)
        if surface.indice is None:
            u = reflechir(u, normale)
        else:
            u = refracter(u, normale, indice, surface.indice)
            indice = surface.indice
        if u is None:
            return points, None
    return points, u


def rencontre_axe(p, u):
    """Abscisse (m) où le rayon coupe l'axe."""
    return p[0] - p[1] * u[0] / u[1]


# ---------- Indice variable ----------


def rayon_gradient(
    indice, p, u, longueur, arrets=(), pas=1e-5, pas_max=np.inf, rtol=1e-9
):
    """Rayon dans un milieu d'indice variable indice(x, y).

    On résout r'' = grad(n²) / 2 : c'est le mouvement d'un point de masse 1 dans une
    énergie potentielle -n²/2, avec une vitesse de norme n.

    longueur : durée de ce mouvement, égale à la longueur du rayon divisée par n (m).
    arrets : fonctions f(x, y) ; le rayon s'arrête quand l'une s'annule.
    pas : écart (m) pour calculer le gradient, petit devant les variations de n.
    pas_max : plus grande avance (m) entre deux calculs. À donner si l'indice ne varie
        que dans une couche mince : sans lui, le rayon peut la sauter sans la voir.
    Renvoie les positions et les vitesses, une ligne par coordonnée.
    """

    def derivee(s, etat):
        x, y, vx, vy = etat
        gx = indice(x + pas, y) ** 2 - indice(x - pas, y) ** 2
        gy = indice(x, y + pas) ** 2 - indice(x, y - pas) ** 2
        return [vx, vy, gx / (4 * pas), gy / (4 * pas)]

    evenements = []
    for f in arrets:

        def evenement(s, etat, f=f):
            return f(etat[0], etat[1])

        evenement.terminal = True
        evenements.append(evenement)

    u = np.array(u, float) / np.linalg.norm(u)
    solution = solve_ivp(
        derivee,
        [0, longueur],
        [*p, *(indice(*p) * u)],
        events=evenements or None,
        rtol=rtol,
        atol=rtol,
        max_step=pas_max,
        dense_output=True,
    )
    if not solution.success:
        raise RuntimeError(solution.message)
    etats = solution.sol(np.linspace(0, solution.t[-1], 500))
    return etats[:2], etats[2:]
