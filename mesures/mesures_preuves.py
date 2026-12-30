"""Vérifications de mesures.py : référence certifiée, tirages, formules.

Le jeu de données Misra1a vient du NIST (Statistical Reference Datasets,
https://www.itl.nist.gov/div898/strd/), qui en certifie les paramètres.
"""

import numpy as np

from mesures import ajuster, ecart_normalise, monte_carlo

PRESSION = (
    "77.6 114.9 141.1 190.8 239.9 289 332.8 378.4 434.8 477.3 536.8 593.1 689.1 760"
)
VOLUME = (
    "10.07 14.73 17.94 23.93 29.61 35.18 40.02 44.82 50.76 55.05 61.01 66.4 75.47 81.78"
)


def reference_nist():
    """Valeurs certifiées et calculées : b1, u(b1), b2, u(b2)."""

    def modele(x, b1, b2):
        return b1 * (1 - np.exp(-b2 * x))

    x, y = np.array(PRESSION.split(), float), np.array(VOLUME.split(), float)
    # Le NIST prend pour u(y) l'écart-type des résidus, qu'il certifie aussi
    resultat = ajuster(modele, x, y, 1.0187876330e-01, [250, 0.0005])
    certifie = [2.3894212918e02, 2.7070075241, 5.5015643181e-04, 7.2668688436e-06]
    (b1, b2), (u1, u2) = resultat.parametres, resultat.incertitudes
    return np.array(certifie), np.array([b1, u1, b2, u2])


def droite():
    """Pente d'une droite et son incertitude, face aux formules de la régression."""
    x = np.linspace(0, 10, 12)
    u_y = 0.1 + 0.02 * x
    y = 3 * x + 1 + np.random.default_rng(1).normal(0, u_y)
    poids = 1 / u_y**2
    centre = np.sum(poids * x) / np.sum(poids)
    somme = np.sum(poids * (x - centre) ** 2)
    attendu = [np.sum(poids * (x - centre) * y) / somme, 1 / np.sqrt(somme)]
    resultat = ajuster(lambda x, a, b: a * x + b, x, y, u_y, [1, 0])
    return np.array(attendu), np.array(
        [resultat.parametres[0], resultat.incertitudes[0]]
    )


def tirages(nombre=2000):
    """Ajuste des mesures refaites `nombre` fois, dont on connaît le paramètre."""

    def modele(t, a, tau):
        return a * np.exp(-t / tau)

    hasard, t, u, tau = np.random.default_rng(3), np.linspace(0, 5, 20), 0.05, 1.5
    exact = modele(t, 2, tau)
    essais = [
        ajuster(modele, t, exact + hasard.normal(0, u, 20), u, [1, 1])
        for _ in range(nombre)
    ]
    valeurs = np.array([essai.parametres[1] for essai in essais])
    annoncees = np.array([essai.incertitudes[1] for essai in essais])
    dedans = np.mean(ecart_normalise(valeurs, annoncees, tau) < 1)
    chi2 = np.mean([essai.chi2_reduit for essai in essais])
    return np.std(valeurs), np.mean(annoncees), dedans, chi2


def incertitudes_en_x(nombre=1000):
    """Droite de pente 2, mesurée avec des incertitudes sur x et sur y.

    Renvoie la dispersion des pentes, l'incertitude annoncée et le khi-deux moyen, en
    tenant compte de u(x), puis le khi-deux moyen si on l'oublie.
    """

    def modele(x, a, b):
        return a * x + b

    hasard, x, u_x, u_y = np.random.default_rng(4), np.linspace(0, 10, 15), 0.2, 0.3
    pentes, annoncees, chi2, chi2_sans = [], [], [], []
    for _ in range(nombre):
        x_lu = x + hasard.normal(0, u_x, 15)
        y_lu = modele(x, 2, 1) + hasard.normal(0, u_y, 15)
        essai = ajuster(modele, x_lu, y_lu, u_y, [1, 0], u_x)
        pentes.append(essai.parametres[0])
        annoncees.append(essai.incertitudes[0])
        chi2.append(essai.chi2_reduit)
        chi2_sans.append(ajuster(modele, x_lu, y_lu, u_y, [1, 0]).chi2_reduit)
    return np.std(pentes), np.mean(annoncees), np.mean(chi2), np.mean(chi2_sans)


def produit():
    """Incertitude relative d'un quotient : somme quadratique des deux autres."""
    attendu = 2.2 / 1e4 * np.hypot(0.02 / 2.2, 100 / 1e4)
    _, obtenu = monte_carlo(lambda tau, r: tau / r, [2.2, 1e4], [0.02, 100], 200_000)
    return attendu, obtenu


if __name__ == "__main__":
    print("Référence du NIST : b1, u(b1), b2, u(b2)")
    for attendu, obtenu in zip(*reference_nist(), strict=True):
        print(f"  {attendu:.6e}  {obtenu:.6e}  écart {abs(obtenu / attendu - 1):.0e}")
        assert abs(obtenu / attendu - 1) < 1e-4

    print("Droite : pente, u(pente)")
    for attendu, obtenu in zip(*droite(), strict=True):
        print(f"  {attendu:.6f}  {obtenu:.6f}  écart {abs(obtenu / attendu - 1):.0e}")
        assert abs(obtenu / attendu - 1) < 1e-5

    dispersion, annoncee, dedans, chi2 = tirages()
    print("2000 séries de mesures simulées, paramètre tau = 1,5 s")
    print(f"  dispersion des résultats   {dispersion:.4f} s")
    print(f"  incertitude annoncée       {annoncee:.4f} s")
    print(f"  vraie valeur à moins de u  {100 * dedans:.0f} % (attendu : 68 %)")
    print(f"  khi-deux réduit moyen      {chi2:.3f} (attendu : 1)")
    assert abs(dispersion / annoncee - 1) < 0.05
    assert abs(dedans - 0.683) < 0.04

    dispersion, annoncee, chi2, chi2_sans = incertitudes_en_x()
    print("Incertitudes sur x et y : 1000 droites simulées")
    print(f"  dispersion des pentes {dispersion:.4f}, annoncée {annoncee:.4f}")
    print(f"  khi-deux réduit moyen {chi2:.2f}, et {chi2_sans:.2f} si l'on oublie u(x)")
    assert abs(dispersion / annoncee - 1) < 0.08 and abs(chi2 - 1) < 0.05

    attendu, obtenu = produit()
    print(f"Quotient : formule {attendu:.3e}, tirages {obtenu:.3e}")
    assert abs(obtenu / attendu - 1) < 0.02
