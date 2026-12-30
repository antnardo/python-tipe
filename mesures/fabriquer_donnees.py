"""Fabrique les deux fichiers de données des exemples.

Ce sont des mesures simulées : une loi connue, plus un bruit gaussien. On sait donc
ce que l'ajustement doit retrouver. Avec de vraies mesures, ce fichier ne sert pas.
"""

from pathlib import Path

import numpy as np

dossier = Path(__file__).parent
hasard = np.random.default_rng(5)

# ---------- Décharge d'un condensateur ----------
tension0, tau = 5.0, 2.2  # tension initiale (V), constante de temps (s)
u_tension = 0.05  # incertitude-type du voltmètre (V)
t = np.arange(0, 8.1, 0.4)
tension = tension0 * np.exp(-t / tau) + hasard.normal(0, u_tension, len(t))
lignes = ["# Données SIMULÉES par fabriquer_donnees.py : U0 = 5 V, tau = 2,2 s"]
lignes += ["t,U"] + [f"{a:.2f},{b:.3f}" for a, b in zip(t, tension, strict=True)]
(dossier / "decharge.csv").write_text("\n".join(lignes) + "\n", encoding="utf-8")

# ---------- Chute filmée, comme sortie d'un tableur en français ----------
g, v_limite, t0 = 9.81, 1.5, 0.05  # m/s², m/s, début réel de la chute (s)
u_z = 0.005  # incertitude-type de pointage (m)
t = np.arange(2, 32) / 30  # une image tous les trentièmes de seconde
z = v_limite**2 / g * np.log(np.cosh(g * (t - t0) / v_limite))
z += hasard.normal(0, u_z, len(t))
lignes = ["# Données SIMULÉES par fabriquer_donnees.py : v = 1,5 m/s, t0 = 0,05 s"]
lignes += ["t;z"] + [f"{a:.4f};{b:.4f}" for a, b in zip(t, z, strict=True)]
lignes[2:] = [ligne.replace(".", ",") for ligne in lignes[2:]]
(dossier / "chute.csv").write_text("\n".join(lignes) + "\n", encoding="utf-8")
