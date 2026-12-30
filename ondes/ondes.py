"""Propagation d'ondes à une dimension : corde vibrante et paquet d'ondes.

Deux outils différents :
    corde résout l'équation de D'Alembert pas à pas, avec des extrémités fixes ;
    paquet fait avancer une onde de relation de dispersion quelconque, par
    transformée de Fourier, en un seul calcul par instant.

Les exemples sont dans corde_pincee.py et vagues.py, les vérifications dans
ondes_preuves.py.

Algorithmes :
    R. Courant, K. Friedrichs, H. Lewy, Math. Ann. 100, 32 (1928) : schéma et
    condition de stabilité
    J. W. Cooley, J. W. Tukey, Math. Comp. 19, 297 (1965) : transformée rapide
"""

import numpy as np


def corde(y0, v0, dx, celerite, duree, nombre_cfl=1.0):
    """Résout d²y/dt² = c² d²y/dx², les deux extrémités restant fixes.

    y0, v0 : forme et vitesse de départ, aux points écartés de dx.
    nombre_cfl : c dt / dx, qui fixe le pas de temps. Au-dessus de 1, tout diverge.
    Renvoie les instants et les formes, une ligne par instant.
    """
    r = nombre_cfl
    dt = r * dx / celerite
    nombre = round(duree / dt)
    y = np.zeros((nombre + 1, len(y0)))
    y[0] = y0
    courbure = np.zeros(len(y0))  # nulle aux extrémités, qui ne bougent donc pas
    courbure[1:-1] = y[0, 2:] - 2 * y[0, 1:-1] + y[0, :-2]
    # Premier pas : développement limité à l'ordre 2, avec la vitesse de départ
    y[1] = y[0] + dt * np.asarray(v0) + r**2 / 2 * courbure
    for n in range(1, nombre):
        courbure[1:-1] = y[n, 2:] - 2 * y[n, 1:-1] + y[n, :-2]
        y[n + 1] = 2 * y[n] - y[n - 1] + r**2 * courbure
    return dt * np.arange(nombre + 1), y


def paquet(onde0, dx, pulsation, instants):
    """Fait avancer une onde complexe dont chaque composante a sa pulsation.

    onde0 : onde au départ, complexe : exp(i k x) va vers les x croissants.
    pulsation : la relation de dispersion, une fonction omega(k) acceptant des
        tableaux et des k négatifs.
    L'espace est périodique : une onde qui sort à droite rentre à gauche.
    Renvoie une ligne par instant.
    """
    k = 2 * np.pi * np.fft.fftfreq(len(onde0), dx)
    spectre = np.fft.fft(onde0)
    omega = pulsation(k)
    return np.array(
        [
            np.fft.ifft(spectre * np.exp(-1j * omega * t))
            for t in np.atleast_1d(instants)
        ]
    )


def centre_largeur(onde, x):
    """Position moyenne et écart-type, pondérés par |onde|², à chaque instant."""
    poids = abs(onde) ** 2
    poids = poids / poids.sum(axis=-1, keepdims=True)
    centre = np.sum(poids * x, axis=-1)
    carre = np.sum(poids * x**2, axis=-1)
    return centre, np.sqrt(carre - centre**2)
