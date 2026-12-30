"""Vérifications de champs.py : formules connues, Gauss et Ampère."""

import numpy as np

from champs import K_BIOT, K_COULOMB, electrique, ligne, magnetique, spire

MU_0 = 4 * np.pi * K_BIOT


def axe_spire(segments):
    """Plus grand écart relatif au champ exact sur l'axe d'une spire."""
    z = np.linspace(0, 0.3, 20)
    points = np.column_stack([0 * z, 0 * z, z])
    exact = MU_0 * 2 * 0.1**2 / (2 * (0.1**2 + z**2) ** 1.5)
    obtenu = magnetique(spire(0.1, 0, segments), 2, points)[:, 2]
    return np.max(abs(obtenu / exact - 1))


def fil():
    """Fil de 200 m, vu à 1 cm de son milieu : attendu mu_0 I / (2 pi r)."""
    b = magnetique([[0, 0, -100], [0, 0, 100]], 3, [0.01, 0, 0])
    return MU_0 * 3 / (2 * np.pi * 0.01), b[1]


def ampere(centre):
    """Circulation de B sur un cercle, divisée par mu_0 I ; spire de rayon 10 cm."""
    angle = np.linspace(0, 2 * np.pi, 400, endpoint=False)
    tangente = np.column_stack([-np.sin(angle), 0 * angle, np.cos(angle)])
    cercle = np.column_stack([np.cos(angle), 0 * angle, np.sin(angle)])
    b = magnetique(spire(0.1), 1, centre + 0.03 * cercle)
    return np.sum(b * tangente) * 0.03 * 2 * np.pi / 400 / MU_0


def gauss(rayon):
    """Flux de E à travers une sphère, divisé par q / epsilon_0 ; charge à 10 cm."""
    cosinus, poids = np.polynomial.legendre.leggauss(60)
    phi = np.linspace(0, 2 * np.pi, 120, endpoint=False)
    c, p = np.meshgrid(cosinus, phi, indexing="ij")
    s = np.sqrt(1 - c**2)
    normale = np.stack([s * np.cos(p), s * np.sin(p), c], axis=-1)
    e, _ = electrique([1e-9], [[0, 0, 0.1]], rayon * normale)
    flux = np.sum(np.sum(e * normale, axis=-1) * poids[:, None]) * 2 * np.pi / 120
    return flux * rayon**2 / (4 * np.pi * K_COULOMB * 1e-9)


def ligne_fil():
    """Ligne de champ d'un fil : un cercle. Renvoie la variation de son rayon."""

    def champ(point):
        return magnetique([[0, 0, -100], [0, 0, 100]], 1, point)

    points = ligne(champ, [0.05, 0, 0], 2 * np.pi * 0.05)
    return np.ptp(np.hypot(points[:, 0], points[:, 1])) / 0.05


if __name__ == "__main__":
    print("Axe d'une spire : plus grand écart relatif à la formule")
    ecarts = [axe_spire(n) for n in [50, 100, 200]]
    print("  50, 100, 200 segments : " + ", ".join(f"{e:.1e}" for e in ecarts))
    assert ecarts[-1] < 1e-3

    attendu, obtenu = fil()
    print(f"Fil très long : attendu {attendu:.6e} T, obtenu {obtenu:.6e} T")
    assert abs(obtenu / attendu - 1) < 1e-6

    enlace, dehors = ampere([0.1, 0, 0]), ampere([0.2, 0, 0])
    print("Théorème d'Ampère, circulation / (mu_0 I)")
    print(f"  autour du fil {abs(enlace):.6f}, à côté {abs(dehors):.1e}")
    assert abs(abs(enlace) - 1) < 1e-3 and abs(dehors) < 1e-9

    print("Théorème de Gauss, flux / (q / epsilon_0), charge à 10 cm du centre")
    print(f"  sphère de 20 cm {gauss(0.2):.6f}, de 5 cm {abs(gauss(0.05)):.1e}")
    assert abs(gauss(0.2) - 1) < 1e-6 and abs(gauss(0.05)) < 1e-6

    print(f"Ligne de champ d'un fil : rayon constant à {ligne_fil():.0e} près")
