"""Paquet de vagues : vitesse de phase, vitesse de groupe, étalement.

En eau profonde, les longues vagues vont plus vite que les courtes. Un paquet
avance donc deux fois moins vite que ses crêtes, et s'étale. Pour les rides, la
tension superficielle inverse le classement.

Relation de dispersion : H. Lamb, Hydrodynamics, 6e éd., Cambridge, 1932.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from ondes import centre_largeur, paquet

# ---------- Paramètres ----------
g = 9.81  # m/s²
tension = 0.073  # tension superficielle de l'eau à 20 °C (N/m)
rho = 1000  # kg/m³


# ---------- Calcul ----------
def pulsation(k):
    """omega(k) en eau profonde ; impaire, car l'onde va vers les x croissants."""
    q = abs(k)
    return np.sign(k) * np.sqrt(g * q + tension / rho * q**3)


def vitesses(k, h=1e-4):
    """Vitesses de phase et de groupe (m/s), la seconde par dérivation."""
    return pulsation(k) / k, (pulsation(k + h) - pulsation(k - h)) / (2 * h)


def avancer(longueur_onde, longueurs_dans_le_paquet, instants):
    """Paquet gaussien de longueur d'onde donnée (m)."""
    k0, largeur = 2 * np.pi / longueur_onde, longueurs_dans_le_paquet * longueur_onde
    x = np.linspace(-45 * largeur, 45 * largeur, 4096, endpoint=False)
    onde0 = np.exp(-(x**2) / (4 * largeur**2) + 1j * k0 * x)
    return x, paquet(onde0, x[1] - x[0], pulsation, instants)


print("longueur d'onde   v phase   v groupe   v du paquet calculé (m/s)")
for longueur_onde in [10, 1, 0.017, 0.005]:
    k0 = 2 * np.pi / longueur_onde
    phase, groupe = vitesses(k0)
    duree = 20 * longueur_onde / groupe
    x, onde = avancer(longueur_onde, 5, [0, duree])
    centres, _ = centre_largeur(onde, x)
    mesuree = (centres[1] - centres[0]) / duree
    print(f"{longueur_onde:<18}{phase:<10.3f}{groupe:<11.3f}{mesuree:.3f}")

# ---------- Tracé ----------
instants = np.array([0, 20, 40, 60])
x, onde = avancer(10, 0.8, instants)
_, largeurs = centre_largeur(onde, x)
print("Vagues de 10 m : largeur du paquet (m)", largeurs.round(1))
phase, groupe = vitesses(2 * np.pi / 10)
fig, axes = plt.subplots(
    len(instants), 1, figsize=(8, 6), sharex=True, layout="constrained"
)
for axe, t, forme in zip(axes, instants, onde, strict=True):
    axe.plot(x, forme.real, linewidth=0.8)
    axe.plot(x, abs(forme), "k", linewidth=0.8)
    axe.axvline(groupe * t, color="tab:red", linestyle="--", label="vitesse de groupe")
    axe.axvline(phase * t, color="tab:green", linestyle=":", label="vitesse de phase")
    axe.set(ylabel=f"t = {t} s", xlim=(-50, 280), ylim=(-1.1, 1.1))
axes[0].legend(loc="upper right", fontsize="small")
axes[-1].set_xlabel("x (m)")
fig.savefig(Path(__file__).parent / "figures" / "vagues.png", dpi=150)
plt.show()
