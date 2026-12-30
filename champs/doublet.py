"""Doublet de charges : lignes de champ, et validité de l'approximation dipolaire.

Deux charges opposées. Loin d'elles, le champ doit être celui d'un dipôle. On
mesure à partir de quelle distance c'est vrai.

Intégration des lignes : J. R. Dormand, P. J. Prince, J. Comput. Appl. Math. 6, 19
(1980), par scipy.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from champs import K_COULOMB, electrique, ligne

# ---------- Paramètres ----------
q = 1e-9  # C
a = 0.02  # distance entre les charges (m)
charges = [q, -q]
positions = np.array([[0, 0, a / 2], [0, 0, -a / 2]])
moment = np.array([0, 0, q * a])  # C m, de la charge - vers la charge +


# ---------- Calcul ----------
def dipole(points):
    """Champ du dipôle ponctuel de même moment (V/m)."""
    r = np.linalg.norm(points, axis=-1, keepdims=True)
    radial = points / r
    projection = np.sum(radial * moment, axis=-1, keepdims=True)
    return K_COULOMB * (3 * projection * radial - moment) / r**3


angle = np.linspace(0, np.pi, 181)
directions = np.column_stack([np.sin(angle), 0 * angle, np.cos(angle)])
rapports = np.array([1, 2, 5, 10, 20, 50])
ecarts = []
print("r / a   plus grand écart relatif au dipôle")
for rapport in rapports:
    points = rapport * a * directions
    exact, _ = electrique(charges, positions, points)
    difference = np.linalg.norm(dipole(points) - exact, axis=1)
    ecarts.append(np.max(difference / np.linalg.norm(exact, axis=1)))
    print(f"{rapport:<8}{ecarts[-1]:.1e}")
print(f"écart multiplié par (r / a)², à 50 a : {ecarts[-1] * 50**2:.2f}")


# ---------- Tracé ----------
def champ(point):
    return electrique(charges, positions, point)[0]


def pres_de_la_charge(point):
    return np.linalg.norm(point - positions[1]) - 0.05 * a


fig, (gauche, droite) = plt.subplots(1, 2, figsize=(9.5, 4.4), layout="constrained")
for depart in np.linspace(0, 2 * np.pi, 16, endpoint=False) + 0.1:
    point = positions[0] + 0.05 * a * np.array([np.sin(depart), 0, np.cos(depart)])
    trace = 100 * ligne(champ, point, 15 * a, pres_de_la_charge)
    gauche.plot(trace[:, 0], trace[:, 2], color="tab:blue", linewidth=0.8)
x = np.linspace(-3 * a, 3 * a, 200)
xx, zz = np.meshgrid(x, x)
_, v = electrique(charges, positions, np.stack([xx, 0 * xx, zz], axis=-1))
niveaux = [-400, -200, -100, -50, 0, 50, 100, 200, 400]
gauche.contour(100 * x, 100 * x, v, niveaux, colors="gray", linewidths=0.7)
gauche.plot(0, 50 * a, "o", color="tab:red")
gauche.plot(0, -50 * a, "o", color="tab:green")
gauche.set(xlabel="x (cm)", ylabel="z (cm)", aspect="equal", xlim=(-6, 6), ylim=(-6, 6))
droite.loglog(rapports, ecarts, "o", label="calcul")
droite.loglog(rapports, ecarts[-1] * (50 / rapports) ** 2, "k--", label="pente -2")
droite.set(xlabel="r / a", ylabel="écart relatif au dipôle")
droite.legend()
droite.grid(alpha=0.3, which="both")
fig.savefig(Path(__file__).parent / "figures" / "doublet.png", dpi=150)
plt.show()
