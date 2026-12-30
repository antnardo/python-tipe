"""Potentiel entre des conducteurs, à deux ou trois dimensions.

On résout Laplacien(V) + source = 0 sur une grille à mailles carrées. Certains points
gardent un potentiel imposé : les électrodes. Un bord de la grille où rien n'est
imposé est un plan de symétrie : le champ y est tangent.

Trois méthodes donnent le même résultat, de la plus simple à la plus rapide : jacobi,
sor et direct. Les exemples sont dans condensateur.py et paratonnerre.py, les
vérifications dans laplace_preuves.py.

Algorithmes :
    C. G. J. Jacobi, Astron. Nachr. 22, 297 (1845)
    S. P. Frankel, Math. Comp. 4, 65 (1950) : sur-relaxation (SOR)
    J. W. Demmel et al., SIAM J. Matrix Anal. Appl. 20, 720 (1999) : résolution directe
"""

import numpy as np
from scipy.sparse import diags, identity, kron
from scipy.sparse.linalg import spsolve

EPSILON_0 = 8.8541878e-12  # F/m


# ---------- Méthodes itératives ----------


def moyenne_voisins(v):
    """Moyenne des voisins de chaque point : 4 dans le plan, 6 dans l'espace.

    Au bord, le voisin manquant est l'image du voisin intérieur (mode "reflect").
    """
    grand = np.pad(v, 1, mode="reflect")
    interieur = (slice(1, -1),) * v.ndim
    somme = sum(
        np.roll(grand, 1, axe) + np.roll(grand, -1, axe) for axe in range(v.ndim)
    )
    return somme[interieur] / (2 * v.ndim)


def jacobi(v, impose, precision=1e-8, maximum=1_000_000):
    """Remplace chaque point libre par la moyenne de ses voisins, jusqu'à l'équilibre.

    Renvoie le potentiel et le nombre d'itérations. Attention : precision est l'écart
    entre deux itérations, bien plus petit que l'erreur restante.
    """
    v = v.astype(float)
    for iteration in range(1, maximum + 1):
        ecart = np.where(impose, 0, moyenne_voisins(v) - v)
        v += ecart
        if np.max(abs(ecart)) < precision:
            return v, iteration
    raise RuntimeError("Pas de convergence")


def sor(v, impose, precision=1e-8, maximum=100_000):
    """Même moyenne, mais utilisée aussitôt et amplifiée d'un facteur entre 1 et 2.

    Les points sont pris comme les cases d'un échiquier : les blanches n'ont que des
    voisines noires. On met à jour une couleur entière à la fois.
    """
    v = v.astype(float)
    facteur = 2 / (1 + np.sin(np.pi / (max(v.shape) - 1)))
    couleur = np.sum(np.indices(v.shape), axis=0) % 2
    for iteration in range(1, maximum + 1):
        plus_grand = 0
        for c in (0, 1):
            libres = (couleur == c) & ~impose
            ecart = np.where(libres, facteur * (moyenne_voisins(v) - v), 0)
            v += ecart
            plus_grand = max(plus_grand, np.max(abs(ecart)))
        if plus_grand < precision:
            return v, iteration
    raise RuntimeError("Pas de convergence")


# ---------- Méthode directe ----------


def laplacien_1d(n):
    """Matrice de V(i-1) - 2 V(i) + V(i+1), avec les bords en plans de symétrie."""
    haut, bas = np.ones(n - 1), np.ones(n - 1)
    haut[0] = bas[-1] = 2
    return diags([bas, -2 * np.ones(n), haut], [-1, 0, 1])


def direct(v, impose, source=0, dx=1):
    """Résout le système linéaire en une fois, sans critère d'arrêt.

    source : rho / epsilon_0 (V/m²), nombre ou tableau ; dx : maille (m).
    """
    matrice = 0
    for axe in range(v.ndim):
        terme = identity(1)
        for autre, n in enumerate(v.shape):
            terme = kron(terme, laplacien_1d(n) if autre == axe else identity(n))
        matrice = matrice + terme
    matrice = matrice.tocsr()

    libre = ~impose.ravel()
    resultat = v.astype(float).ravel()
    second_membre = -np.broadcast_to(source, v.shape).ravel() * dx**2
    # Les points imposés sont connus : ils passent dans le second membre
    connu = matrice[libre][:, ~libre] @ resultat[~libre]
    resultat[libre] = spsolve(
        matrice[libre][:, libre].tocsc(), second_membre[libre] - connu
    )
    return resultat.reshape(v.shape)


# ---------- Exploitation ----------


def champ(v, dx):
    """Composantes du champ E = -grad V (V/m), une par axe du tableau."""
    return [-composante for composante in np.gradient(v, dx)]


def charge(v, region, dx):
    """Charge contenue dans une région, par le théorème de Gauss.

    region : tableau de booléens. En 2D, le résultat est en C/m ; en 3D, en C. La
    région ne doit pas toucher un bord de symétrie.
    """
    flux = 0
    for axe in range(v.ndim):
        # Seuls comptent les couples de voisins séparés par la frontière
        sortie = np.diff(region.astype(int), axis=axe)
        flux += np.sum(sortie * np.diff(v, axis=axe))
    return EPSILON_0 * flux * dx ** (v.ndim - 2)
