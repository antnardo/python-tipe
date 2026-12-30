"""Vérifications de laplace.py sur des cas à solution connue."""

import numpy as np

from laplace import EPSILON_0, charge, direct, jacobi, sor


def cube(n, dimensions=2):
    """Boîte de côté 1 à la masse, sauf une face à sin(pi y)... ; solution exacte."""
    x = np.linspace(0, 1, n + 1)
    coordonnees = np.meshgrid(*[x] * dimensions, indexing="ij")
    k = np.pi * np.sqrt(dimensions - 1)
    exact = np.sinh(k * coordonnees[0]) / np.sinh(k)
    for y in coordonnees[1:]:
        exact = exact * np.sin(np.pi * y)
    impose = np.zeros_like(exact, bool)
    for y in coordonnees:
        impose |= (y == 0) | (y == 1)
    return np.where(impose, exact, 0), impose, exact


def erreur(n, dimensions=2):
    """Erreur maximale de la méthode directe, avec n intervalles par côté."""
    v, impose, exact = cube(n, dimensions)
    return np.max(abs(direct(v, impose) - exact))


def demi_boite():
    """La même boîte coupée par son plan de symétrie : bord laissé libre."""
    v, impose, exact = cube(40)
    moitie = direct(v[:, :21], impose[:, :21])
    return np.max(abs(moitie - direct(v, impose)[:, :21]))


def electrode(n=60):
    """Barre carrée à 1 V dans une boîte à la masse."""
    v, impose = np.zeros((n + 1, n + 1)), np.zeros((n + 1, n + 1), bool)
    impose[[0, -1]] = impose[:, [0, -1]] = True
    v[25:36, 25:36] = 1
    impose[25:36, 25:36] = True
    return v, impose


def charges():
    """Charge vue à travers quatre contours de plus en plus larges (pC/m)."""
    v = direct(*electrode())
    resultat = []
    for marge in [0, 5, 10, 15]:
        region = np.zeros_like(v, bool)
        region[25 - marge : 36 + marge, 25 - marge : 36 + marge] = True
        resultat.append(1e12 * charge(v, region, 1))
    return resultat


def poisson():
    """Charge uniforme entre deux plans à la masse : V = s x (1 - x) / 2."""
    v, impose = np.zeros((21, 5)), np.zeros((21, 5), bool)
    impose[[0, -1]] = True
    return 1.0, direct(v, impose, source=8, dx=1 / 20)[10, 2]


if __name__ == "__main__":
    print("Boîte à solution connue : erreur, le nombre d'intervalles doublant")
    for dimensions, tailles in [(2, [20, 40, 80]), (3, [6, 12, 24])]:
        erreurs = [erreur(n, dimensions) for n in tailles]
        texte = ", ".join(
            f"n = {n} : {e:.1e}" for n, e in zip(tailles, erreurs, strict=True)
        )
        print(f"  {dimensions}D  {texte}   divisée par {erreurs[1] / erreurs[2]:.1f}")
        assert 3.5 < erreurs[1] / erreurs[2] < 4.5

    print("Les trois méthodes, n = 80 : itérations, écart à la méthode directe")
    v, impose, exact = cube(80)
    reference = direct(v, impose)
    for methode in (jacobi, sor):
        potentiel, iterations = methode(v, impose, 1e-10)
        ecart = np.max(abs(potentiel - reference))
        print(f"  {methode.__name__:<8}{iterations:>6}   {ecart:.0e}")
        assert ecart < 1e-6

    print("Le piège : arrêter Jacobi quand deux itérations sont proches")
    for precision in [1e-4, 1e-6, 1e-8]:
        potentiel, iterations = jacobi(v, impose, precision)
        faux = np.max(abs(potentiel - exact))
        print(f"  écart entre itérations {precision:.0e} : erreur {faux:.1e}")

    print(f"Plan de symétrie : écart à la boîte entière {demi_boite():.0e}")
    print("Charge à travers quatre contours : ", end="")
    valeurs = charges()
    print(", ".join(f"{q:.6f}" for q in valeurs), "pC/m")
    assert np.ptp(valeurs) < 1e-9 * EPSILON_0 * 1e24

    attendu, obtenu = poisson()
    print(f"Charge d'espace uniforme : attendu {attendu:.6f}, obtenu {obtenu:.6f}")
    assert abs(obtenu - attendu) < 1e-9
