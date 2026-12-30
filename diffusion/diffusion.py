"""Diffusion à une dimension : température dans une barre, concentration...

On résout dT/dt = D d²T/dx² + source, sur des points régulièrement espacés. À chaque
bout, on impose soit la valeur, soit le flux entrant.

Les exemples sont dans barre.py et onde_thermique.py, les vérifications dans
diffusion_preuves.py. Le cas à deux dimensions est dans diffusion2d.py.

Algorithmes :
    explicite, stable si D dt / dx² <= 1/2 :
        R. Courant, K. Friedrichs, H. Lewy, Math. Ann. 100, 32 (1928)
    Crank-Nicolson, toujours stable :
        J. Crank, P. Nicolson, Proc. Camb. Phil. Soc. 43, 50 (1947)
"""

from collections.abc import Callable
from typing import NamedTuple

import numpy as np
from scipy.linalg import solve_banded


class Bord(NamedTuple):
    """Condition à un bout : la valeur, ou le gradient entrant, à l'instant t."""

    impose: bool  # vrai : T(t) est donnée ; faux : c'est le gradient
    fonction: Callable[[float], float]


# ---------- Conditions aux bords ----------


def valeur(fonction):
    """Température imposée : fonction du temps, par exemple lambda t: 20."""
    return Bord(True, fonction)


def flux(densite, conductivite):
    """Flux entrant imposé (W/m²), fonction du temps ; conductivité en W/m/K."""
    return Bord(False, lambda t: densite(t) / conductivite)


ISOLE = Bord(False, lambda t: 0)


# ---------- Résolution ----------


def derivee(temp, t, dx, d, gauche, droite):
    """dT/dt en chaque point. Un point du bord ne borde qu'une demi-maille."""
    resultat = np.zeros_like(temp)
    resultat[1:-1] = temp[2:] - 2 * temp[1:-1] + temp[:-2]
    if not gauche.impose:
        resultat[0] = 2 * (temp[1] - temp[0] + dx * gauche.fonction(t))
    if not droite.impose:
        resultat[-1] = 2 * (temp[-2] - temp[-1] + dx * droite.fonction(t))
    return d / dx**2 * resultat


def matrice(n, r, gauche, droite):
    """Les trois diagonales de l'identité moins r fois le laplacien discret."""
    haut, milieu, bas = np.full((3, n), -r)
    milieu[:] = 1 + 2 * r
    # Aux bords : voisin compté deux fois si le flux est donné, zéro si T est imposée
    haut[1] = 0 if gauche.impose else -2 * r
    bas[-2] = 0 if droite.impose else -2 * r
    if gauche.impose:
        milieu[0] = 1
    if droite.impose:
        milieu[-1] = 1
    return np.array([haut, milieu, bas])


def evoluer(
    temp0, dx, d, instants, dt, gauche=ISOLE, droite=ISOLE, source=None, theta=0.5
):
    """Températures aux instants demandés (s) : une ligne par instant.

    temp0 : profil à t = 0 ; dx : écart entre deux points (m) ; d : diffusivité (m²/s).
    dt : pas de temps maximal (s), raccourci pour tomber juste sur chaque instant.
    source : fonction source(t) en K/s, un nombre ou un tableau de la taille de temp0.
    theta : 0 pour le schéma explicite, 1/2 pour Crank-Nicolson, 1 pour l'implicite.
    """
    source = source or (lambda t: 0)
    if theta < 0.5 and d * dt / dx**2 > 0.5 / (1 - 2 * theta):
        raise ValueError(f"Instable : il faut dt <= {0.5 * dx**2 / d:.3g} s")

    zero = np.zeros(len(temp0))
    temp, t = np.array(temp0, float), 0.0
    profils = []
    for instant in instants:
        nombre = int(np.ceil((instant - t) / dt - 1e-9))
        pas = (instant - t) / max(nombre, 1)
        implicite = matrice(len(temp), theta * d * pas / dx**2, gauche, droite)
        for _ in range(nombre):
            # Part explicite, à l'instant t
            avant = derivee(temp, t, dx, d, gauche, droite) + source(t)
            # Part implicite connue d'avance, à l'instant t + pas : bords et source
            t += pas
            apres = derivee(zero, t, dx, d, gauche, droite) + source(t)
            temp = temp + pas * ((1 - theta) * avant + theta * apres)
            if gauche.impose:
                temp[0] = gauche.fonction(t)
            if droite.impose:
                temp[-1] = droite.fonction(t)
            if theta > 0:
                temp = solve_banded((1, 1), implicite, temp)
        profils.append(temp.copy())
    return np.array(profils)


# ---------- Exploitation ----------


def energie(temp, dx):
    """Intégrale de T dx (K.m) ; à multiplier par rho c pour des J/m²."""
    return dx * (np.sum(temp) - (temp[0] + temp[-1]) / 2)
