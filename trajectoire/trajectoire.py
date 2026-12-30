"""Mouvement d'un point soumis à des forces quelconques.

On résout r'' = a(t, r, r'), en mètres, secondes et kilogrammes. Les forces forment
une liste : pour en ajouter une, on écrit une fonction force(t, r, v), sans toucher
au reste.

Ce fichier ne contient que les fonctions. Les exemples sont dans ballon.py et
pendule.py, les vérifications dans trajectoire_preuves.py.

Algorithme : Runge-Kutta d'ordre 5(4) à pas adaptatif, par scipy.
    J. R. Dormand, P. J. Prince, J. Comput. Appl. Math. 6, 19 (1980)
    P. Virtanen et al., Nature Methods 17, 261 (2020)
"""

from typing import NamedTuple

import numpy as np
from scipy.integrate import simpson, solve_ivp


class Trajectoire(NamedTuple):
    """Résultat d'un calcul. r[0] est la première coordonnée, à tous les instants."""

    t: np.ndarray  # instants (s)
    r: np.ndarray  # positions (m), une ligne par coordonnée
    v: np.ndarray  # vitesses (m/s), une ligne par coordonnée
    t_evenements: list  # instants de chaque événement (s)


# ---------- Forces ----------
# Chaque fonction reçoit les constantes, et renvoie une fonction force(t, r, v) en N.


def poids(m, g=9.81):
    """Poids d'une masse m (kg), le troisième axe étant vertical vers le haut."""

    def force(t, r, v):
        return np.array([0, 0, -m * g])

    return force


def trainee(rho, surface, cd):
    """Traînée à grand nombre de Reynolds, -rho S Cd |v| v / 2."""

    def force(t, r, v):
        return -0.5 * rho * surface * cd * np.linalg.norm(v) * v

    return force


def magnus(rho, rayon, omega, cn):
    """Force de Magnus sur une boule de vecteur rotation omega (rad/s) constant.

    Elle vaut 2 pi rho Cn R^3 omega ^ v (Dupeux et al., 2010).
    """

    def force(t, r, v):
        return 2 * np.pi * rho * cn * rayon**3 * np.cross(omega, v)

    return force


def lorentz(q, champ_e, champ_b):
    """Force de Lorentz sur une charge q (C), dans E (V/m) et B (T) uniformes."""

    def force(t, r, v):
        return q * (np.asarray(champ_e) + np.cross(v, champ_b))

    return force


# ---------- Résolution ----------


def acceleration(forces, m):
    """Accélération a(t, r, v) d'une masse m (kg) soumise à une liste de forces."""

    def a(t, r, v):
        return sum(force(t, r, v) for force in forces) / m

    return a


def passage(grandeur, sens=0):
    """Événement qui note l'instant où grandeur(t, r, v) s'annule, sans arrêter.

    sens = -1 : seulement en décroissant ; +1 : en croissant ; 0 : les deux.
    """

    def evenement(t, etat):
        r, v = np.split(etat, 2)
        return grandeur(t, r, v)

    evenement.direction = sens
    return evenement


def arret(grandeur, sens=0):
    """Événement qui arrête le calcul quand grandeur(t, r, v) s'annule."""
    evenement = passage(grandeur, sens)
    evenement.terminal = True
    return evenement


def simuler(a, r0, v0, duree, evenements=(), rtol=1e-9, atol=1e-9, points=1000):
    """Intègre r'' = a(t, r, v) depuis t = 0, et renvoie une Trajectoire.

    duree : durée maximale (s) ; un événement d'arrêt peut l'écourter.
    rtol, atol : erreurs relative et absolue tolérées à chaque pas. atol s'exprime
        dans l'unité de r et de v : à réduire si le problème est microscopique.
    points : nombre d'instants renvoyés, sans effet sur la précision.
    """

    def derivee(t, etat):
        # Le passage à l'ordre 1 : l'état est (r, v), sa dérivée est (v, a)
        r, v = np.split(etat, 2)
        return np.concatenate([v, a(t, r, v)])

    etat0 = np.concatenate([r0, v0]).astype(float)
    solution = solve_ivp(
        derivee,
        [0, duree],
        etat0,
        events=list(evenements),
        rtol=rtol,
        atol=atol,
        dense_output=True,
    )
    if not solution.success:
        raise RuntimeError(solution.message)

    # On s'arrête au dernier instant calculé : au-delà, solution.sol extrapole
    t = np.linspace(0, solution.t[-1], points)
    r, v = np.split(solution.sol(t), 2)
    return Trajectoire(t, r, v, solution.t_events or [])


# ---------- Exploitation ----------


def travail(force, trajectoire):
    """Travail (J) d'une force le long d'une trajectoire : intégrale de F.v dt."""
    t, r, v, _ = trajectoire
    puissance = [force(t[i], r[:, i], v[:, i]) @ v[:, i] for i in range(len(t))]
    return simpson(puissance, x=t)
