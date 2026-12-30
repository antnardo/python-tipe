"""Vérifications de systeme_solaire.py : deux corps, puis invariants."""

import numpy as np

from systeme_solaire import (
    ELEMENTS,
    GM_SOLEIL,
    UA,
    acceleration,
    adaptatif,
    energie,
    moment_cinetique,
    systeme,
    verlet,
)

E = 0.2  # excentricité de l'orbite d'essai
PERIODE = 2 * np.pi * np.sqrt(UA**3 / GM_SOLEIL)  # troisième loi de Kepler
MASSES = np.array([GM_SOLEIL, 0])  # un astre fixe et un corps sans masse
R0 = np.array([[0, 0, 0], [UA * (1 - E), 0, 0]])
V0 = np.array([[0, 0, 0], [0, np.sqrt(GM_SOLEIL / UA * (1 + E) / (1 - E)), 0]])


def energie_orbite(r, v):
    """Énergie massique du corps sans masse."""
    return np.sum(v[1] ** 2) / 2 - GM_SOLEIL / np.linalg.norm(r[1])


def fermeture(pas_par_tour):
    """Distance (ua) entre le départ et l'arrivée, après un tour de Verlet."""
    _, r, _ = verlet(MASSES, R0, V0, PERIODE, PERIODE / pas_par_tour, pas_par_tour)
    return np.linalg.norm(r[-1, 1] - R0[1]) / UA


def derive_verlet(tours=100, pas_par_tour=200):
    """Plus grand écart relatif d'énergie avec Verlet."""
    pas = PERIODE / pas_par_tour
    _, r, v = verlet(MASSES, R0, V0, tours * PERIODE, pas)
    energies = np.array([energie_orbite(a, b) for a, b in zip(r, v, strict=True)])
    return np.max(abs(energies / energies[0] - 1))


def derive_euler(tours=5, pas_par_tour=1000):
    """Écart relatif d'énergie avec la méthode d'Euler : à ne pas employer."""
    r, v, pas = R0, V0, PERIODE / pas_par_tour
    for _ in range(tours * pas_par_tour):
        r, v = r + v * pas, v + acceleration(MASSES, r) * pas
    return abs(energie_orbite(r, v) / energie_orbite(R0, V0) - 1)


def derive_adaptatif(rtol, tours=100):
    """Écart relatif d'énergie avec le pas adaptatif."""
    r, v = adaptatif(MASSES, R0, V0, [0, tours * PERIODE], rtol)
    return abs(energie_orbite(r[-1], v[-1]) / energie_orbite(R0, V0) - 1)


def huit_planetes(annees=100):
    """Variations relatives de l'énergie et du moment cinétique, pas d'un jour."""
    gm, r0, v0 = systeme(ELEMENTS, 0)
    _, r, v = verlet(gm, r0, v0, annees * 365.25 * 86400, 86400, 50)
    energies = np.array([energie(gm, a, b) for a, b in zip(r, v, strict=True)])
    l0, l1 = moment_cinetique(gm, r0, v0), moment_cinetique(gm, r[-1], v[-1])
    ecart = np.linalg.norm(l1 - l0) / np.linalg.norm(l0)
    return np.max(abs(energies / energies[0] - 1)), ecart


if __name__ == "__main__":
    print("Orbite d'excentricité 0,2 : écart de fermeture après un tour (ua)")
    ecarts = [fermeture(n) for n in [200, 400, 800]]
    print("  200, 400, 800 pas : " + ", ".join(f"{ecart:.1e}" for ecart in ecarts))
    print(f"  pas moitié : écart divisé par {ecarts[1] / ecarts[2]:.1f} (ordre 2)")
    assert 3.8 < ecarts[1] / ecarts[2] < 4.2

    print("Variation relative de l'énergie")
    print(f"  Verlet, 100 tours, 200 pas par tour   {derive_verlet():.1e}")
    print(f"  Euler, 5 tours, 1000 pas par tour     {derive_euler():.1e}")
    for rtol in [1e-3, 1e-6, 1e-10]:
        print(
            f"  adaptatif, 100 tours, rtol = {rtol:.0e}    {derive_adaptatif(rtol):.1e}"
        )

    ecart_energie, ecart_moment = huit_planetes()
    print("Huit planètes pendant un siècle, pas d'un jour")
    print(f"  énergie {ecart_energie:.0e}, moment cinétique {ecart_moment:.0e}")
    assert ecart_energie < 1e-5 and ecart_moment < 1e-11
