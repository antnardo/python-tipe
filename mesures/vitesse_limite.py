"""Chute filmée d'un objet léger : frottement linéaire ou quadratique ?

Les deux modèles ont les mêmes paramètres. Les résidus les départagent.

Contexte : S. Witkov, K. Zengel, Chi-Squared Data Analysis and Model Testing for
Beginners, Oxford, 2019, chap. 6. Les données sont simulées.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from mesures import ajuster, lire_csv, tracer

# ---------- Paramètres ----------
dossier = Path(__file__).parent
g = 9.81  # pesanteur (m/s²)
u_z = 0.005  # incertitude-type de pointage (m)
depart = [1.5, 0.04]  # vitesse limite (m/s) : pente à la fin ; début de chute (s)


# ---------- Calcul ----------
def quadratique(t, v_limite, t0):
    """Hauteur de chute (m) avec un frottement en v²."""
    return v_limite**2 / g * np.log(np.cosh(g * (t - t0) / v_limite))


def lineaire(t, v_limite, t0):
    """Hauteur de chute (m) avec un frottement en v."""
    duree = v_limite / g
    return v_limite * (t - t0 - duree * (1 - np.exp(-(t - t0) / duree)))


mesures = lire_csv(dossier / "chute.csv", separateur=";")
t, z = mesures["t"], mesures["z"]
modeles = {"frottement en v²": quadratique, "frottement en v": lineaire}
courbes = {}
for nom, modele in modeles.items():
    resultat = ajuster(modele, t, z, u_z, depart)
    courbes[nom] = (modele, resultat)
    v, t0 = resultat.parametres
    u_v, u_t0 = resultat.incertitudes
    print(
        f"{nom:<18} v = {v:.3f} m/s (u = {u_v:.3f}), t0 = {t0:.3f} s (u = {u_t0:.3f})"
    )
    print(f"{'':<18} khi-deux réduit : {resultat.chi2_reduit:.2f}")

dispersion = np.sqrt(2 / (len(t) - 2))
print(f"Un bon modèle donne 1, à {dispersion:.2f} près")

# ---------- Tracé ----------
fig, (haut, bas) = tracer(t, z, u_z, courbes)
haut.set_ylabel("hauteur de chute (m)")
bas.set_xlabel("t (s)")
fig.savefig(dossier / "figures" / "vitesse_limite.png", dpi=150)
plt.show()
