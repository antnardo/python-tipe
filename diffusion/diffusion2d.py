"""Diffusion à deux dimensions, par le schéma explicite.

Même équation que diffusion.py, sur un rectangle à mailles carrées. Le schéma est
stable si D dt / dx² <= 1/4 ; le pas de temps est calculé pour respecter ce seuil.
"""

import numpy as np


def laplacien(temp, dx):
    """Laplacien à cinq points, dans un rectangle isolé.

    On additionne les flux entre mailles voisines : ce qui sort d'une maille entre
    dans l'autre, et la somme de T se conserve exactement.
    """
    resultat = np.zeros_like(temp)
    vertical, horizontal = np.diff(temp, axis=0), np.diff(temp, axis=1)
    resultat[:-1] += vertical
    resultat[1:] -= vertical
    resultat[:, :-1] += horizontal
    resultat[:, 1:] -= horizontal
    return resultat / dx**2


def evoluer2d(temp0, dx, d, duree, masque=None, source=0, r=0.2):
    """Température après `duree` (s), à partir du tableau temp0.

    dx : maille (m) ; d : diffusivité (m²/s) ; source : en K/s, nombre ou tableau.
    masque : tableau de booléens, vrai là où T garde sa valeur de départ. Sans lui,
        le rectangle est isolé.
    r : valeur de D dt / dx², au plus 1/4.
    """
    if r > 0.25:
        raise ValueError("Instable : il faut r <= 1/4")
    nombre = int(np.ceil(duree * d / (r * dx**2)))
    dt = duree / nombre
    temp = np.array(temp0, float)
    fixes = temp[masque] if masque is not None else None
    for _ in range(nombre):
        temp += dt * (d * laplacien(temp, dx) + source)
        if masque is not None:
            temp[masque] = fixes
    return temp
