# Pendule de grande amplitude

On calcule le mouvement d'un pendule amorti, puis sa période selon l'amplitude.
Le script est `pendule.py`. C'est aussi le modèle à suivre pour toute équation
différentielle du deuxième ordre.

## Le problème

Un pendule simple de longueur $`\ell`$ = 1 m fait l'angle $`\theta`$ avec la
verticale. Un frottement fluide l'amortit en un temps $`\tau`$ = 10 s :

```math
\ddot\theta + \frac{\dot\theta}{\tau} + \omega_0^2 \sin\theta = 0 \qquad \text{avec} \quad \omega_0 = \sqrt{g/\ell}
```

Aux petits angles, $`\sin\theta \approx \theta`$ et la période vaut
$`T_0 = 2\pi/\omega_0`$ = 2,006 s. Au-delà, elle dépend de l'amplitude.

## L'algorithme

C'est celui du ballon : l'équation est ramenée au premier ordre, avec l'inconnue
$`(\theta, \dot\theta)`$, puis intégrée par `solve_ivp`, dont le pas s'adapte à la
tolérance [1].

La période se mesure par un **événement** qui n'arrête pas le calcul : il note
les instants où le pendule passe par la verticale dans un sens donné. L'écart
entre deux instants est la période. C'est plus précis que de chercher les
maximums sur la courbe.

La fiche `equations_differentielles.md` du dossier `methodes` traite aussi le
pendule, avec d'autres vérifications.

## Le code

Il suffit d'écrire l'accélération. L'inconnue est un angle, et `simuler` n'en
sait rien :

```python
def pendule(tau=np.inf):
    """Accélération angulaire ; tau infini : sans frottement."""

    def a(t, theta, dtheta):
        return -(omega0**2) * np.sin(theta) - dtheta / tau

    return a


amorti = simuler(pendule(tau), [theta0], [0], 40, [par_le_bas])
```

Les conditions initiales sont des listes, même à une seule inconnue. L'angle
calculé est `amorti.r[0]`, la vitesse angulaire `amorti.v[0]`.

## Le résultat

![Angle au cours du temps, et période selon l'amplitude](figures/pendule.png "En haut, avec frottement ; en bas, sans")

En haut, les oscillations se resserrent à mesure que l'amplitude diminue. En
bas, la période simulée suit la formule exacte. La formule de Borda,
$`T \approx T_0 (1 + \theta_0^2/16)`$, suffit jusqu'à 60° environ.

## Les preuves

La période exacte s'écrit avec une intégrale elliptique $`K`$ [2] :

```math
T = \frac{2 T_0}{\pi} K(k) \qquad \text{avec} \quad k = \sin\frac{\theta_0}{2}
```

| Amplitude | Simulée | Exacte | Écart relatif | Écart de Borda |
| --- | --- | --- | --- | --- |
| 5° | 2,007022 s | 2,007022 s | 4·10⁻¹¹ | 2·10⁻⁷ |
| 30° | 2,040990 s | 2,040990 s | 6·10⁻¹¹ | 3·10⁻⁴ |
| 60° | 2,152875 s | 2,152875 s | 4·10⁻¹⁰ | 4·10⁻³ |
| 90° | 2,367842 s | 2,367842 s | 8·10⁻¹⁰ | 2 % |
| 150° | 3,535098 s | 3,535098 s | 3·10⁻⁹ | 19 % |

Deux autres vérifications :

- sans frottement, l'énergie varie de 10⁻⁷ en 100 périodes ;
- avec frottement et une amplitude de 10⁻³ rad, l'écart à la solution du cours
  sur l'oscillateur amorti reste sous 10⁻⁶ de l'amplitude.

> [!WARNING]
> Dans `scipy`, `ellipk` attend $`k^2`$, pas $`k`$. Un cas limite le montre : à petit
> angle, la période doit tendre vers $`T_0`$ comme le prévoit Borda.

## Les limites

- Le frottement est proportionnel à la vitesse. Un vrai pendule subit aussi un
  frottement au pivot, et souvent une traînée en $`v^2`$.
- Le fil est rigide et sans masse. Au-delà de 90°, il faut une tige.
- Près de 180°, la période diverge : l'erreur augmente, et il faut réduire
  `rtol`.

## À adapter

- Le frottement : ajouter un terme en `-abs(dtheta) * dtheta`.
- Une excitation : `a` reçoit le temps `t`, on peut donc ajouter
  `A * np.cos(omega * t)`.
- Plusieurs inconnues : deux pendules couplés s'écrivent avec `theta[0]` et
  `theta[1]`, et une accélération renvoyée dans un tableau.
- La comparaison à une mesure : ajuster `tau` sur l'enveloppe.

## Bibliographie

1. J. R. Dormand, P. J. Prince, « A family of embedded Runge-Kutta formulae »,
   *Journal of Computational and Applied Mathematics* 6, 19-26 (1980),
   [10.1016/0771-050X(80)90013-3](https://doi.org/10.1016/0771-050X%2880%2990013-3).
   L'algorithme.
2. R. A. Nelson, M. G. Olsson, « The pendulum: Rich physics from a simple system
   », *American Journal of Physics* 54, 112-121 (1986),
   [10.1119/1.14703](https://doi.org/10.1119/1.14703). La période et ses
   corrections.
3. A. Malthe-Sørenssen, *Elementary Mechanics Using Python*, Springer, 2015,
   [10.1007/978-3-319-19596-4](https://doi.org/10.1007/978-3-319-19596-4). Le
   pendule avec la résistance de l'air (§ 9.3.2) et la conservation de l'énergie
   comme test d'un calcul (§ 11.6).
