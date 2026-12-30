"""Gaz de disques durs dans une boîte carrée, à deux dimensions.

Entre deux chocs, chaque disque va tout droit. On calcule donc la date du prochain
choc, on y va d'un coup, on change les vitesses, et l'on recommence. Il n'y a pas de
pas de temps, donc pas d'erreur d'intégration.

Les exemples sont dans maxwell.py et marche.py, les vérifications dans
gaz_preuves.py.

Algorithme : B. J. Alder, T. E. Wainwright, J. Chem. Phys. 31, 459 (1959).
"""

from typing import NamedTuple

import numpy as np


class Histoire(NamedTuple):
    """Résultat d'une simulation."""

    t: np.ndarray  # instants gardés (s)
    r: np.ndarray  # positions (m) : instant, disque, coordonnée
    v: np.ndarray  # vitesses (m/s) : instant, disque, coordonnée
    force: float  # force moyenne sur une paroi (N)


# ---------- Départ ----------


def placer(nombre, cote):
    """Centres de `nombre` disques, rangés sur une grille dans la boîte."""
    par_ligne = int(np.ceil(np.sqrt(nombre)))
    grille = (np.arange(par_ligne) + 0.5) * cote / par_ligne
    x, y = np.meshgrid(grille, grille)
    return np.column_stack([x.ravel(), y.ravel()])[:nombre]


def vitesses_egales(nombre, vitesse, hasard):
    """Vitesses de même norme et de directions tirées au sort."""
    angle = hasard.uniform(0, 2 * np.pi, nombre)
    return vitesse * np.column_stack([np.cos(angle), np.sin(angle)])


# ---------- Dates des chocs ----------


def dates_entre_disques(r, v, rayon, i, j):
    """Durée avant le choc de chaque couple (i, j) ; infinie s'il n'a pas lieu.

    Il y a choc quand |dr + dv t| = 2 rayon : c'est une équation du second degré.
    """
    dr, dv = r[i] - r[j], v[i] - v[j]
    approche = np.sum(dr * dv, axis=1)
    a = np.sum(dv**2, axis=1)
    c = np.sum(dr**2, axis=1) - (2 * rayon) ** 2
    discriminant = approche**2 - a * c
    dates = np.full(len(i), np.inf)
    possible = (approche < 0) & (discriminant > 0)
    racine = np.sqrt(discriminant[possible])
    dates[possible] = (-approche[possible] - racine) / a[possible]
    return dates


def dates_parois(r, v, rayon, cote):
    """Durée avant que chaque disque touche une paroi, pour x puis pour y."""
    distance = np.where(v > 0, cote - rayon - r, r - rayon)
    return np.divide(distance, abs(v), out=np.full(v.shape, np.inf), where=v != 0)


# ---------- Dynamique ----------


def choc(r, v, masses, i, j):
    """Change les vitesses de deux disques en contact, sans perte d'énergie."""
    normale = (r[i] - r[j]) / np.linalg.norm(r[i] - r[j])
    vitesse_normale = (v[i] - v[j]) @ normale
    impulsion = 2 * masses[i] * masses[j] / (masses[i] + masses[j]) * vitesse_normale
    v[i] -= impulsion / masses[i] * normale
    v[j] += impulsion / masses[j] * normale


def simuler(r, v, rayon, masses, cote, chocs, tous_les=100):
    """Suit le gaz pendant un nombre donné de chocs ; garde un état sur `tous_les`."""
    r, v = r.astype(float), v.astype(float)
    i, j = np.triu_indices(len(r), 1)  # tous les couples de disques
    t, impulsion = 0.0, 0.0
    instants, positions, vitesses = [t], [r.copy()], [v.copy()]
    for numero in range(1, chocs + 1):
        disques = dates_entre_disques(r, v, rayon, i, j)
        parois = dates_parois(r, v, rayon, cote)
        couple, contact = np.argmin(disques), np.argmin(parois)
        duree = min(disques[couple], parois.flat[contact])
        r += v * duree
        t += duree
        if disques[couple] < parois.flat[contact]:
            choc(r, v, masses, i[couple], j[couple])
        else:
            disque, axe = divmod(contact, 2)
            impulsion += 2 * masses[disque] * abs(v[disque, axe])
            v[disque, axe] *= -1
        if numero % tous_les == 0:
            instants.append(t)
            positions.append(r.copy())
            vitesses.append(v.copy())
    force = impulsion / t / 4  # moyenne sur les quatre parois
    return Histoire(np.array(instants), np.array(positions), np.array(vitesses), force)
