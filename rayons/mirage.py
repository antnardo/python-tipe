"""Mirage sur une route chaude : des rayons courbés par un gradient de température.

L'air chaud, près du sol, a un indice plus faible. Un rayon qui descend en rasant la
route se redresse avant de la toucher : on voit le ciel dans la route.

Équation des rayons : A. Sharma, D. V. Kumar, A. K. Ghatak, Appl. Opt. 21, 984 (1982).
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq

from rayons import rayon_gradient

# ---------- Paramètres ----------
refraction = 2.72e-4  # n - 1 de l'air à 20 °C et 1 bar environ, lumière visible
temperature = 293  # température de l'air loin du sol (K)
surchauffe = 30  # écart de température au contact du sol (K), choisi
couche = 0.02  # épaisseur de la couche chaude (m), choisie
oeil = 1.5  # hauteur de l'œil (m)
pas_max = 1  # avance maximale (m), pour ne pas sauter la couche chaude


# ---------- Calcul ----------
def indice(x, y):
    """Indice de l'air ; n - 1 est proportionnel à la densité, donc à 1 / T."""
    locale = temperature + surchauffe * np.exp(-y / couche)
    return 1 + refraction * temperature / locale


def sol(x, y):
    return y


def plus_haut(x, y):
    return y - 1.2 * oeil


def rayon(angle):
    """Rayon qui part de l'œil, incliné de `angle` (rad) vers le sol."""
    (x, y), _ = rayon_gradient(
        indice,
        [0, oeil],
        [np.cos(angle), -np.sin(angle)],
        1000,
        [sol, plus_haut],
        pas_max=pas_max,
    )
    return x, y


# Dans des couches horizontales, n cos(angle) se conserve (Snell-Descartes)
limite = np.arccos(indice(0, 0) / indice(0, oeil))
print(f"Baisse d'indice au sol : {indice(0, oeil) - indice(0, 0):.2e}")
print(f"Angle limite attendu : {1e3 * limite:.3f} mrad")
print(f"La route semble mouillée au-delà de {oeil / np.tan(limite):.0f} m")

print("angle (mrad)   hauteur minimale (cm)   attendue")
for fraction in [0.5, 0.9, 0.99, 1.01]:
    angle = fraction * limite
    x, y = rayon(angle)
    if fraction < 1:
        # Le rayon rebrousse chemin là où l'indice vaut n(œil) cos(angle)
        cible = indice(0, oeil) * np.cos(angle)
        attendue = brentq(lambda h: indice(0, h) - cible, 0, oeil)  # noqa: B023
        print(f"{1e3 * angle:<15.3f}{100 * min(y):<24.3f}{100 * attendue:.3f}")
    else:
        print(f"{1e3 * angle:<15.3f}touche le sol à {x[-1]:.0f} m")

# ---------- Tracé ----------
fig, (haut, bas) = plt.subplots(2, 1, figsize=(8, 6), layout="constrained")
for fraction in [0.3, 0.5, 0.7, 0.85, 0.95, 1.05, 1.3]:
    x, y = rayon(fraction * limite)
    couleur = "tab:blue" if fraction < 1 else "tab:gray"
    for axe in (haut, bas):
        axe.plot(x, y, color=couleur, linewidth=1)
haut.set(ylabel="y (m)", xlim=(0, 600), ylim=(0, 1.8))
haut.set_title("Rayons reçus par l'œil : du ciel (bleu) ou de la route (gris)")
bas.set(xlabel="x (m)", ylabel="y (m)", xlim=(0, 600), ylim=(0, 0.1))
bas.set_title("Les dix derniers centimètres")
for axe in (haut, bas):
    axe.grid(alpha=0.3)
fig.savefig(Path(__file__).parent / "figures" / "mirage.png", dpi=150)
plt.show()
