"""Aberration sphérique d'une lentille plan-convexe, dans ses deux sens.

La même lentille donne un foyer bien plus net quand sa face bombée regarde la source
lointaine. Le tracé exact le montre, et chiffre l'écart.

Référence : G. H. Spencer, M. V. R. K. Murty, J. Opt. Soc. Am. 52, 672 (1962).
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from rayons import Surface, rencontre_axe, tracer

# ---------- Paramètres ----------
n = 1.5168  # verre BK7 à 588 nm
rayon = 0.05168  # rayon de la face bombée (m) : focale de 10 cm
epaisseur = 0.008  # épaisseur au centre (m)
demi_hauteur = 0.02  # rayon d'ouverture (m)

lentilles = {
    "face plane vers la source": [
        Surface(0, np.inf, n, demi_hauteur),
        Surface(epaisseur, -rayon, 1.0, demi_hauteur),
    ],
    "face bombée vers la source": [
        Surface(0, rayon, n, demi_hauteur),
        Surface(epaisseur, np.inf, 1.0, demi_hauteur),
    ],
}


# ---------- Calcul ----------
def foyer(surfaces, h):
    """Abscisse (m) où un rayon parallèle à l'axe, à la hauteur h, coupe l'axe."""
    points, u = tracer([-0.02, h], [1, 0], surfaces)
    return rencontre_axe(points[-1], u)


hauteurs = np.linspace(1e-5, 0.95 * demi_hauteur, 60)
print(f"Focale attendue : {1e3 * rayon / (n - 1):.1f} mm")
print(
    "Écart entre le foyer des rayons à la hauteur h et celui des rayons centraux (mm)"
)
print(f"{'':<28}" + "".join(f"h = {h} mm".rjust(12) for h in [5, 10, 15]))
for nom, surfaces in lentilles.items():
    central = foyer(surfaces, 1e-5)
    ecarts = [1e3 * (foyer(surfaces, 1e-3 * h) - central) for h in [5, 10, 15]]
    print(f"{nom:<28}" + "".join(f"{ecart:>12.2f}" for ecart in ecarts))


# ---------- Tracé ----------
def dessiner(axe, surface):
    """Trace le profil d'une surface."""
    y = np.linspace(-demi_hauteur, demi_hauteur, 100)
    x = np.full_like(y, surface.sommet)
    if np.isfinite(surface.rayon):
        fleche = abs(surface.rayon) - np.sqrt(surface.rayon**2 - y**2)
        x += np.sign(surface.rayon) * fleche
    axe.plot(1e3 * x, 1e3 * y, "tab:blue")


fig = plt.figure(figsize=(9, 7), layout="constrained")
axes = fig.subplot_mosaic(
    [["plane", "plane"], ["bombee", "bombee"], ["zoom", "courbe"]]
)
fin = 0.125
for axe, (nom, surfaces) in zip(
    [axes["plane"], axes["bombee"]], lentilles.items(), strict=True
):
    for surface in surfaces:
        dessiner(axe, surface)
    for h in np.linspace(-0.018, 0.018, 13):
        points, u = tracer([-0.02, h], [1, 0], surfaces)
        points.append(points[-1] + (fin - points[-1][0]) / u[0] * u)
        axe.plot(*(1e3 * np.array(points).T), "tab:red", linewidth=0.7)
    axe.set(title=nom, ylabel="y (mm)", aspect="equal", xlim=(-20, 1e3 * fin))

axe = axes["zoom"]
for h in np.linspace(-0.018, 0.018, 25):
    points, u = tracer([-0.02, h], [1, 0], lentilles["face bombée vers la source"])
    x = np.array([0.085, 0.105])
    y = points[-1][1] + (x - points[-1][0]) * u[1] / u[0]
    axe.plot(1e3 * x, 1e3 * y, "tab:red", linewidth=0.6)
axe.set(title="face bombée : zoom au foyer", xlabel="x (mm)", ylabel="y (mm)")
axe.set(ylim=(-1.5, 1.5), xlim=(85, 105))

axe = axes["courbe"]
for nom, surfaces in lentilles.items():
    ecarts = [foyer(surfaces, h) - foyer(surfaces, 1e-5) for h in hauteurs]
    axe.plot(1e3 * hauteurs, 1e3 * np.array(ecarts), label=nom)
axe.set(xlabel="hauteur du rayon (mm)", ylabel="écart au foyer (mm)")
axe.set_title("aberration sphérique")
axe.legend(fontsize="small")
axe.grid(alpha=0.3)
fig.savefig(Path(__file__).parent / "figures" / "lentille.png", dpi=150)
plt.show()
