"""Mouvement des planètes et de sondes spatiales, sous leur attraction mutuelle.

Les positions de départ viennent des éléments orbitaux du JPL, valables de 1800 à
2050. Une sonde est un corps comme un autre, de masse nulle : elle subit
l'attraction sans l'exercer.

Deux intégrateurs : verlet, à pas fixe, pour suivre des planètes longtemps ;
adaptatif, pour une sonde qui passe près d'une planète. Les exemples sont dans
planetes.py et sonde_mars.py, les vérifications dans systeme_solaire_preuves.py.

Algorithmes :
    L. Verlet, Phys. Rev. 159, 98 (1967)
    W. C. Swope et al., J. Chem. Phys. 76, 637 (1982) : forme avec les vitesses
Données : JPL, https://ssd.jpl.nasa.gov/planets/approx_pos.html (table 1)
    et https://ssd.jpl.nasa.gov/astro_par.html (produits GM, éphémérides DE440)
"""

from datetime import datetime

import numpy as np
from scipy.integrate import solve_ivp

UA = 1.495978707e11  # unité astronomique (m)
JOUR = 86400.0  # s
SIECLE = 36525 * JOUR  # siècle julien (s)
GM_SOLEIL = 1.32712440041279419e20  # m³/s²

# Pour chaque planète : demi-grand axe (ua), excentricité, inclinaison, longitude
# moyenne, longitude du périhélie, longitude du nœud ascendant (degrés) ; dessous,
# la variation de chacun par siècle. "Terre" est le centre de masse Terre-Lune.
ELEMENTS = {
    "Mercure": [
        [0.38709927, 0.20563593, 7.00497902, 252.25032350, 77.45779628, 48.33076593],
        [0.00000037, 0.00001906, -0.00594749, 149472.67411175, 0.16047689, -0.12534081],
    ],
    "Vénus": [
        [0.72333566, 0.00677672, 3.39467605, 181.97909950, 131.60246718, 76.67984255],
        [0.00000390, -0.00004107, -0.00078890, 58517.81538729, 0.00268329, -0.27769418],
    ],
    "Terre": [
        [1.00000261, 0.01671123, -0.00001531, 100.46457166, 102.93768193, 0.0],
        [0.00000562, -0.00004392, -0.01294668, 35999.37244981, 0.32327364, 0.0],
    ],
    "Mars": [
        [1.52371034, 0.09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891],
        [0.00001847, 0.00007882, -0.00813131, 19140.30268499, 0.44441088, -0.29257343],
    ],
    "Jupiter": [
        [5.20288700, 0.04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909],
        [-0.00011607, -0.00013253, -0.00183714, 3034.74612775, 0.21252668, 0.20469106],
    ],
    "Saturne": [
        [9.53667594, 0.05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448],
        [-0.00125060, -0.00050991, 0.00193609, 1222.49362201, -0.41897216, -0.28867794],
    ],
    "Uranus": [
        [19.18916464, 0.04725744, 0.77263783, 313.23810451, 170.95427630, 74.01692503],
        [-0.00196176, -0.00004397, -0.00242939, 428.48202785, 0.40805281, 0.04240589],
    ],
    "Neptune": [
        [30.06992276, 0.00859048, 1.77004347, -55.12002969, 44.96476227, 131.78422574],
        [0.00026291, 0.00005105, 0.00035372, 218.45945325, -0.32241464, -0.00508664],
    ],
}

# Produits GM (m³/s²), satellites compris
GM = {
    "Mercure": 2.2031868551e13,
    "Vénus": 3.24858592e14,
    "Terre": 4.03503235625e14,
    "Mars": 4.2828375816e13,
    "Jupiter": 1.267127641e17,
    "Saturne": 3.79405848418e16,
    "Uranus": 5.7945564e15,
    "Neptune": 6.83652710058e15,
}


# ---------- Conditions initiales ----------


def date(annee, mois, jour):
    """Temps écoulé (s) depuis le 1er janvier 2000 à midi, origine des éléments."""
    ecoule = datetime(annee, mois, jour) - datetime(2000, 1, 1, 12)
    return ecoule.total_seconds()


def kepler(anomalie_moyenne, e):
    """Résout E - e sin(E) = M par la méthode de Newton."""
    m = (anomalie_moyenne + np.pi) % (2 * np.pi) - np.pi
    u = m + e * np.sin(m)
    for _ in range(10):
        u = u - (u - e * np.sin(u) - m) / (1 - e * np.cos(u))
    return u


