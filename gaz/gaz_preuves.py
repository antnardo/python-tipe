"""Vérifications de gaz.py : chocs, énergie, équipartition, gaz parfait."""

import numpy as np

from gaz import choc, placer, simuler, vitesses_egales

COTE = 1.0  # m


def un_choc():
    """Variations relatives d'énergie et de quantité de mouvement en un choc."""
    hasard, pires = np.random.default_rng(0), [0, 0]
    for _ in range(1000):
        r, v = hasard.normal(size=(2, 2)), hasard.normal(size=(2, 2))
        masses = hasard.uniform(1, 10, 2)
        energie, quantite = masses @ np.sum(v**2, axis=1), masses @ v
        choc(r, v, masses, 0, 1)
        ecarts = [masses @ np.sum(v**2, axis=1) / energie - 1]
        ecarts.append(np.linalg.norm(masses @ v - quantite) / np.linalg.norm(quantite))
        pires = [max(a, abs(b)) for a, b in zip(pires, ecarts, strict=True)]
    return pires


def gaz(nombre, rayon, chocs, masses=None, graine=0):
    """Simulation à partir de vitesses égales à 1 m/s ; masses de 1 kg par défaut."""
    masses = np.ones(nombre) if masses is None else masses
    vitesses = vitesses_egales(nombre, 1, np.random.default_rng(graine))
    return simuler(placer(nombre, COTE), vitesses, rayon, masses, COTE, chocs)


def energie_et_recouvrement():
    """Variation relative de l'énergie, et plus petite distance entre deux centres."""
    histoire = gaz(50, 0.02, 5000)
    energies = np.sum(histoire.v**2, axis=(1, 2))
    i, j = np.triu_indices(50, 1)
    distances = np.linalg.norm(histoire.r[:, i] - histoire.r[:, j], axis=2)
    return np.max(abs(energies / energies[0] - 1)), np.min(distances) / 0.04


def equipartition():
    """Énergies moyennes des disques lourds et légers, qui doivent s'égaliser."""
    masses = np.where(np.arange(60) % 2, 1.0, 5.0)
    histoire = gaz(60, 0.01, 20000, masses)
    energies = masses / 2 * np.sum(histoire.v**2, axis=2)
    fin = energies[len(energies) // 4 :]
    depart = energies[0, masses == 5].mean() / energies[0, masses == 1].mean()
    return depart, fin[:, masses == 5].mean() / fin[:, masses == 1].mean()


def gaz_parfait():
    """P S / (N k T) pour des disques très petits, qui doit valoir 1."""
    histoire = gaz(50, 0.001, 10000)
    accessible = COTE - 2 * 0.001
    k_t = np.sum(histoire.v[0] ** 2) / 2 / 50
    return histoire.force * accessible / (50 * k_t)


if __name__ == "__main__":
    energie, quantite = un_choc()
    print(
        f"Un choc, 1000 tirages : énergie {energie:.0e},"
        f" quantité de mouvement {quantite:.0e}"
    )
    assert energie < 1e-12 and quantite < 1e-10

    energie, distance = energie_et_recouvrement()
    print(f"5000 chocs : énergie à {energie:.0e} près")
    print(f"  plus petite distance entre centres : {distance:.4f} diamètre")
    assert energie < 1e-12 and distance > 1 - 1e-9

    depart, fin = equipartition()
    print("Masses 5 et 1 : rapport des énergies cinétiques moyennes")
    assert abs(fin - 1) < 0.1
    print(f"  au départ {depart:.2f}, à l'équilibre 1 à 10 % près (attendu : 1)")

    rapport = gaz_parfait()
    print(f"Gaz presque parfait : P S / (N k T) = {rapport:.2f} (attendu : 1)")
    assert abs(rapport - 1) < 0.03
