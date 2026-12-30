"""Barre d'aluminium chauffée à un bout : du régime transitoire au profil linéaire.

La barre part à 20 °C. On porte un bout à 100 °C, l'autre reste à 20 °C. Le calcul
est comparé à la solution en série de Fourier.

Schéma : J. Crank, P. Nicolson, Proc. Camb. Phil. Soc. 43, 50 (1947).
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from diffusion import evoluer, valeur

# ---------- Paramètres ----------
longueur = 0.5  # m
conductivite = 237  # W/m/K, aluminium pur à 25 °C, valeur usuelle des tables
masse_volumique = 2700  # kg/m³
capacite = 897  # J/kg/K
froid, chaud = 20, 100  # °C

intervalles = 100
dt = 1.0  # s
instants = [10, 60, 300, 1200, 3600]  # s

# ---------- Calcul ----------
d = conductivite / (masse_volumique * capacite)
x = np.linspace(0, longueur, intervalles + 1)
depart = np.full(len(x), froid, float)
profils = evoluer(
    depart, x[1], d, instants, dt, valeur(lambda t: chaud), valeur(lambda t: froid)
)


def serie(x, t, termes=200):
    """Solution exacte : profil linéaire, moins une somme de modes amortis."""
    n = np.arange(1, termes + 1)[:, None]
    modes = np.sin(n * np.pi * x / longueur) / n
    amortis = modes * np.exp(-d * (n * np.pi / longueur) ** 2 * t)
    ecart = 1 - x / longueur - 2 / np.pi * np.sum(amortis, axis=0)
    return froid + (chaud - froid) * ecart


print(f"Diffusivité : {d:.2e} m²/s")
print(f"Temps caractéristique L²/D : {longueur**2 / d:.0f} s")
print("t (s)    milieu (°C)    écart maximal à la série (°C)")
for t, profil in zip(instants, profils, strict=True):
    ecart = np.max(abs(profil - serie(x, t)))
    print(f"{t:<9}{profil[intervalles // 2]:<15.2f}{ecart:.3f}")

# Flux de chaleur dans le régime permanent, face à la loi de Fourier
gradient = (profils[-1][0] - profils[-1][1]) / x[1]
print(f"Flux entrant : {conductivite * gradient:.0f} W/m²")
print(f"Régime permanent : {conductivite * (chaud - froid) / longueur:.0f} W/m²")

# ---------- Tracé ----------
fig, axe = plt.subplots(figsize=(7, 4.5), layout="constrained")
for t, profil in zip(instants, profils, strict=True):
    (courbe,) = axe.plot(100 * x, profil, label=f"{t} s")
    axe.plot(100 * x[::10], serie(x, t)[::10], "o", color=courbe.get_color())
axe.set(xlabel="x (cm)", ylabel="température (°C)")
axe.set_title("Calcul (traits) et série de Fourier (points)")
axe.legend(title="instant")
axe.grid(alpha=0.3)
fig.savefig(Path(__file__).parent / "figures" / "barre.png", dpi=150)
plt.show()
