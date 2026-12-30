"""Pendule pesant : la période dépend de l'amplitude, et l'amortissement la change.

L'inconnue est un angle, pas une position : simuler() résout toute équation
q'' = a(t, q, q'), quelle que soit la grandeur q.

Période et approximations : R. A. Nelson, M. G. Olsson, « The pendulum: rich physics
from a simple system », Am. J. Phys. 54, 112 (1986).
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.special import ellipk

from trajectoire import passage, simuler

# ---------- Paramètres ----------
g = 9.81  # pesanteur (m/s²)
longueur = 1.0  # longueur du fil (m)
tau = 10.0  # temps d'amortissement (s) : frottement en -theta'/tau
theta0 = np.radians(120)  # amplitude initiale (rad) du mouvement amorti

omega0 = np.sqrt(g / longueur)
periode0 = 2 * np.pi / omega0  # période des petites oscillations (s)


# ---------- Calcul ----------
def pendule(tau=np.inf):
    """Accélération angulaire ; tau infini : sans frottement."""

    def a(t, theta, dtheta):
        return -(omega0**2) * np.sin(theta) - dtheta / tau

    return a


def angle(t, theta, dtheta):
    return theta[0]


# Le pendule passe par la verticale, toujours dans le même sens
par_le_bas = passage(angle, sens=-1)


def periode(amplitude):
    """Période mesurée (s) entre deux passages par le bas, sans frottement."""
    mouvement = simuler(pendule(), [amplitude], [0], 5 * periode0, [par_le_bas])
    return np.diff(mouvement.t_evenements[0])[0]


def periode_exacte(amplitude):
    """Période exacte (s) ; ellipk attend le carré du module, sin²(amplitude / 2)."""
    return periode0 * 2 / np.pi * ellipk(np.sin(amplitude / 2) ** 2)


def periode_borda(amplitude):
    """Période approchée (s), au premier ordre non nul en amplitude."""
    return periode0 * (1 + amplitude**2 / 16)


print("amplitude (°)  mesurée (s)   exacte (s)     écart     Borda")
for degres in [5, 30, 60, 90, 150]:
    amplitude = np.radians(degres)
    mesuree, exacte = periode(amplitude), periode_exacte(amplitude)
    ecart, ecart_borda = mesuree / exacte - 1, periode_borda(amplitude) / exacte - 1
    print(
        f"{degres:<13}{mesuree:>13.6f}{exacte:>13.6f}{ecart:>10.0e}{ecart_borda:>10.0e}"
    )

# Sans frottement, l'énergie (par unité de m l²) doit rester constante
libre = simuler(pendule(), [theta0], [0], 100 * periode0)
energie = 0.5 * libre.v[0] ** 2 - omega0**2 * np.cos(libre.r[0])
variation = np.ptp(energie) / (2 * omega0**2)
print(f"\nÉnergie sur 100 périodes : variation relative {variation:.0e}")

# Petites oscillations amorties : solution connue du cours
petit = simuler(pendule(tau), [0.001], [0], 30, atol=1e-13)
omega = np.sqrt(omega0**2 - 1 / (4 * tau**2))
exact = np.exp(-petit.t / (2 * tau)) * (
    np.cos(omega * petit.t) + np.sin(omega * petit.t) / (2 * omega * tau)
)
ecart_petit = np.max(abs(petit.r[0] / 0.001 - exact))
print(f"Petites oscillations amorties : écart maximal {ecart_petit:.0e}")

amorti = simuler(pendule(tau), [theta0], [0], 40, [par_le_bas])
passages = amorti.t_evenements[0]

# ---------- Tracé ----------
fig, (haut, bas) = plt.subplots(2, 1, figsize=(7, 6.5), layout="constrained")
haut.plot(amorti.t, np.degrees(amorti.r[0]))
haut.plot(passages, np.zeros_like(passages), "k.", label="passages par le bas")
haut.set(xlabel="t (s)", ylabel="angle (°)", title="Mouvement amorti")
haut.legend()

amplitudes = np.radians(np.linspace(1, 170, 200))
mesures = np.radians(np.arange(10, 171, 20))
bas.plot(np.degrees(amplitudes), periode_exacte(amplitudes) / periode0, label="exacte")
bas.plot(
    np.degrees(amplitudes), periode_borda(amplitudes) / periode0, "--", label="Borda"
)
bas.plot(
    np.degrees(mesures),
    [periode(a) / periode0 for a in mesures],
    "ko",
    label="simulation",
)
bas.set(
    xlabel="amplitude (°)",
    ylabel="période / période à petit angle",
    title="Sans frottement",
)
bas.legend()
for axe in (haut, bas):
    axe.grid(alpha=0.3)

fig.savefig(Path(__file__).parent / "figures" / "pendule.png", dpi=150)
plt.show()
