"""Vérifications de diffusion.py et diffusion2d.py sur des cas à solution connue."""

import numpy as np

from diffusion import ISOLE, derivee, energie, evoluer, flux, valeur
from diffusion2d import evoluer2d, laplacien

NUL = valeur(lambda t: 0)


def erreur_mode(n, theta, dt):
    """Écart à sin(pi x) exp(-pi² t), à t = 0,1, sur n intervalles, avec D = 1."""
    x = np.linspace(0, 1, n + 1)
    (profil,) = evoluer(np.sin(np.pi * x), 1 / n, 1, [0.1], dt, NUL, NUL, theta=theta)
    return np.max(abs(profil - np.sin(np.pi * x) * np.exp(-(np.pi**2) * 0.1)))


def amplification(r, pas=1500):
    """Plus grande valeur après 1500 pas explicites, en partant de 1 et d'un bruit."""
    x = np.linspace(0, 1, 41)
    temp = np.sin(np.pi * x) + 1e-6 * np.random.default_rng(0).normal(size=41)
    temp[[0, -1]] = 0
    for _ in range(pas):
        temp += r * derivee(temp, 0, 1, 1, NUL, NUL)
    return np.max(abs(temp))


def barre_isolee():
    """Variation relative de l'énergie d'une barre isolée, avec deux écritures."""
    x = np.linspace(0, 1, 41)
    depart = np.exp(-(((x - 0.3) / 0.1) ** 2))
    (bilan,) = evoluer(depart, x[1], 1, [1], 0.4 * x[1] ** 2, theta=0)
    recopie = depart.copy()
    for _ in range(4000):
        recopie[1:-1] += 0.4 * (recopie[2:] - 2 * recopie[1:-1] + recopie[:-2])
        recopie[0], recopie[-1] = recopie[1], recopie[-2]
    e0 = energie(depart, x[1])
    return energie(bilan, x[1]) / e0 - 1, energie(recopie, x[1]) / e0 - 1


def flux_impose():
    """Énergie reçue par une barre isolée à droite, chauffée à gauche : q t / lambda."""
    chauffage = flux(lambda t: 50, 2)
    (profil,) = evoluer(np.zeros(41), 0.025, 1, [0.3], 0.01, chauffage, ISOLE)
    return 50 / 2 * 0.3, energie(profil, 0.025)


def source_uniforme():
    """Régime permanent d'une barre chauffée dans sa masse : x (1 - x) s / 2."""
    x = np.linspace(0, 1, 21)
    (profil,) = evoluer(0 * x, x[1], 1, [5], 0.01, NUL, NUL, source=lambda t: 8)
    return 1.0, profil[10]


def etalement_2d():
    """Variance d'une tache en 2D : elle augmente de 2 D t dans chaque direction."""
    x = np.arange(-60, 61) * 0.05
    carre = x[:, None] ** 2 + x**2
    apres = evoluer2d(np.exp(-carre / 0.18), 0.05, 1, 0.2)
    variance = np.sum(apres * x**2) / np.sum(apres)
    return 0.09 + 2 * 0.2, variance


def erreur_mode_2d(n):
    """Écart au mode sin(pi x) sin(pi y) dans un carré, à t = 0,05."""
    sinus = np.sin(np.pi * np.linspace(0, 1, n + 1))
    mode, masque = np.outer(sinus, sinus), np.zeros((n + 1, n + 1), bool)
    masque[[0, -1]] = masque[:, [0, -1]] = True
    mode[masque] = 0
    calcul = evoluer2d(mode, 1 / n, 1, 0.05, masque)
    return np.max(abs(calcul - mode * np.exp(-2 * np.pi**2 * 0.05)))


def amplification_2d(r, pas=1500):
    """Le même test de stabilité, dans un carré au bord maintenu à zéro."""
    temp = 1e-6 * np.random.default_rng(0).normal(size=(41, 41))
    for _ in range(pas):
        temp[[0, -1]] = temp[:, [0, -1]] = 0
        temp += r * laplacien(temp, 1)
    return np.max(abs(temp))


if __name__ == "__main__":
    print("Mode propre : erreur maximale, le nombre d'intervalles doublant")
    schemas = {
        "explicite, r = 0,4": (0, lambda n: 0.4 / n**2),
        "Crank-Nicolson, dt = dx/10": (0.5, lambda n: 0.1 / n),
        "implicite, dt = dx/10": (1, lambda n: 0.1 / n),
    }
    for nom, (theta, dt) in schemas.items():
        erreurs = [erreur_mode(n, theta, dt(n)) for n in [20, 40, 80]]
        print(f"  {nom:<28}" + "".join(f"{e:>10.1e}" for e in erreurs), end="")
        print(f"   divisée par {erreurs[1] / erreurs[2]:.1f}")
    erreurs = [erreur_mode_2d(n) for n in [20, 40]]
    print(f"  {'explicite en 2D':<28}{erreurs[0]:>10.1e}{erreurs[1]:>10.1e}", end="")
    print(f"             divisée par {erreurs[0] / erreurs[1]:.1f}")
    assert 3.5 < erreurs[0] / erreurs[1] < 4.5

    print("Stabilité : maximum après 1500 pas")
    print(
        "  1D " + ", ".join(f"r = {r} : {amplification(r):.0e}" for r in [0.49, 0.51])
    )
    textes = [f"r = {r} : {amplification_2d(r):.0e}" for r in [0.24, 0.26]]
    print("  2D " + ", ".join(textes))

    bilan, recopie = barre_isolee()
    print("Barre isolée : variation relative de l'énergie")
    print(f"  bilan de la demi-maille {bilan:.0e}, recopie du voisin {recopie:.1e}")
    assert abs(bilan) < 1e-10

    print("Autres cas : attendu, obtenu")
    cas = {
        "flux imposé (K.m)": flux_impose,
        "source uniforme (K)": source_uniforme,
        "étalement en 2D (m²)": etalement_2d,
    }
    for nom, preuve in cas.items():
        attendu, obtenu = preuve()
        print(f"  {nom:<22}{attendu:.6f}  {obtenu:.6f}")
        assert abs(obtenu / attendu - 1) < 1e-3
