"""Distribution des vitesses et pression d'un gaz de disques.

Tous les disques partent avec la même vitesse. Les chocs suffisent à établir la
distribution de Maxwell. La pression, mesurée sur les parois, suit la loi des gaz
parfaits, puis s'en écarte quand le gaz devient dense.

    J. C. Maxwell, Phil. Mag. 19, 19 (1860)
    D. Henderson, Mol. Phys. 30, 971 (1975) : pression des disques durs
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from gaz import placer, simuler, vitesses_egales

# ---------- Paramètres ----------
nombre = 100
cote = 1.0  # m
masse = 1.0  # kg
vitesse = 1.0  # vitesse de départ, commune à tous (m/s)
chocs = 10_000
masses = np.full(nombre, masse)
k_t = masse * vitesse**2 / 2  # deux degrés de liberté : m v² / 2 = k T


# ---------- Calcul ----------
def gaz(rayon, graine=0):
    v0 = vitesses_egales(nombre, vitesse, np.random.default_rng(graine))
    return simuler(placer(nombre, cote), v0, rayon, masses, cote, chocs)


def maxwell(v):
    """Densité de probabilité de la norme de la vitesse, à deux dimensions."""
    return masse * v / k_t * np.exp(-masse * v**2 / (2 * k_t))


def henderson(eta):
    """P S / (N k T) pour des disques qui occupent la fraction eta de la surface."""
    return (1 + eta**2 / 8) / (1 - eta) ** 2


histoire = gaz(rayon=0.01)
equilibre = histoire.v[len(histoire.v) // 5 :]  # sans le début
normes = np.linalg.norm(equilibre, axis=2).ravel()
print("Vitesses à l'équilibre : obtenu, attendu (Maxwell)")
print(
    f"  moyenne / quadratique  {normes.mean() / vitesse:.3f}   {np.sqrt(np.pi) / 2:.3f}"
)
print(f"  <v⁴> / <v²>²           {np.mean(normes**4) / vitesse**4:.3f}   2.000")

print("Pression : fraction occupée, P S / (N k T), formule de Henderson")
fractions, rapports = [], []
for rayon in [0.002, 0.005, 0.01, 0.015, 0.02]:
    # Les centres n'accèdent qu'à une boîte réduite d'un rayon de chaque côté
    accessible = cote - 2 * rayon
    fraction = nombre * np.pi * rayon**2 / accessible**2
    rapport = gaz(rayon).force * accessible / (nombre * k_t)
    fractions.append(fraction)
    rapports.append(rapport)
    print(f"  {fraction:.4f}   {rapport:.3f}   {henderson(fraction):.3f}")

# ---------- Tracé ----------
fig, (gauche, droite) = plt.subplots(1, 2, figsize=(9, 4.2), layout="constrained")
gauche.hist(normes, bins=40, density=True, alpha=0.5, label="simulation")
v = np.linspace(0, 3, 200)
gauche.plot(v, maxwell(v), "k", label="Maxwell, à 2D")
gauche.axvline(vitesse, color="tab:red", linestyle="--", label="au départ")
gauche.set(xlabel="vitesse (m/s)", ylabel="densité de probabilité (s/m)", xlim=(0, 3))
gauche.legend()

eta = np.linspace(0, 0.15, 100)
droite.plot(fractions, rapports, "o", label="simulation")
droite.plot(eta, henderson(eta), "k", label="Henderson")
droite.axhline(1, color="gray", linestyle="--", label="gaz parfait")
droite.set(xlabel="fraction de surface occupée", ylabel="P S / (N k T)")
droite.legend()
for axe in (gauche, droite):
    axe.grid(alpha=0.3)
fig.savefig(Path(__file__).parent / "figures" / "maxwell.png", dpi=150)
plt.show()
