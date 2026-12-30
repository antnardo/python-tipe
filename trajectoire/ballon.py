"""Coup franc de football : traînée et effet Magnus.

Le ballon part à 25 m du but et tourne autour d'un axe vertical. On compare trois
modèles : sans air, avec traînée, avec traînée et effet Magnus.

Modèle et données : G. Dupeux, A. Le Goff, D. Quéré, C. Clanet, « The spinning ball
spiral », New J. Phys. 12, 093004 (2010).
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from trajectoire import acceleration, arret, magnus, poids, simuler, trainee

# ---------- Paramètres ----------
rayon = 0.105  # rayon du ballon (m), Dupeux, tableau 1
rho = 1.2  # masse volumique de l'air (kg/m³), à 20 °C
m = 74 * rho * 4 / 3 * np.pi * rayon**3  # densité relative à l'air : 74, tableau 1
cd = 0.4  # coefficient de traînée, Dupeux, partie 3.1
cn = 0.13  # coefficient de portance dans l'air, Dupeux, partie 3.2

vitesse = 30  # vitesse initiale (m/s), tableau 1
spin = 0.21  # R omega / vitesse, tableau 1
elevation = np.radians(12)  # angle de tir au-dessus de l'horizontale (choisi)
distance = 25  # distance au but (m) (choisie)

# ---------- Calcul ----------
omega = [0, 0, spin * vitesse / rayon]
v0 = [vitesse * np.cos(elevation), 0, vitesse * np.sin(elevation)]


def distance_au_but(t, r, v):
    return r[0] - distance


def altitude(t, r, v):
    return r[2]


arrets = [arret(distance_au_but), arret(altitude, sens=-1)]

p = poids(m)
f = trainee(rho, np.pi * rayon**2, cd)
modeles = {
    "sans air": [p],
    "traînée": [p, f],
    "traînée et Magnus": [p, f, magnus(rho, rayon, omega, cn)],
}
vols = {
    nom: simuler(acceleration(forces, m), [0, 0, 0], v0, 5, arrets)
    for nom, forces in modeles.items()
}

print(f"m = {m:.3f} kg, rotation : {omega[2] / (2 * np.pi):.1f} tours/s")
print(
    f"{'Modèle':<20}{'durée (s)':>10}{'x (m)':>8}{'y (m)':>8}{'z (m)':>8}{'v (m/s)':>9}"
)
for nom, vol in vols.items():
    x, y, z = vol.r[:, -1]
    v = np.linalg.norm(vol.v[:, -1])
    print(f"{nom:<20}{vol.t[-1]:>10.3f}{x:>8.2f}{y:>8.2f}{z:>8.2f}{v:>9.1f}")

# ---------- Tracé ----------
fig, (dessus, cote) = plt.subplots(
    2, 1, figsize=(7, 6), sharex=True, layout="constrained"
)
styles = {"sans air": ":", "traînée": "--", "traînée et Magnus": "-"}
for nom, vol in vols.items():
    x, y, z = vol.r
    dessus.plot(x, y, styles[nom], label=nom)
    cote.plot(x, z, styles[nom], label=nom)

# Le but mesure 7,32 m sur 2,44 m ; le tir part dans l'axe de son centre
dessus.plot([distance] * 2, [-3.66, 3.66], "k", linewidth=3)
cote.plot([distance] * 2, [0, 2.44], "k", linewidth=3)
dessus.set(ylabel="y (m)", title="Vue de dessus")
cote.set(xlabel="x (m)", ylabel="z (m)", title="Vue de côté")
dessus.legend(loc="upper left")
for axe in (dessus, cote):
    axe.grid(alpha=0.3)

fig.savefig(Path(__file__).parent / "figures" / "ballon.png", dpi=150)
plt.show()
