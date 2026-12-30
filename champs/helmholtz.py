"""Bobines de Helmholtz : un champ magnétique presque uniforme.

Deux bobines de même axe, écartées de leur rayon. On calcule le champ partout, et
l'on mesure la zone où il est uniforme à mieux que 1 %.

Champ d'un segment : J. D. Hanson, S. P. Hirshman, Phys. Plasmas 9, 4410 (2002).
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from champs import K_BIOT, magnetique, spire

# ---------- Paramètres ----------
rayon = 0.15  # m
spires = 100  # nombre de tours de chaque bobine
courant = 1.0  # A


# ---------- Calcul ----------
def bobines(ecart, points):
    """Champ (T) des deux bobines, réduites chacune à une spire de courant N I."""
    return sum(
        magnetique(spire(rayon, z), spires * courant, points)
        for z in (-ecart / 2, ecart / 2)
    )


centre = bobines(rayon, [0, 0, 0])[2]
formule = (4 / 5) ** 1.5 * 4 * np.pi * K_BIOT * spires * courant / rayon
print(f"Champ au centre : {1e3 * centre:.4f} mT, formule {1e3 * formule:.4f} mT")

z = np.linspace(-0.2, 0.2, 401)
axe_z = np.column_stack([0 * z, 0 * z, z])
profils = {}
print("écart / rayon   longueur où B varie de moins de 1 % (cm)")
for rapport in [0.8, 1.0, 1.2]:
    b = bobines(rapport * rayon, axe_z)[:, 2]
    profils[rapport] = b
    ecarts = abs(b / b[len(z) // 2] - 1)
    dehors = np.flatnonzero((ecarts > 0.01) & (z > 0))[0]
    print(f"{rapport:<16}{200 * z[dehors - 1]:.1f}")

# ---------- Tracé ----------
fig, (gauche, droite) = plt.subplots(1, 2, figsize=(9.5, 4.2), layout="constrained")
for rapport, b in profils.items():
    gauche.plot(100 * z, 1e3 * b, label=f"écart = {rapport} R")
gauche.set(xlabel="z (cm)", ylabel="B sur l'axe (mT)")
gauche.legend()
gauche.grid(alpha=0.3)

x = np.linspace(-0.25, 0.25, 90)
xx, zz = np.meshgrid(x, x)
b = bobines(rayon, np.stack([xx, 0 * xx, zz], axis=-1))
ecart = 100 * (np.linalg.norm(b, axis=-1) / centre - 1)
droite.streamplot(100 * x, 100 * x, b[..., 0], b[..., 2], color="gray", linewidth=0.6)
zone = droite.contourf(
    100 * x,
    100 * x,
    abs(ecart),
    [0, 1, 5],
    colors=["tab:green", "palegreen"],
    alpha=0.7,
)
fig.colorbar(zone, label="écart à B au centre (%)")
for cote in (-1, 1):
    droite.plot([-100 * rayon, 100 * rayon], [cote * 50 * rayon] * 2, "ko")
droite.set(xlabel="x (cm)", ylabel="z (cm)", aspect="equal")
fig.savefig(Path(__file__).parent / "figures" / "helmholtz.png", dpi=150)
plt.show()
