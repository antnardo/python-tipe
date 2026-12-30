"""Les huit planètes pendant deux siècles, à partir du 1er janvier 2000.

On vérifie la troisième loi de Kepler, l'énergie, et l'écart aux positions que donnent
les éléments orbitaux dix ans plus tard.

Données : JPL, https://ssd.jpl.nasa.gov/planets/approx_pos.html
Algorithme : L. Verlet, Phys. Rev. 159, 98 (1967).
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from systeme_solaire import (
    ELEMENTS,
    JOUR,
    UA,
    energie,
    position_vitesse,
    systeme,
    verlet,
)

# ---------- Paramètres ----------
annee = 365.25 * JOUR
duree = 200 * annee  # assez pour un tour de Neptune (165 ans)
pas = 1 * JOUR
tous_les = 2  # on garde une position tous les deux jours

# ---------- Calcul ----------
gm, r0, v0 = systeme(ELEMENTS, 0)
t, r, v = verlet(gm, r0, v0, duree, pas, tous_les)
soleil = r[:, :1]
relatives = (r - soleil)[:, 1:]  # positions des planètes par rapport au Soleil


def periode(positions):
    """Période moyenne (s), d'après l'angle total balayé dans l'écliptique."""
    angle = np.unwrap(np.arctan2(positions[:, 1], positions[:, 0]))
    tours = np.floor(abs(angle - angle[0]) / (2 * np.pi))
    fin = np.argmax(tours)  # premier instant du dernier tour complet
    return t[fin] / tours[fin]


print("Planète    période (ans)   T²/a³ (ans²/ua³)   écart à 10 ans (millions de km)")
dans_dix_ans = np.argmin(abs(t - 10 * annee))
for i, nom in enumerate(ELEMENTS):
    a = ELEMENTS[nom][0][0]
    tour = periode(relatives[:, i]) / annee
    attendue, _ = position_vitesse(nom, t[dans_dix_ans])
    ecart = np.linalg.norm(relatives[dans_dix_ans, i] - attendue) / 1e9
    print(f"{nom:<11}{tour:<16.3f}{tour**2 / a**3:<19.4f}{ecart:.2f}")

energies = np.array([energie(gm, a, b) for a, b in zip(r, v, strict=True)])
print(f"Énergie : variation relative {np.max(abs(energies / energies[0] - 1)):.0e}")

# ---------- Tracé ----------
fig, (gauche, droite) = plt.subplots(1, 2, figsize=(9.5, 5), layout="constrained")
for i, nom in enumerate(ELEMENTS):
    axe = gauche if i < 4 else droite
    un_tour = t < 1.05 * ELEMENTS[nom][0][0] ** 1.5 * annee
    x, y, _ = relatives[un_tour, i].T / UA
    (courbe,) = axe.plot(x, y, linewidth=1, label=nom)
    axe.plot(x[0], y[0], "o", color=courbe.get_color())
for axe in (gauche, droite):
    axe.plot(0, 0, "*", color="gold", markersize=12, markeredgecolor="black")
    axe.set(xlabel="x (ua)", ylabel="y (ua)", aspect="equal")
    axe.legend(loc="upper right", fontsize="small")
    axe.grid(alpha=0.3)
fig.savefig(Path(__file__).parent / "figures" / "planetes.png", dpi=150)
plt.show()
