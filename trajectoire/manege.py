"""Référentiel tournant : Coriolis sur un manège, puis chute déviée vers l'est.

Une bille glisse sans frottement sur un plateau tournant. Vue du plateau, elle subit
deux forces d'inertie. Vue du sol, elle va tout droit : le changement de coordonnées
donne donc la solution exacte.

Algorithme : J. R. Dormand, P. J. Prince, J. Comput. Appl. Math. 6, 19 (1980).
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from trajectoire import acceleration, arret, poids, simuler

# ---------- Paramètres ----------
m = 0.1  # masse de la bille (kg) ; elle disparaît du résultat
omega = np.array([0, 0, 1.5])  # rotation du plateau (rad/s)
r0 = np.array([-1.0, 0, 0])  # départ, dans le plateau (m)
v0 = np.array([1.0, 0, 0])  # vitesse par rapport au plateau (m/s)
duree = 3  # s


# ---------- Forces d'inertie ----------
def coriolis(m, omega):
    def force(t, r, v):
        return -2 * m * np.cross(omega, v)

    return force


def entrainement(m, omega):
    """Force centrifuge, pour une rotation uniforme."""

    def force(t, r, v):
        return -m * np.cross(omega, np.cross(omega, r))

    return force


# ---------- Manège ----------
def vers_plateau(t, r):
    """Coordonnées dans le plateau d'un point repéré au sol. r : (3, n)."""
    c, s = np.cos(omega[2] * t), np.sin(omega[2] * t)
    x, y, z = r
    return np.array([c * x + s * y, -s * x + c * y, z])


forces = [coriolis(m, omega), entrainement(m, omega)]
vol = simuler(acceleration(forces, m), r0, v0, duree)
vitesse_sol = v0 + np.cross(omega, r0)
au_sol = r0[:, None] + vitesse_sol[:, None] * vol.t
exact = vers_plateau(vol.t, au_sol)
print(f"Écart au changement de coordonnées : {np.max(abs(vol.r - exact)):.0e} m")

# ---------- Déviation vers l'est ----------
latitude = np.radians(48.85)
hauteur = 100  # m
rotation = 7.292e-5  # rad/s
terre = rotation * np.array([0, np.cos(latitude), np.sin(latitude)])  # est, nord, haut


def altitude(t, r, v):
    return r[2]


chute = simuler(
    acceleration([poids(m), coriolis(m, terre)], m),
    [0, 0, hauteur],
    [0, 0, 0],
    20,
    [arret(altitude, -1)],
)
fin = chute.r[:, -1]
g = 9.81
attendue = rotation * np.cos(latitude) * g / 3 * np.sqrt(2 * hauteur / g) ** 3
print(f"Chute de {hauteur} m à Paris : {1e3 * fin[0]:.2f} mm vers l'est,", end=" ")
print(f"formule {1e3 * attendue:.2f} mm")

# ---------- Tracé ----------
fig, (gauche, droite) = plt.subplots(1, 2, figsize=(9, 4.5), layout="constrained")
gauche.plot(au_sol[0], au_sol[1])
gauche.set_title("vue du sol")
droite.plot(vol.r[0], vol.r[1], label="calcul avec forces d'inertie")
droite.plot(exact[0, ::20], exact[1, ::20], "k.", label="changement de coordonnées")
droite.set_title("vue du plateau")
droite.legend(fontsize="small")
for axe in (gauche, droite):
    axe.plot(r0[0], r0[1], "go")
    axe.set(xlabel="x (m)", ylabel="y (m)", aspect="equal")
    axe.grid(alpha=0.3)
fig.savefig(Path(__file__).parent / "figures" / "manege.png", dpi=150)
plt.show()
