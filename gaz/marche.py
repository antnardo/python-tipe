"""Marche aléatoire : du hasard d'un pas à l'équation de la diffusion.

Des marcheurs font des pas de même longueur, dans des directions tirées au sort. Leur
distance quadratique moyenne croît comme la racine du temps, et leur densité suit la
solution de l'équation de la diffusion. Ce fichier se suffit à lui-même.

    A. Einstein, Ann. Phys. 322, 549 (1905)
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

# ---------- Paramètres ----------
marcheurs = 20_000
nombre_pas = 400
pas = 1.0  # longueur d'un pas (m)
tau = 1.0  # durée d'un pas (s)
hasard = np.random.default_rng(1)

# ---------- Calcul ----------
angles = hasard.uniform(0, 2 * np.pi, (nombre_pas, marcheurs))
x = np.cumsum(pas * np.cos(angles), axis=0)  # x[k, i] : marcheur i, après k + 1 pas
y = np.cumsum(pas * np.sin(angles), axis=0)
carre_moyen = np.mean(x**2 + y**2, axis=1)
d = pas**2 / (4 * tau)  # coefficient de diffusion, à deux dimensions (m²/s)

incertitude = np.sqrt(1 / marcheurs)  # sur la moyenne de r², en relatif
print("nombre de pas   <r²> (m²)   attendu 4 D t")
for k in [1, 10, 100, 400]:
    print(f"{k:<16}{carre_moyen[k - 1]:<12.2f}{4 * d * k * tau:.2f}")
print(f"Incertitude-type relative attendue : {100 * incertitude:.1f} %")

t = nombre_pas * tau
r = np.hypot(x[-1], y[-1])
for facteur in [1, 2]:
    limite = facteur * np.sqrt(4 * d * t)
    attendu = 1 - np.exp(-(limite**2) / (4 * d * t))
    part = np.mean(r < limite)
    print(f"Part à moins de {limite:.0f} m : {part:.3f}, attendu {attendu:.3f}")

# ---------- Tracé ----------
fig, (gauche, milieu, droite) = plt.subplots(
    1, 3, figsize=(11, 3.8), layout="constrained"
)
for i in range(6):
    gauche.plot(np.append(0, x[:, i]), np.append(0, y[:, i]), linewidth=0.7)
gauche.set(xlabel="x (m)", ylabel="y (m)", aspect="equal", title="Six marcheurs")

instants = tau * np.arange(1, nombre_pas + 1)
milieu.plot(instants, carre_moyen, label="simulation")
milieu.plot(instants, 4 * d * instants, "k--", label="4 D t")
milieu.set(xlabel="t (s)", ylabel="<r²> (m²)", title="Étalement")
milieu.legend()

droite.hist(x[-1], bins=50, density=True, alpha=0.5, label="simulation")
fin = np.linspace(-60, 60, 200)
gaussienne = np.exp(-(fin**2) / (4 * d * t)) / np.sqrt(4 * np.pi * d * t)
droite.plot(fin, gaussienne, "k", label="diffusion")
droite.set(xlabel="x (m)", ylabel="densité (1/m)", title=f"Après {nombre_pas} pas")
droite.legend()
for axe in (gauche, milieu, droite):
    axe.grid(alpha=0.3)
fig.savefig(Path(__file__).parent / "figures" / "marche.png", dpi=150)
plt.show()
