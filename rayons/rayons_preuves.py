"""Vérifications de rayons.py sur des cas à solution connue."""

import numpy as np

from rayons import Surface, rayon_gradient, refracter, rencontre_axe, tracer


def snell(nombre=1000):
    """Plus grand écart à n1 sin(i1) = n2 sin(i2), sur des rayons au hasard."""
    hasard, ecarts = np.random.default_rng(0), []
    for _ in range(nombre):
        angle = hasard.uniform(0, np.pi / 2)
        n1, n2 = hasard.uniform(1, 2, 2)
        u = refracter(
            np.array([np.sin(angle), -np.cos(angle)]), np.array([0, 1]), n1, n2
        )
        if u is None:  # réflexion totale : elle doit être prévue par la loi
            assert n1 * np.sin(angle) > n2
        else:
            ecarts.append(abs(n1 * np.sin(angle) - n2 * u[0]))
            assert abs(np.linalg.norm(u) - 1) < 1e-14
    return max(ecarts)


def foyer_lentille(h, n=1.5, rayon=1.0):
    """Foyer d'une lentille plan-convexe, face plane vers la source, pour un rayon à h.

    La face plane, traversée sans déviation, est ignorée : on part dans le verre.
    """
    points, u = tracer([-1, h], [1, 0], [Surface(0, -rayon, 1.0)], indice=n)
    return rencontre_axe(points[-1], u)


def foyer_miroir(h, rayon=1.0):
    """Foyer d'un miroir concave, face à la valeur exacte R - R / (2 cos i)."""
    points, u = tracer([-2 * rayon, h], [1, 0], [Surface(0, -rayon, None)])
    exact = -rayon + rayon / (2 * np.cos(np.arcsin(h / rayon)))
    return exact, rencontre_axe(points[-1], u)


def gradient_parabolique(rtol):
    """Indice n² = n0² (1 - g² y²) : le rayon est une sinusoïde. Renvoie l'écart."""
    n0, g, y0, angle = 1.5, 2.0, 0.05, 0.1

    def indice(x, y):
        return n0 * np.sqrt(1 - (g * y) ** 2)

    (x, y), v = rayon_gradient(
        indice, [0, y0], [np.cos(angle), np.sin(angle)], 10, rtol=rtol
    )
    k = n0 * g / (indice(0, y0) * np.cos(angle))
    exact = y0 * np.cos(k * x) + np.tan(angle) / k * np.sin(k * x)
    norme = np.sum(v**2, axis=0) / indice(x, y) ** 2 - 1
    return np.max(abs(y - exact)) / np.max(abs(exact)), np.max(abs(norme))


if __name__ == "__main__":
    print(f"Snell-Descartes, 1000 rayons au hasard : écart {snell():.0e}")

    print("Lentille plan-convexe, n = 1,5, R = 1 : foyer attendu 2 - 2,25 h²")
    for h in [0.01, 0.1, 0.3]:
        x = foyer_lentille(h)
        print(f"  h = {h:<5} foyer {x:.6f}, (foyer - 2) / h² = {(x - 2) / h**2:.4f}")
    assert abs((foyer_lentille(0.01) - 2) / 0.01**2 + 2.25) < 1e-3

    print("Miroir concave, R = 1 : foyer exact, foyer calculé")
    for h in [0.01, 0.1, 0.3]:
        exact, calcul = foyer_miroir(h)
        print(f"  h = {h:<5} {exact:.10f}  {calcul:.10f}")
        assert abs(exact - calcul) < 1e-10

    print("Gradient d'indice parabolique : écarts relatifs sur y et sur la vitesse")
    for rtol in [1e-3, 1e-6, 1e-9]:
        ecart, norme = gradient_parabolique(rtol)
        print(f"  rtol = {rtol:.0e} : {ecart:.0e}, {norme:.0e}")
    assert ecart < 1e-6
