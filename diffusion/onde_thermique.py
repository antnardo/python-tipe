"""Température du sol au fil de l'année : une onde amortie et retardée.

La surface suit la saison. En profondeur, l'oscillation est plus faible et en retard.
On mesure les deux effets, et on les compare à la solution analytique.

Schéma : J. Crank, P. Nicolson, Proc. Camb. Phil. Soc. 43, 50 (1947).
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from diffusion import ISOLE, evoluer, valeur

# ---------- Paramètres ----------
jour = 86400  # s
annee = 365.25 * jour
d = 5e-7  # diffusivité du sol (m²/s) : ordre de grandeur, dépend de l'humidité
moyenne, amplitude = 12, 10  # température de surface (°C), choisies
profondeur = 20  # m : assez pour que l'onde y soit éteinte
intervalles = 200
annees = 6  # les premières effacent la condition initiale

omega = 2 * np.pi / annee
delta = np.sqrt(2 * d / omega)  # profondeur de pénétration (m)


# ---------- Calcul ----------
def surface(t):
    return moyenne + amplitude * np.cos(omega * t)


x = np.linspace(0, profondeur, intervalles + 1)
depart = np.full(len(x), moyenne, float)
instants = np.linspace((annees - 1) * annee, annees * annee, 366)  # la dernière année
profils = evoluer(depart, x[1], d, instants, jour, valeur(surface), ISOLE)

print(f"Profondeur de pénétration : {delta:.2f} m")
print("x (m)   amplitude (°C)   attendue   retard (jours)   attendu")
for profondeur_lue in [1, 2, 4, 6]:
    i = round(profondeur_lue / x[1])
    attendue = amplitude * np.exp(-x[i] / delta)
    # Amplitude et phase, par projection sur cos et sin pendant une année entière
    onde = np.exp(1j * omega * instants[:-1])
    projection = 2 * np.mean(profils[:-1, i] * onde)
    retard = np.angle(projection) / omega / jour
    print(
        f"{x[i]:<8.0f}{abs(projection):<17.3f}{attendue:<11.3f}"
        f"{retard:<17.1f}{x[i] / delta / omega / jour:.1f}"
    )

# ---------- Tracé ----------
fig, (gauche, droite) = plt.subplots(1, 2, figsize=(9, 4.5), layout="constrained")
for profondeur_lue in [0, 1, 2, 4]:
    i = round(profondeur_lue / x[1])
    temps = (instants - instants[0]) / jour
    gauche.plot(temps, profils[:, i], label=f"{profondeur_lue} m")
gauche.set(xlabel="jours depuis le maximum en surface", ylabel="température (°C)")
gauche.legend(title="profondeur")

for i in range(0, 366, 30):
    droite.plot(profils[i], x, "tab:blue", alpha=0.4)
enveloppe = amplitude * np.exp(-x / delta)
droite.plot(moyenne + enveloppe, x, "k--", label="enveloppe attendue")
droite.plot(moyenne - enveloppe, x, "k--")
droite.set(xlabel="température (°C)", ylabel="profondeur (m)", ylim=(10, 0))
droite.set_title("Un profil par mois")
droite.legend(loc="lower right")
for axe in (gauche, droite):
    axe.grid(alpha=0.3)
fig.savefig(Path(__file__).parent / "figures" / "onde_thermique.png", dpi=150)
plt.show()
