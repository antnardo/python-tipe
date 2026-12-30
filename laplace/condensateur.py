"""Condensateur plan : lignes de champ, effets de bord et capacité.

Deux plaques longues, vues en coupe, à +5 V et -5 V, dans une boîte à la masse. La
capacité est comparée à la formule du condensateur infini, puis à celle de Palmer,
qui tient compte des bords.

    H. B. Palmer, Electr. Eng. 56, 363 (1937)
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from laplace import EPSILON_0, champ, charge, direct

# ---------- Paramètres ----------
largeur = 0.10  # largeur des plaques (m)
ecart = 0.02  # distance entre les plaques (m)
boite = 0.60  # côté de la boîte (m)
dx = 0.002  # maille (m)
tension = 10  # différence de potentiel (V)


# ---------- Calcul ----------
def plaques(ecart, boite, dx):
    """Potentiel et charge de la plaque du haut (C/m). Axes du tableau : z, x."""
    n = round(boite / dx)
    milieu, demi_ecart, demi_largeur = (
        n // 2,
        round(ecart / 2 / dx),
        round(largeur / 2 / dx),
    )
    v, impose = np.zeros((n + 1, n + 1)), np.zeros((n + 1, n + 1), bool)
    impose[[0, -1]] = impose[:, [0, -1]] = True  # la boîte, à 0 V

    haut = np.zeros_like(impose)
    haut[milieu + demi_ecart, milieu - demi_largeur : milieu + demi_largeur + 1] = True
    bas = haut[::-1]
    v[haut], v[bas] = tension / 2, -tension / 2
    v = direct(v, impose | haut | bas)
    return v, charge(v, haut, dx)


def capacite_infinie(ecart):
    return EPSILON_0 * largeur / ecart


def capacite_palmer(ecart):
    rapport = largeur / ecart
    return EPSILON_0 * (rapport + (1 + np.log(2 * np.pi * rapport)) / np.pi)


v, q = plaques(ecart, boite, dx)
print("Capacité par mètre de longueur (pF/m)")
print(f"  calculée            {1e12 * q / tension:.2f}")
print(f"  condensateur infini {1e12 * capacite_infinie(ecart):.2f}")
print(f"  formule de Palmer   {1e12 * capacite_palmer(ecart):.2f}")

print("Influence de la maille, puis de la boîte")
for maille in [0.005, 0.0025, 0.002]:
    _, q = plaques(ecart, boite, maille)
    print(f"  maille {1e3 * maille:.1f} mm, boîte {boite} m : {1e12 * q / tension:.2f}")
for cote in [0.2, 0.4, 0.8]:
    _, q = plaques(ecart, cote, 0.0025)
    print(f"  maille 2.5 mm, boîte {cote} m : {1e12 * q / tension:.2f}")

# ---------- Tracé ----------
position = 100 * (np.arange(len(v)) * dx - boite / 2)  # cm
ez, ex = champ(v, dx)
norme = np.hypot(ex, ez)
fig, axe = plt.subplots(figsize=(7, 5.5), layout="constrained")
image = axe.pcolormesh(position, position, norme, cmap="viridis", vmax=800)
fig.colorbar(image, label="E (V/m)")
axe.contour(
    position, position, v, np.arange(-4.5, 5, 1), colors="white", linewidths=0.7
)
axe.streamplot(position, position, ex, ez, color="orange", density=1.2, linewidth=0.6)
for signe in (-1, 1):
    axe.plot([-50 * largeur, 50 * largeur], [signe * 50 * ecart] * 2, "r", linewidth=3)
axe.set(xlabel="x (cm)", ylabel="z (cm)", xlim=(-10, 10), ylim=(-8, 8), aspect="equal")
axe.set_title("Équipotentielles (blanc) et lignes de champ (orange)")
fig.savefig(Path(__file__).parent / "figures" / "condensateur.png", dpi=150)
plt.show()
