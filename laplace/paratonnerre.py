"""Effet de pointe : champ au sommet d'une bosse sous un nuage d'orage.

Le sol et la bosse sont à 0 V, le champ loin de la bosse est uniforme. La bosse est une
demi-ellipse, vue en coupe et très longue : le champ exact est alors connu. Au sommet,
il vaut E0 (1 + hauteur / demi-largeur).

Méthode directe : J. W. Demmel et al., SIAM J. Matrix Anal. Appl. 20, 720 (1999).
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from laplace import champ, direct

# ---------- Paramètres ----------
e0 = 10e3  # champ sous l'orage (V/m), ordre de grandeur
hauteur = 10  # hauteur de la bosse (m)
largeur_domaine, hauteur_domaine = 80, 80  # m
dx = 0.25  # maille (m)


# ---------- Calcul ----------
def bosse(demi_largeur, dx):
    """Potentiel autour de la bosse. Axes du tableau : z, x. x = 0 est la symétrie."""
    z = np.arange(0, hauteur_domaine + dx / 2, dx)[:, None]
    x = np.arange(0, largeur_domaine + dx / 2, dx)[None, :]
    metal = (x / demi_largeur) ** 2 + (z / hauteur) ** 2 <= 1 + 1e-9
    v, impose = np.zeros(metal.shape), metal.copy()
    impose[0] = impose[-1] = True
    v[-1] = -e0 * hauteur_domaine  # le nuage, négatif : le champ monte
    return direct(v, impose), metal


def champ_axe(v, distance, dx):
    """Champ sur l'axe (V/m), à une distance donnée au-dessus du sommet."""
    i = round((hauteur + distance) / dx)
    return -(v[i + 1, 0] - v[i - 1, 0]) / (2 * dx)


def champ_exact(demi_largeur, distance):
    """Même champ pour un cylindre elliptique, par transformation conforme (V/m)."""
    z = hauteur + distance
    w = z + np.sqrt(z**2 - hauteur**2 + demi_largeur**2)
    w = w / (hauteur + demi_largeur)
    m = (hauteur - demi_largeur) / (hauteur + demi_largeur)
    return e0 * (1 + 1 / w**2) / (1 - m / w**2)


mailles = [0.5, 0.25, 0.125]
print("Champ sur l'axe, rapporté au champ loin de la bosse")
print("demi-largeur   distance   exact   maille 0,5 m   0,25 m   0,125 m")
for demi_largeur in [10, 3]:
    potentiels = [bosse(demi_largeur, maille)[0] for maille in mailles]
    for distance in [1, 2, 5]:
        champs = [
            champ_axe(v, distance, maille) / e0
            for v, maille in zip(potentiels, mailles, strict=True)
        ]
        exact = champ_exact(demi_largeur, distance) / e0
        print(
            f"{demi_largeur:<15}{distance:<11}{exact:<8.3f}"
            f"{champs[0]:<15.3f}{champs[1]:<9.3f}{champs[2]:.3f}"
        )
    print(f"  au sommet, valeur exacte : {1 + hauteur / demi_largeur:.2f}")

# ---------- Tracé ----------
fig, axes = plt.subplots(1, 2, figsize=(9, 4.6), sharey=True, layout="constrained")
for axe, demi_largeur in zip(axes, [10, 3], strict=True):
    v, metal = bosse(demi_largeur, dx)
    ez, ex = champ(v, dx)
    norme = np.ma.array(np.hypot(ex, ez) / e0, mask=metal)
    x, z = np.arange(v.shape[1]) * dx, np.arange(v.shape[0]) * dx
    for signe in (-1, 1):  # l'autre moitié, par symétrie
        image = axe.pcolormesh(signe * x, z, norme, vmin=0, vmax=4, cmap="magma")
        axe.contour(
            signe * x,
            z,
            -v / 1e3,
            np.arange(20, 600, 20),
            colors="white",
            linewidths=0.6,
        )
    axe.set(xlabel="x (m)", xlim=(-25, 25), ylim=(0, 30), aspect="equal")
    axe.set_title(f"demi-largeur {demi_largeur} m")
axes[0].set_ylabel("z (m)")
fig.colorbar(image, ax=axes, label="champ / champ loin de la bosse")
fig.savefig(Path(__file__).parent / "figures" / "paratonnerre.png", dpi=150)
plt.show()