def position_vitesse(planete, t):
    """Position (m) et vitesse (m/s) par rapport au Soleil, à la date t (s)."""
    depart, variation = np.array(ELEMENTS[planete])
    a, e, *angles = depart + variation * t / SIECLE
    inclinaison, longitude, perihelie, noeud = np.radians(angles)
    a *= UA

    # Dans le plan de l'orbite, x pointant vers le périhélie
    u = kepler(longitude - perihelie, e)
    b = a * np.sqrt(1 - e**2)
    vitesse_u = np.sqrt((GM_SOLEIL + GM[planete]) / a**3) / (1 - e * np.cos(u))
    r = np.array([a * (np.cos(u) - e), b * np.sin(u), 0])
    v = np.array([-a * np.sin(u), b * np.cos(u), 0]) * vitesse_u

    # Trois rotations vers le repère de l'écliptique
    passage = (
        rotation_z(noeud) @ rotation_x(inclinaison) @ rotation_z(perihelie - noeud)
    )
    return passage @ r, passage @ v


def rotation_z(angle):
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def rotation_x(angle):
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def systeme(planetes, t):
    """Produits GM, positions et vitesses du Soleil (indice 0) et des planètes.

    Le repère est celui du centre de masse.
    """
    gm = np.array([GM_SOLEIL] + [GM[nom] for nom in planetes])
    etats = [position_vitesse(nom, t) for nom in planetes]
    r = np.array([np.zeros(3)] + [etat[0] for etat in etats])
    v = np.array([np.zeros(3)] + [etat[1] for etat in etats])
    return gm, r - gm @ r / gm.sum(), v - gm @ v / gm.sum()


def ajouter_sonde(gm, r, v, position, vitesse):
    """Ajoute une sonde, de masse nulle, à la fin des tableaux."""
    return np.append(gm, 0), np.vstack([r, position]), np.vstack([v, vitesse])


# ---------- Dynamique ----------


def acceleration(gm, r):
    """Accélération de chaque corps (m/s²) : somme des attractions des autres."""
    ecarts = r[None, :] - r[:, None]  # ecarts[i, j] va du corps i au corps j
    carres = np.sum(ecarts**2, axis=2)
    np.fill_diagonal(carres, np.inf)  # un corps ne s'attire pas lui-même
    return np.einsum("j,ijk->ik", gm, ecarts / carres[:, :, None] ** 1.5)


def verlet(gm, r, v, duree, pas, tous_les=1):
    """Intègre à pas fixe ; garde un instant sur `tous_les`. Renvoie t, r, v."""
    nombre = round(duree / pas)
    a = acceleration(gm, r)
    instants, positions, vitesses = [0.0], [r], [v]
    for k in range(1, nombre + 1):
        v_milieu = v + a * pas / 2
        r = r + v_milieu * pas
        a = acceleration(gm, r)
        v = v_milieu + a * pas / 2
        if k % tous_les == 0:
            instants.append(k * pas)
            positions.append(r)
            vitesses.append(v)
    return np.array(instants), np.array(positions), np.array(vitesses)


def adaptatif(gm, r, v, instants, rtol=1e-10):
    """Intègre par Runge-Kutta d'ordre 8, à pas adaptatif. Renvoie r, v."""
    n = len(gm)

    def derivee(t, etat):
        r, v = etat.reshape(2, n, 3)
        return np.concatenate([v.ravel(), acceleration(gm, r).ravel()])

    solution = solve_ivp(
        derivee,
        [instants[0], instants[-1]],
        np.concatenate([r.ravel(), v.ravel()]),
        method="DOP853",
        t_eval=instants,
        rtol=rtol,
        atol=1e-3,  # un millimètre, ou un millimètre par seconde
    )
    if not solution.success:
        raise RuntimeError(solution.message)
    r, v = np.split(solution.y.T.reshape(-1, 2 * n, 3), 2, axis=1)
    return r, v


# ---------- Grandeurs conservées ----------


def energie(gm, r, v):
    """Énergie mécanique totale, multipliée par la constante G (unités SI)."""
    distances = np.linalg.norm(r[None, :] - r[:, None], axis=2)
    np.fill_diagonal(distances, np.inf)
    cinetique = np.sum(gm * np.sum(v**2, axis=1)) / 2
    return cinetique - np.sum(np.outer(gm, gm) / distances) / 2


def moment_cinetique(gm, r, v):
    """Moment cinétique total, multiplié par la constante G (unités SI)."""
    return gm @ np.cross(r, v)
