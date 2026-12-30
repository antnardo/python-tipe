"""Vérifications de ondes.py sur des cas à solution connue."""

import numpy as np

from ondes import centre_largeur, corde, paquet


def mode(n, nombre_cfl):
    """Mode propre 3 d'une corde de longueur 1, suivi pendant une période."""
    x = np.linspace(0, 1, n + 1)
    y0 = np.sin(3 * np.pi * x)
    t, y = corde(y0, 0 * x, x[1], 1.0, 2 / 3, nombre_cfl)
    exact = np.cos(3 * np.pi * t)[:, None] * y0
    return np.max(abs(y - exact))


def vitesse_initiale(n):
    """Corde plate, frappée : y = sin(pi x) sin(pi t) / pi."""
    x = np.linspace(0, 1, n + 1)
    t, y = corde(0 * x, np.sin(np.pi * x), x[1], 1.0, 1.5, 0.5)
    exact = np.sin(np.pi * t)[:, None] * np.sin(np.pi * x) / np.pi
    return np.max(abs(y - exact))


def instabilite(nombre_cfl):
    """Amplitude maximale d'une corde pincée après 400 pas."""
    x = np.linspace(0, 1, 101)
    _, y = corde(np.minimum(x, 1 - x), 0 * x, x[1], 1.0, 4 * nombre_cfl, nombre_cfl)
    return np.max(abs(y))


def schrodinger(t=3.0, k0=5.0, largeur=1.0):
    """Paquet gaussien libre, omega = k²/2 : centre, largeur et norme."""
    x = np.linspace(-50, 50, 2000, endpoint=False)
    onde0 = np.exp(-(x**2) / (4 * largeur**2) + 1j * k0 * x)
    onde = paquet(onde0, x[1] - x[0], lambda k: k**2 / 2, [t])
    (centre,), (obtenue,) = centre_largeur(onde, x)
    attendue = largeur * np.sqrt(1 + (t / (2 * largeur**2)) ** 2)
    norme = np.sum(abs(onde) ** 2) / np.sum(abs(onde0) ** 2)
    return (k0 * t, centre), (attendue, obtenue), norme


if __name__ == "__main__":
    print("Mode propre d'une corde : erreur, le nombre d'intervalles doublant")
    erreurs = [mode(n, 0.5) for n in [60, 120, 240]]
    print("  c dt / dx = 0,5 : " + ", ".join(f"{e:.1e}" for e in erreurs))
    print(f"  divisée par {erreurs[1] / erreurs[2]:.1f} (ordre 2)")
    print(f"  c dt / dx = 1 : {mode(60, 1.0):.0e}, le schéma est exact")
    assert 3.8 < erreurs[1] / erreurs[2] < 4.2 and mode(60, 1.0) < 1e-12

    print(f"Corde frappée, 200 intervalles : erreur {vitesse_initiale(200):.1e}")
    assert vitesse_initiale(200) < 1e-3

    print("Stabilité : amplitude après 400 pas, 0,5 au départ")
    for nombre_cfl in [0.99, 1.0, 1.01]:
        print(f"  c dt / dx = {nombre_cfl:<5} {instabilite(nombre_cfl):.1e}")

    (x_attendu, x_obtenu), (l_attendue, l_obtenue), norme = schrodinger()
    print("Paquet quantique libre : attendu, obtenu")
    print(f"  centre  {x_attendu:.6f}  {x_obtenu:.6f}")
    print(f"  largeur {l_attendue:.6f}  {l_obtenue:.6f}")
    print(f"  norme : variation {abs(norme - 1):.0e}")
    assert abs(x_attendu - x_obtenu) < 1e-6 and abs(l_attendue - l_obtenue) < 1e-6
