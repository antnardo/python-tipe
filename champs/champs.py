"""Champs électrique et magnétique de sources données, à trois dimensions.

Les sources sont connues : des charges ponctuelles, ou des fils parcourus par un
courant. Le champ est la somme de leurs contributions. Quand on ne connaît que des
potentiels, c'est le dossier laplace qui convient.

Les exemples sont dans doublet.py et helmholtz.py, les vérifications dans
champs_preuves.py.

Champ d'un segment de fil :
    J. D. Hanson, S. P. Hirshman, Phys. Plasmas 9, 4410 (2002)
"""

import numpy as np
from scipy.integrate import solve_ivp

K_COULOMB = 8.9875518e9  # 1 / (4 pi epsilon_0) (N m²/C²)
K_BIOT = 1e-7  # mu_0 / (4 pi) (T m/A), à 1e-9 près


def electrique(charges, positions, points):
    """Champ E (V/m) et potentiel V (V) de charges ponctuelles.

    charges : (n,) en C ; positions : (n, 3) en m ; points : (..., 3) en m.
    """
    points = np.asarray(points, float)
    e, v = np.zeros(points.shape), np.zeros(points.shape[:-1])
    for q, position in zip(charges, positions, strict=True):
        ecart = points - position
        distance = np.linalg.norm(ecart, axis=-1)
        e += K_COULOMB * q * ecart / distance[..., None] ** 3
        v += K_COULOMB * q / distance
    return e, v


def magnetique(sommets, courant, points):
    """Champ B (T) d'un fil en ligne brisée, segment par segment.

    sommets : (n, 3) en m, dans le sens du courant ; pour un circuit fermé, le
    dernier sommet est égal au premier. points : (..., 3) en m, hors du fil.
    """
    sommets, points = np.asarray(sommets, float), np.asarray(points, float)
    b = np.zeros(points.shape)
    for debut, fin in zip(sommets[:-1], sommets[1:], strict=True):
        vers_debut, vers_fin = points - debut, points - fin
        r1 = np.linalg.norm(vers_debut, axis=-1)
        r2 = np.linalg.norm(vers_fin, axis=-1)
        # Formule exacte pour un segment droit, sans découpage supplémentaire
        denominateur = r1 * r2 * (r1 * r2 + np.sum(vers_debut * vers_fin, axis=-1))
        facteur = K_BIOT * courant * (r1 + r2) / denominateur
        b += facteur[..., None] * np.cross(vers_debut, vers_fin)
    return b


def spire(rayon, z=0, segments=200):
    """Sommets d'une spire d'axe (Oz), centrée à la cote z.

    Le polygone a la même aire que le cercle, ce qui réduit l'erreur.
    """
    angle = np.linspace(0, 2 * np.pi, segments + 1)
    pas = 2 * np.pi / segments
    r = rayon * np.sqrt(pas / np.sin(pas))
    return np.column_stack(
        [r * np.cos(angle), r * np.sin(angle), np.full_like(angle, z)]
    )


def ligne(champ, depart, longueur, arret=None, points=300):
    """Ligne de champ issue d'un point, suivie sur une longueur donnée (m).

    champ(point) renvoie un vecteur ; une longueur négative remonte la ligne.
    arret(point), facultatif : la ligne s'arrête quand cette fonction s'annule.
    """

    def direction(s, point):
        vecteur = champ(point)
        return np.sign(longueur) * vecteur / np.linalg.norm(vecteur)

    def evenement(s, point):
        return arret(point)

    evenement.terminal = True
    solution = solve_ivp(
        direction,
        [0, abs(longueur)],
        depart,
        events=evenement if arret else None,
        dense_output=True,
        rtol=1e-6,
        atol=1e-9,
    )
    return solution.sol(np.linspace(0, solution.t[-1], points)).T
