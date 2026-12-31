"""Vérifications de rayons3d.py sur des cas à solution connue."""

import numpy as np

from rayons import Surface, tracer
from rayons3d import Plan, Sphere, lumiere, premier_touche, refracter, viser

n = 1.5


def fresnel(angle, n1, n2):
    """Part réfléchie à l'angle d'incidence donné, calculée par rayons3d."""
    u = np.array([[np.sin(angle), 0, -np.cos(angle)]])
    return refracter(u, np.array([[0, 0, 1.0]]), np.array([n1 / n2]))[1][0]


def traverser(p, u, boule):
    """Suit des rayons qui entrent dans la boule et en ressortent."""
    for rapport, signe in [(1 / boule.matiere, 1), (boule.matiere, -1)]:
        p = p + boule.distance(p, u)[:, None] * u
        normales = signe * boule.normale(p)
        u = refracter(u, normales, np.full(len(p), rapport))[0]
    return p, u


def ecart_avec_2d(nombre=1000):
    """Plus grand écart avec rayons.py, dans des plans tirés au hasard."""
    hasard, ecarts = np.random.default_rng(0), []
    boule = Sphere((0, 0, 0), 1.0, n)
    for _ in range(nombre):
        h, angle = hasard.uniform(-0.95, 0.95), hasard.uniform(0, 2 * np.pi)
        points, u = tracer([-3, h], [1, 0], [Surface(-1, 1, n), Surface(1, -1, 1.0)])
        axe = np.array([0, np.cos(angle), np.sin(angle)])
        p3, u3 = traverser(
            np.array([[-3, 0, 0] + h * axe]), np.array([[1.0, 0, 0]]), boule
        )
        ecarts.append(abs(p3[0] - [points[-1][0], *(points[-1][1] * axe[1:])]).max())
        ecarts.append(abs(u3[0] - [u[0], *(u[1] * axe[1:])]).max())
    return max(ecarts)


def boule_invisible(rebonds):
    """Boule de verre dans un ciel uniforme de luminosité 1 : partout, on doit voir 1.

    Toute la lumière finit dans le ciel. Dans une boule, R est le même à chaque impact :
    arrêté après m rebonds, un rayon a perdu (1 - R) R^(m-1). Au plus, avec R = 1 - 1/m,
    c'est (1 - 1/m)^(m-1) / m : la plus petite luminosité possible, renvoyée en premier.
    """
    boule = Sphere((0, 0, 0), 1.0, n)
    u = viser((0, -4, 0), (0, 0, 0), 0.6, 101, 101)
    p = np.broadcast_to([0, -4.0, 0], u.shape)

    def ciel(u):
        return np.ones_like(u)

    vue = lumiere(p, u, [boule], ciel, np.array([0, 0, 1.0]), rebonds)
    m = rebonds
    return 1 - (1 - 1 / m) ** (m - 1) / m, vue.min(), vue.mean(), vue.max()


def taille_apparente(distance=5.0, cote=1001):
    """Rayon apparent (rad) d'une boule, d'après son nombre de pixels."""
    u = viser((0, -distance, 0), (0, 0, 0), 0.5, cote, cote)
    p = np.broadcast_to([0, -distance, 0], u.shape)
    vus = np.isfinite(premier_touche(p, u, [Sphere((0, 0, 0), 1.0, n)])[0])
    pixel = 2 * np.tan(0.25) / cote
    return np.arctan(np.sqrt(vus.sum() * pixel**2 / np.pi)), np.arcsin(1 / distance)


def renversement(D=6.0, L=5.0):
    """Point vu sur un mur à travers la boule, pour un petit angle, rapporté à l'angle.

    Près de l'axe, la boule est une lentille de focale f = n R / (2 (n - 1)) placée en
    son centre : le point vu est en D + L - D L / f.
    """
    angle = 1e-4
    p, u = traverser(
        np.array([[0, -D, 0]]),
        np.array([[np.sin(angle), np.cos(angle), 0]]),
        Sphere((0, 0, 0), 1.0, n),
    )
    mur = Plan((0, L, 0), (0, -1, 0), "miroir")
    vu = p + mur.distance(p, u)[:, None] * u
    f = n / (2 * (n - 1))
    return D + L - D * L / f, vu[0, 0] / angle


if __name__ == "__main__":
    print("Part réfléchie à la surface du verre, n = 1,5 : attendue, calculée")
    brewster = np.arctan(n)
    cas = [
        ("incidence normale", 0, 1, n, ((n - 1) / (n + 1)) ** 2),
        ("angle de Brewster", brewster, 1, n, ((n**2 - 1) / (n**2 + 1)) ** 2 / 2),
        ("réflexion totale", np.radians(45), n, 1, 1),
    ]
    for nom, angle, n1, n2, attendue in cas:
        obtenue = fresnel(angle, n1, n2)
        print(f"  {nom:<18} {attendue:.6f}  {obtenue:.6f}")
        assert abs(attendue - obtenue) < 1e-12

    ecart = ecart_avec_2d()
    print(f"Traversée d'une boule, face à rayons.py, 1000 rayons : écart {ecart:.0e}")
    assert ecart < 1e-12

    print("Boule de verre dans un ciel uniforme, luminosité attendue : 1 partout")
    for rebonds in [2, 4, 8]:
        borne, mini, moyenne, maxi = boule_invisible(rebonds)
        print(
            f"  {rebonds} rebonds : moyenne {moyenne:.4f}, minimum {mini:.3f}"
            f" (au moins {borne:.3f}), maximum {maxi:.3f}"
        )
        # 0,002 : les rayons abandonnés parce que leur poids est inférieur à 0,001
        assert borne - 0.002 < mini and maxi < 1 + 1e-12

    obtenu, attendu = taille_apparente()
    print(f"Rayon apparent d'une boule : {obtenu:.5f} rad, attendu {attendu:.5f}")
    assert abs(obtenu / attendu - 1) < 1e-3

    attendu, obtenu = renversement()
    print(f"Point vu à travers la boule : {obtenu:.5f}, attendu {attendu:.5f}")
    assert abs(obtenu - attendu) < 1e-4
