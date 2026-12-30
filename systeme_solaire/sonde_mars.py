"""Envoyer une sonde vers Mars : le transfert de Hohmann, puis la fenêtre de tir.

Première partie : orbites circulaires dans un même plan, pour retrouver la formule.
Seconde partie : vraies positions des planètes. On cherche la date et l'impulsion qui
font passer la sonde au plus près de Mars.

Données : JPL, https://ssd.jpl.nasa.gov/planets/approx_pos.html
Orbites : J. A. Van Allen, Am. J. Phys. 71, 448 (2003), pour aller vers l'assistance
gravitationnelle.
"""

from datetime import datetime, timedelta
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import minimize

from systeme_solaire import (
    GM_SOLEIL,
    JOUR,
    UA,
    adaptatif,
    ajouter_sonde,
    date,
    position_vitesse,
    systeme,
)

# ---------- Paramètres ----------
debut = date(2026, 7, 1)  # début de la recherche
jours_de_recherche = 780  # une période synodique Terre-Mars
duree_max = 320  # durée de vol suivie (jours)
rayon_mars = 1.52371 * UA  # m, demi-grand axe


# ---------- Transfert idéal ----------
def impulsion_hohmann(r1, r2):
    """Supplément de vitesse (m/s) pour aller d'un cercle r1 jusqu'à r2."""
    return np.sqrt(GM_SOLEIL / r1) * (np.sqrt(2 * r2 / (r1 + r2)) - 1)


impulsion = impulsion_hohmann(UA, rayon_mars)
demi_periode = np.pi * np.sqrt(((UA + rayon_mars) / 2) ** 3 / GM_SOLEIL)
gm = np.array([GM_SOLEIL, 0])
r0 = np.array([[0, 0, 0], [UA, 0, 0]])
v0 = np.array([[0, 0, 0], [0, np.sqrt(GM_SOLEIL / UA) + impulsion, 0]])
r, _ = adaptatif(gm, r0, v0, [0, demi_periode])
print("Orbites circulaires")
print(f"  impulsion {impulsion:.0f} m/s, durée {demi_periode / JOUR:.0f} jours")
print(f"  distance atteinte {-r[-1, 1, 0] / UA:.6f} ua (Mars : {rayon_mars / UA:.6f})")


# ---------- Fenêtre de tir ----------
instants = np.arange(0, duree_max + 1) * JOUR


def vol(depart, impulsion):
    """Trajet de la sonde, attirée par le Soleil seul, et distance à Mars (m).

    Elle part de la position de la Terre, avec sa vitesse augmentée de l'impulsion.
    """
    position, vitesse = position_vitesse("Terre", depart)
    vitesse = vitesse * (1 + impulsion / np.linalg.norm(vitesse))
    v0 = np.array([[0, 0, 0], vitesse])
    r, _ = adaptatif(gm, np.array([[0, 0, 0], position]), v0, instants, 1e-8)
    mars = np.array([position_vitesse("Mars", depart + t)[0] for t in instants])
    return r[:, 1], mars, np.linalg.norm(r[:, 1] - mars, axis=1)


jours = np.arange(0, jours_de_recherche, 10)
minimums = [np.min(vol(debut + j * JOUR, impulsion)[2]) for j in jours]
meilleur = jours[np.argmin(minimums)]


def a_minimiser(reglage):
    """Distance minimale à Mars (millions de km), pour (jour, impulsion en km/s)."""
    return np.min(vol(debut + reglage[0] * JOUR, 1e3 * reglage[1])[2]) / 1e9


reglage = minimize(a_minimiser, [meilleur, impulsion / 1e3], method="Nelder-Mead")
jour, impulsion_reelle = reglage.x[0], 1e3 * reglage.x[1]
depart = debut + jour * JOUR
sonde, mars, distances = vol(depart, impulsion_reelle)
arrivee = np.argmin(distances)
calendrier = datetime(2000, 1, 1, 12) + timedelta(seconds=depart)
print("Vraies orbites, impulsion dans le sens du mouvement")
print(f"  départ le {calendrier:%d/%m/%Y}, impulsion {impulsion_reelle:.0f} m/s")
print(
    f"  passage après {arrivee} jours, à {distances[arrivee] / 1e9:.2f} millions de km"
)

# ---------- Effet des autres planètes ----------
# Sans la Terre : la sonde est supposée déjà sortie de son attraction
autres = ["Vénus", "Mars", "Jupiter", "Saturne"]
gm_complet, r_c, v_c = systeme(autres, depart)
position, vitesse = position_vitesse("Terre", depart)
vitesse = vitesse * (1 + impulsion_reelle / np.linalg.norm(vitesse))
complet = ajouter_sonde(gm_complet, r_c, v_c, r_c[0] + position, v_c[0] + vitesse)
r, _ = adaptatif(*complet, instants[: arrivee + 1])
ecart = np.linalg.norm(r[-1, -1] - r[-1, 0] - sonde[arrivee]) / 1e9
print(f"  les autres planètes la déplacent de {ecart:.2f} million de km")

# ---------- Tracé ----------
fig, (gauche, droite) = plt.subplots(1, 2, figsize=(9.5, 4.6), layout="constrained")
annee_mars = np.arange(0, 688, 4) * JOUR
for nom, couleur in [("Terre", "tab:blue"), ("Mars", "tab:red")]:
    orbite = [position_vitesse(nom, depart + t)[0] for t in annee_mars]
    x, y, _ = np.array(orbite).T / UA
    gauche.plot(x, y, color=couleur, linewidth=0.8, label=nom)
x, y, _ = sonde[: arrivee + 1].T / UA
gauche.plot(x, y, "k", label="sonde")
gauche.plot(x[0], y[0], "o", color="tab:blue")
gauche.plot(*mars[arrivee, :2] / UA, "o", color="tab:red")
gauche.plot(0, 0, "*", color="gold", markersize=12, markeredgecolor="black")
gauche.set(xlabel="x (ua)", ylabel="y (ua)", aspect="equal")
gauche.legend(loc="upper right", fontsize="small")

droite.semilogy(jours, np.array(minimums) / 1e9, ".-")
droite.set(xlabel="jour de départ, compté du 1er juillet 2026")
droite.set(ylabel="distance minimale à Mars (millions de km)")
for axe in (gauche, droite):
    axe.grid(alpha=0.3)
fig.savefig(Path(__file__).parent / "figures" / "sonde_mars.png", dpi=150)
plt.show()
