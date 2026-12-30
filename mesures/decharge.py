"""Décharge d'un condensateur : constante de temps, puis capacité.

On compare l'ajustement direct de l'exponentielle à la droite tracée sur ln(U), et
l'on propage l'incertitude jusqu'à la capacité.

Méthode : JCGM 100:2008 et 101:2008 (BIPM). Les données sont simulées.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from mesures import ajuster, lire_csv, monte_carlo, tracer

# ---------- Paramètres ----------
dossier = Path(__file__).parent
u_tension = 0.05  # incertitude-type du voltmètre (V)
resistance, u_resistance = 10.0e3, 0.1e3  # résistance (ohm)
depart = [5, 2]  # lus sur la courbe : U(0), et t quand U a perdu 63 %


# ---------- Calcul ----------
def exponentielle(t, u0, tau):
    return u0 * np.exp(-t / tau)


mesures = lire_csv(dossier / "decharge.csv")
t, tension = mesures["t"], mesures["U"]
resultat = ajuster(exponentielle, t, tension, u_tension, depart)
(u0, tau), (u_u0, u_tau) = resultat.parametres, resultat.incertitudes
print(f"U0  = {u0:.3f} V, incertitude-type {u_u0:.3f} V")
print(f"tau = {tau:.3f} s, incertitude-type {u_tau:.3f} s")
print(f"khi-deux réduit : {resultat.chi2_reduit:.2f}")


def capacite(tau, resistance):
    return tau / resistance


c, u_c = monte_carlo(capacite, [tau, resistance], [u_tau, u_resistance])
print(f"C   = {1e6 * c:.1f} µF, incertitude-type {1e6 * u_c:.1f} µF")


# La méthode à éviter : une droite sur ln(U), tous les points comptant autant
positifs = tension > 0
pente, _ = np.polyfit(t[positifs], np.log(tension[positifs]), 1)
print(f"\nDroite sur ln(U), sans pondération : tau = {-1 / pente:.3f} s")


# La même droite, avec l'incertitude de ln(U), qui vaut u(U)/U
def droite(t, a, b):
    return a * t + b


u_log = u_tension / exponentielle(t, u0, tau)
log_mesure = np.log(tension[positifs])
pondere = ajuster(droite, t[positifs], log_mesure, u_log[positifs], [-0.5, 1.6])
u_pondere = pondere.incertitudes[0] / pondere.parametres[0] ** 2
print(
    f"Droite sur ln(U), avec pondération : tau = {-1 / pondere.parametres[0]:.3f} s,"
    f" incertitude-type {u_pondere:.3f} s"
)

# ---------- Tracé ----------
fig, (haut, bas) = tracer(
    t, tension, u_tension, {"exponentielle ajustée": (exponentielle, resultat)}
)
haut.set_ylabel("U (V)")
bas.set_xlabel("t (s)")
fig.savefig(dossier / "figures" / "decharge.png", dpi=150)
plt.show()
