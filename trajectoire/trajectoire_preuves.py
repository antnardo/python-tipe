"""Vérifications de trajectoire.py sur des cas à solution connue.

Chaque fonction renvoie la valeur attendue et la valeur calculée. Lancer ce fichier
affiche le tableau, puis l'effet de la tolérance et la comparaison avec Euler.
"""

import numpy as np

from trajectoire import (
    acceleration,
    arret,
    lorentz,
    magnus,
    poids,
    simuler,
    trainee,
    travail,
)

G = 9.81  # pesanteur (m/s²)


def altitude(t, r, v):
    return r[2]


au_sol = arret(altitude, sens=-1)


def portee_sans_frottement():
    """Portée d'un tir dans le vide : v² sin(2 alpha) / g."""
    vitesse, alpha = 30, np.radians(40)
    v0 = [vitesse * np.cos(alpha), 0, vitesse * np.sin(alpha)]
    tir = simuler(acceleration([poids(1)], 1), [0, 0, 0], v0, 10, [au_sol])
    return vitesse**2 * np.sin(2 * alpha) / G, tir.r[0, -1]


def chute_avec_trainee(rtol=1e-9):
    """Hauteur de chute sous traînée quadratique : (V²/g) ln ch(g t / V)."""
    m, rho, surface, cd, duree = 0.43, 1.2, 0.035, 0.4, 5
    v_limite = np.sqrt(2 * m * G / (rho * surface * cd))
    a = acceleration([poids(m), trainee(rho, surface, cd)], m)
    chute = simuler(a, [0, 0, 0], [0, 0, 0], duree, rtol=rtol)
    attendu = v_limite**2 / G * np.log(np.cosh(G * duree / v_limite))
    return attendu, -chute.r[2, -1]


def spirale():
    """Angle dont tourne une balle sans pesanteur (Dupeux et al., 2010, éq. 6).

    Traînée et Magnus ensemble : theta = (4 Cn/Cd) (R omega/U) (exp(s/L) - 1), où s
    est la distance parcourue et L = 2 m / (rho S Cd).
    """
    m, rho, rayon, cd, cn, omega, vitesse = 0.43, 1.2, 0.105, 0.4, 0.1, 60, 30
    surface = np.pi * rayon**2
    forces = [trainee(rho, surface, cd), magnus(rho, rayon, [0, 0, omega], cn)]
    vol = simuler(acceleration(forces, m), [0, 0, 0], [vitesse, 0, 0], 5)
    longueur = 2 * m / (rho * surface * cd)
    s = longueur * np.log(1 + vitesse * vol.t[-1] / longueur)
    attendu = 4 * cn / cd * rayon * omega / vitesse * (np.exp(s / longueur) - 1)
    return attendu, np.arctan2(vol.v[1, -1], vol.v[0, -1])


def bilan_energie():
    """Tir avec toutes les forces : variation de l'énergie, travail de la traînée."""
    m, rho, rayon = 0.43, 1.2, 0.105
    frottement = trainee(rho, np.pi * rayon**2, 0.4)
    forces = [poids(m), frottement, magnus(rho, rayon, [0, 20, 60], 0.13)]
    tir = simuler(acceleration(forces, m), [0, 0, 0], [25, 0, 15], 10, [au_sol])
    energie = 0.5 * m * np.sum(tir.v**2, axis=0) + m * G * tir.r[2]
    return energie[-1] - energie[0], travail(frottement, tir)


def energie_dans_b(rtol=1e-9):
    """Énergie d'une charge après 100 tours dans B, rapportée à sa valeur initiale."""
    a = acceleration([lorentz(1, [0, 0, 0], [0, 0, 1])], 1)
    mouvement = simuler(a, [0, 0, 0], [1, 0, 0], 200 * np.pi, rtol=rtol)
    return 1.0, np.sum(mouvement.v[:, -1] ** 2)


def chute_euler(pas):
    """La chute avec traînée, par la méthode d'Euler : à ne pas employer."""
    m, k, duree = 0.43, 0.5 * 1.2 * 0.035 * 0.4, 5
    z, v = 0.0, 0.0
    for _ in range(round(duree / pas)):
        z, v = z + v * pas, v + (G - k * v**2 / m) * pas
    return z


PREUVES = {
    "Portée dans le vide (m)": portee_sans_frottement,
    "Chute avec traînée (m)": chute_avec_trainee,
    "Spirale : angle final (rad)": spirale,
    "Bilan d'énergie (J)": bilan_energie,
    "Énergie dans B, 100 tours": energie_dans_b,
}


if __name__ == "__main__":
    print(f"{'Preuve':<30}{'attendu':>14}{'obtenu':>14}{'écart relatif':>16}")
    for nom, preuve in PREUVES.items():
        attendu, obtenu = preuve()
        ecart = abs(obtenu / attendu - 1)
        print(f"{nom:<30}{attendu:>14.8f}{obtenu:>14.8f}{ecart:>16.1e}")
        assert ecart < 1e-6, f"{nom} : écart trop grand"

    print("\nEffet de la tolérance (1e-3 est la valeur par défaut de solve_ivp)")
    print(f"{'rtol':<10}{'écart, chute':>16}{'écart, B':>16}")
    for rtol in [1e-3, 1e-6, 1e-9]:
        chute, champ = chute_avec_trainee(rtol), energie_dans_b(rtol)
        ecarts = [abs(obtenu / attendu - 1) for attendu, obtenu in [chute, champ]]
        print(f"{rtol:<10.0e}{ecarts[0]:>16.1e}{ecarts[1]:>16.1e}")

    print("\nMéthode d'Euler sur la chute : l'écart suit le pas (ordre 1)")
    attendu, _ = chute_avec_trainee()
    for pas in [0.1, 0.05, 0.025]:
        print(
            f"pas = {pas:<8}écart relatif = {abs(chute_euler(pas) / attendu - 1):.1e}"
        )
