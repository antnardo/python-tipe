"""Corde pincée : forme au cours du temps et harmoniques du son.

On pince une corde de guitare en deux endroits différents, et l'on compare les
harmoniques obtenues à la série de Fourier.

Algorithme : R. Courant, K. Friedrichs, H. Lewy, Math. Ann. 100, 32 (1928).
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from ondes import corde

# ---------- Paramètres ----------
longueur = 0.65  # m, ordre de grandeur pour une guitare
frequence = 110  # Hz, fondamental choisi (la, 5e corde)
hauteur = 2e-3  # écart au point pincé (m)
intervalles = 200
celerite = 2 * longueur * frequence  # m/s


# ---------- Calcul ----------
def pincer(fraction):
    """Corde lâchée sans vitesse, pincée à une fraction de sa longueur."""
    x = np.linspace(0, longueur, intervalles + 1)
    pince = fraction * longueur
    y0 = hauteur * np.minimum(x / pince, (longueur - x) / (longueur - pince))
    t, y = corde(y0, 0 * x, x[1], celerite, 1 / frequence)
    return x, t, y


def harmoniques(x, y, nombre):
    """Amplitudes des modes propres de la corde, par projection sur chacun."""
    rangs = np.arange(1, nombre + 1)
    modes = np.sin(np.pi * rangs[:, None] * x / longueur)
    return rangs, abs(modes @ y) * 2 * x[1] / longueur


print("Amplitudes des harmoniques (mm) : calculée après une période, attendue")
resultats = {}
for fraction in [1 / 2, 1 / 5]:
    x, t, y = pincer(fraction)
    rangs, amplitudes = harmoniques(x, y[-1], 10)
    attendues = 2 * hauteur * abs(np.sin(np.pi * rangs * fraction))
    attendues /= np.pi**2 * rangs**2 * fraction * (1 - fraction)
    resultats[fraction] = (x, t, y, rangs, amplitudes)
    print(f"pincée à {fraction:.1f} L")
    for n in range(5):
        print(f"  {rangs[n]}  {1e3 * amplitudes[n]:.4f}  {1e3 * attendues[n]:.4f}")

# ---------- Tracé ----------
fig, (gauche, droite) = plt.subplots(1, 2, figsize=(9.5, 4), layout="constrained")
x, t, y, _, _ = resultats[1 / 5]
for part in [0, 0.125, 0.25, 0.375, 0.5]:
    n = round(part * (len(t) - 1))
    gauche.plot(100 * x, 1e3 * y[n], label=f"{1e3 * t[n]:.1f} ms")
gauche.set(xlabel="x (cm)", ylabel="y (mm)", title="Corde pincée au cinquième")
gauche.legend(fontsize="small")
for decalage, (fraction, (_, _, _, rangs, amplitudes)) in enumerate(resultats.items()):
    droite.bar(
        rangs + 0.4 * decalage - 0.2,
        amplitudes / amplitudes[0],
        width=0.4,
        label=f"pincée à {fraction:.1f} L",
    )
droite.set(xlabel="rang de l'harmonique", ylabel="amplitude relative", xticks=rangs)
droite.legend()
for axe in (gauche, droite):
    axe.grid(alpha=0.3)
fig.savefig(Path(__file__).parent / "figures" / "corde_pincee.png", dpi=150)
plt.show()
