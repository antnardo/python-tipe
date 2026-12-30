"""Ajuster un modèle à des mesures, avec leurs incertitudes.

On cherche les paramètres qui minimisent la somme des carrés des résidus normalisés
(y - modele(x)) / u(y), puis on juge le modèle par ces résidus.

Les exemples sont dans decharge.py et vitesse_limite.py, les vérifications dans
mesures_preuves.py.

Algorithme : Levenberg-Marquardt, par scipy.
    K. Levenberg, Quart. Appl. Math. 2, 164 (1944)
    D. W. Marquardt, J. SIAM 11, 431 (1963)
Incertitudes sur x : J. Orear, Am. J. Phys. 50, 912 (1982), variance effective.
Propagation des incertitudes par tirages : JCGM 101:2008 (BIPM).
"""

from pathlib import Path
from typing import NamedTuple

import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import curve_fit


class Ajustement(NamedTuple):
    """Résultat d'un ajustement."""

    parametres: np.ndarray
    incertitudes: np.ndarray  # incertitudes-types des paramètres
    covariance: np.ndarray
    residus: np.ndarray  # résidus normalisés, sans unité
    chi2_reduit: float  # voisin de 1 si modèle et incertitudes conviennent


# ---------- Lecture ----------


def lire_csv(fichier, separateur=","):
    """Colonnes d'un fichier CSV, dans un dictionnaire {titre: tableau}.

    La première ligne donne les titres ; les lignes qui commencent par # sont des
    commentaires. Pour un tableur en français, separateur=";" : les virgules sont
    alors décimales.
    """
    lignes = Path(fichier).read_text(encoding="utf-8-sig").splitlines()
    lignes = [ligne for ligne in lignes if ligne.strip() and ligne[0] != "#"]
    titres = [titre.strip() for titre in lignes[0].split(separateur)]
    if separateur == ";":
        lignes = [ligne.replace(",", ".") for ligne in lignes]
    valeurs = np.loadtxt(lignes[1:], delimiter=separateur, ndmin=2)
    return dict(zip(titres, valeurs.T, strict=True))


# ---------- Ajustement ----------


def ajuster(modele, x, y, u_y, depart, u_x=0):
    """Ajuste modele(x, a, b, ...) aux mesures y, d'incertitude-type u_y.

    u_y, u_x : un nombre, ou un tableau de même taille que y.
    depart : valeurs approchées des paramètres, à estimer sur la courbe.
    """
    x, y, parametres = np.asarray(x, float), np.asarray(y, float), depart
    u_x, u_y = np.broadcast_to(u_x, y.shape), np.broadcast_to(u_y, y.shape)
    pas = 1e-6 * np.ptp(x)
    # Une incertitude sur x compte comme pente * u_x sur y. La pente dépend des
    # paramètres : on refait donc l'ajustement jusqu'à ce qu'ils ne bougent plus.
    for _ in range(20):
        pente = modele(x + pas, *parametres) - modele(x - pas, *parametres)
        u = np.hypot(u_y, pente / (2 * pas) * u_x)
        precedents = parametres
        # absolute_sigma : u est une vraie incertitude, pas un simple poids relatif
        parametres, covariance = curve_fit(
            modele, x, y, p0=precedents, sigma=u, absolute_sigma=True
        )
        if not np.any(u_x) or np.allclose(parametres, precedents, rtol=1e-6, atol=0):
            break
    residus = (y - modele(x, *parametres)) / u
    chi2_reduit = np.sum(residus**2) / (len(y) - len(parametres))
    incertitudes = np.sqrt(np.diag(covariance))
    return Ajustement(parametres, incertitudes, covariance, residus, chi2_reduit)


# ---------- Incertitudes ----------


def monte_carlo(fonction, valeurs, incertitudes, tirages=10_000, graine=0):
    """Moyenne et incertitude-type de fonction(a, b, ...), par tirages au sort.

    Les grandeurs a, b... sont supposées indépendantes et gaussiennes ; la fonction
    doit accepter des tableaux.
    """
    hasard = np.random.default_rng(graine)
    tirees = [
        hasard.normal(valeur, incertitude, tirages)
        for valeur, incertitude in zip(valeurs, incertitudes, strict=True)
    ]
    resultats = fonction(*tirees)
    return np.mean(resultats), np.std(resultats, ddof=1)


def ecart_normalise(a, u_a, b, u_b=0):
    """Écart normalisé entre deux valeurs : compatibles s'il ne dépasse pas 2."""
    return abs(a - b) / np.hypot(u_a, u_b)


# ---------- Tracé ----------


def tracer(x, y, u_y, courbes):
    """Mesures et modèles en haut, résidus normalisés en bas ; renvoie fig, axes.

    courbes : dictionnaire {nom: (modele, ajustement)}.
    """
    fig, axes = plt.subplots(
        2,
        1,
        figsize=(7, 6),
        sharex=True,
        height_ratios=[2, 1],
        layout="constrained",
    )
    haut, bas = axes
    haut.errorbar(x, y, u_y, fmt="k.", capsize=2, label="mesures")
    fin = np.linspace(np.min(x), np.max(x), 300)
    for nom, (modele, ajustement) in courbes.items():
        haut.plot(fin, modele(fin, *ajustement.parametres), label=nom)
        bas.plot(x, ajustement.residus, "o", markersize=4)
    bas.axhspan(-2, 2, color="gray", alpha=0.2)
    bas.axhline(0, color="black", linewidth=0.8)
    bas.set_ylabel("résidu / u(y)")
    haut.legend()
    for axe in axes:
        axe.grid(alpha=0.3)
    return fig, axes
