"""Paysage vu à travers une boule de verre, à côté d'une bille d'acier.

La boule renverse le mur de gauche à droite et de haut en bas ; la bille donne une image
droite et petite. Une coupe, tracée avec rayons.py, explique le renversement.

Référence : T. Whitted, Commun. ACM 23, 343 (1980).
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from rayons import Surface, rencontre_axe, tracer
from rayons3d import MIROIR, Plan, Sphere, photographier

# ---------- Paramètres ----------
n = 1.5  # indice du verre
distance = 6.0  # de l'œil au centre de la boule, de rayon 1 (m)
mur = 5.0  # du centre de la boule au mur (m)
taille = (480, 270)  # largeur et hauteur de l'image (pixels)
oeil = (0, -distance, 1.0)
soleil = (-0.5, -1, 1.2)  # direction vers le Soleil


# ---------- Décor ----------
def damier(points):
    """Sol : carreaux clairs et sombres, de 1 m."""
    pairs = (np.floor(points[:, 0]) + np.floor(points[:, 1])) % 2 == 0
    return np.where(pairs[:, None], [0.85, 0.85, 0.8], [0.25, 0.25, 0.3])


def quatre_couleurs(points):
    """Mur : rouge et bleu en bas, jaune et vert en haut."""
    gauche = points[:, [0]] < 0
    haut = points[:, [2]] > 1
    bas_du_mur = np.where(gauche, [0.8, 0.15, 0.1], [0.1, 0.3, 0.8])
    haut_du_mur = np.where(gauche, [0.95, 0.8, 0.1], [0.1, 0.6, 0.3])
    return np.where(haut, haut_du_mur, bas_du_mur)


def ciel(u):
    """Dégradé, plus clair à l'horizon."""
    hauteur = np.clip(u[:, [2]], 0, 1)
    horizon, zenith = np.array([0.9, 0.95, 1]), np.array([0.3, 0.5, 0.9])
    return (1 - hauteur) * horizon + hauteur * zenith


objets = [
    Plan((0, 0, 0), (0, 0, 1), damier),
    Plan((0, mur, 0), (0, -1, 0), quatre_couleurs),
    Sphere((0, 0, 1), 1.0, n),
    Sphere((2.2, 0.5, 0.7), 0.7, MIROIR),
]

# ---------- Image ----------
image = photographier(oeil, (0.5, 0, 1.0), 0.85, taille, objets, ciel, soleil)

# ---------- Coupe horizontale, à la hauteur de l'œil ----------
surfaces = [Surface(-1, 1, n), Surface(1, -1, 1.0)]  # la boule, deux dioptres
focale = n / (2 * (n - 1))
angles = np.linspace(-0.155, 0.155, 63)  # la boule est vue sous 0,167 rad
vus = []
for angle in angles:
    points, u = tracer([-distance, 0], [np.cos(angle), np.sin(angle)], surfaces)
    vus.append(points[-1][1] + (mur - points[-1][0]) * u[1] / u[0])
pente = distance + mur - distance * mur / focale
print(f"Focale près de l'axe : {focale:.2f} m, comptée depuis le centre")
print(
    f"Point vu sur le mur : {pente:.1f} m par radian, au lieu de {distance + mur:.0f}"
)

points, u = tracer([-distance, 0], [np.cos(1e-4), np.sin(1e-4)], surfaces)
print(f"Image de l'œil par la boule : à {rencontre_axe(points[-1], u):.2f} m du centre")

# ---------- Tracé ----------
fig = plt.figure(figsize=(9, 8), layout="constrained")
axes = fig.subplot_mosaic(
    [["image", "image"], ["coupe", "vus"]],
    height_ratios=[1.7, 1],
    width_ratios=[1.6, 1],
)
axes["image"].imshow(image)
axes["image"].set_axis_off()

axe = axes["coupe"]
axe.add_patch(plt.Circle((0, 0), 1, color="lightblue"))
axe.plot([mur, mur], [-4, 0], color=(0.1, 0.3, 0.8), linewidth=5)
axe.plot([mur, mur], [0, 4], color=(0.8, 0.15, 0.1), linewidth=5)
for angle in np.linspace(-0.12, 0.12, 7):
    points, u = tracer([-distance, 0], [np.cos(angle), np.sin(angle)], surfaces)
    points.append(points[-1] + (mur - points[-1][0]) / u[0] * u)
    axe.plot(*np.array(points).T, "k", linewidth=0.8)
axe.plot(-distance, 0, "ko")
axe.annotate("œil", (-distance, 0.35), ha="center")
axe.set(xlabel="distance au centre (m)", ylabel="vers la gauche (m)", aspect="equal")
axe.set_title("vue de dessus")

axe = axes["vus"]
axe.plot(angles, vus, label="tracé exact")
axe.plot(angles, pente * angles, "--", label="petits angles")
axe.plot(angles, (distance + mur) * angles, ":", color="0.5", label="sans la boule")
axe.set(xlabel="direction du regard (rad)", ylabel="point vu sur le mur (m)")
axe.set(ylim=(-5, 5))
axe.legend(fontsize="small")
axe.grid(alpha=0.3)
fig.savefig(Path(__file__).parent / "figures" / "boule.png", dpi=150)
plt.show()
