"""Bille en chute, mesurée en TP : frottement linéaire ou quadratique ?

Les mesures sont réelles. Ni la bille, ni le fluide, ni l'incertitude n'ont été notés :
l'accélération au départ est donc un paramètre ajusté, et l'incertitude une hypothèse.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from mesures import ajuster, lire_csv, tracer

# ---------- Paramètres ----------
dossier = Path(__file__).parent
u_z = 0.0005  # incertitude-type supposée (m) : les hauteurs sont notées au mm près
depart = [0.67, 0.0, 7.0]  # vitesse limite (m/s), début (s), accélération (m/s²)


# ---------- Calcul ----------
def quadratique(t, v_limite, t0, a):
    """Hauteur de chute (m) avec un frottement en v² ; a : accélération au départ."""
    return v_limite**2 / a * np.log(np.cosh(a * (t - t0) / v_limite))


def lineaire(t, v_limite, t0, a):
    """Hauteur de chute (m) avec un frottement en v ; a : accélération au départ."""
    duree = v_limite / a
    return v_limite * (t - t0 - duree * (1 - np.exp(-(t - t0) / duree)))


mesures = lire_csv(dossier / "bille.csv")
t, z = mesures["t"], mesures["z"]
courbes, somme = {}, {}
modeles = {"frottement en v²": quadratique, "frottement en v": lineaire}
for nom, modele in modeles.items():
    resultat = ajuster(modele, t, z, u_z, depart)
    courbes[nom] = (modele, resultat)
    somme[nom] = np.sum(resultat.residus**2)
    # Écart-type des résidus, qui ne dépend pas de l'incertitude supposée
    ecart = 1000 * u_z * np.sqrt(resultat.chi2_reduit)
    signes = np.sign(resultat.residus)
    v, t0, a = resultat.parametres
    print(f"{nom:<16} v = {v:.3f} m/s, t0 = {1000 * t0:.0f} ms, a = {a:.1f} m/s²")
    print(
        f"{'':<16} résidus : {ecart:.2f} mm, {np.sum(signes[1:] != signes[:-1])}"
        f" changements de signe ; khi-deux réduit {resultat.chi2_reduit:.1f}"
    )
rapport = somme["frottement en v²"] / somme["frottement en v"]
print(f"Rapport des deux khi-deux : {rapport:.1f}")

# Avec a = 9,81 m/s² imposé, comme pour une bille lourde dans l'air
for nom, modele in modeles.items():
    impose = ajuster(
        lambda t, v, t0, f=modele: f(t, v, t0, 9.81), t, z, u_z, depart[:2]
    )
    ecart = 1000 * u_z * np.sqrt(impose.chi2_reduit)
    print(f"{nom:<16} a imposé à 9,81 m/s² : résidus de {ecart:.1f} mm")

# ---------- Tracé ----------
fig, (haut, bas) = tracer(t, z, u_z, courbes)
haut.set_ylabel("hauteur de chute (m)")
bas.set_ylabel("résidu / 0,5 mm")
bas.set_xlabel("t (s)")
fig.savefig(dossier / "figures" / "bille.png", dpi=150)
plt.show()
