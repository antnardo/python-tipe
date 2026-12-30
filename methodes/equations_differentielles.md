# Équations différentielles avec solve_ivp

On résout une équation différentielle avec `solve_ivp`, de `scipy`, et surtout
on **valide** le résultat. Les parties « Les preuves » des billets suivent ce
protocole.

## Protocole de validation

Une intégration numérique donne toujours un résultat, pas forcément le bon. On
procède donc par étapes :

1. commencer par un cas simple, dont on connaît la solution ;
2. diminuer la tolérance, puis changer de méthode : le résultat ne doit plus
   bouger ;
3. vérifier ce qui se conserve : énergie, moment cinétique, charge ;
4. alors seulement, ajouter une par une les parties compliquées.

Cette validation a sa place dans le TIPE : elle fait partie de la méthode.

## Premier exemple

Pour $`y' = -\alpha y`$ avec $`y(0) = A`$, la solution est
$`y = A\,\mathrm{e}^{-\alpha t}`$.

```python
import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp


def equation(t, y, alpha):
    """Renvoie dy/dt. Le temps est toujours le premier argument."""
    return -alpha * y


alpha, depart, duree = 0.5, 2, 10
sol = solve_ivp(equation, [0, duree], [depart], args=(alpha,))
print(sol.success, sol.t.shape, sol.y.shape)
```

```text
True (8,) (1, 8)
```

- `sol.t` contient les instants calculés, `sol.y` les valeurs, **une ligne par
  inconnue** : la solution est `sol.y[0]`.
- `args` passe les paramètres à l'équation. La virgule de `(alpha,)` est
  obligatoire : elle fait un n-uplet d'un seul élément.
- `sol.success` dit si l'intégration est allée au bout. On le teste toujours.

Il n'y a que huit instants. Le pas est **adaptatif** : `solve_ivp` avance aussi
vite que la tolérance le permet.

## Points intermédiaires

Pour une courbe lisse, il ne faut pas réduire le pas, mais demander des points
intermédiaires. Il y a deux façons :

```python
t = np.linspace(0, duree, 200)
sol = solve_ivp(equation, [0, duree], [depart], args=(alpha,), t_eval=t)
print(sol.y.shape)

sol = solve_ivp(equation, [0, duree], [depart], args=(alpha,), dense_output=True)
print(sol.t.shape, sol.sol(t).shape, sol.sol(3.915))

exact = depart * np.exp(-alpha * t)
fig, (haut, bas) = plt.subplots(2, 1, sharex=True, layout="constrained")
haut.plot(t, exact, label="exacte")
haut.plot(sol.t, sol.y[0], "o", label="instants calculés")
haut.legend()
bas.plot(t, sol.sol(t)[0] / exact - 1)
bas.plot(sol.t, sol.y[0] / (depart * np.exp(-alpha * sol.t)) - 1, "o")
haut.set(ylabel="y")
bas.set(xlabel="t", ylabel="écart relatif")
plt.show()
```

```text
(1, 200)
(8,) (1, 200) [0.28243712]
```

![Solution d'une décroissance exponentielle et écart relatif](figures/ode_exponentielle.png "En bas, l'erreur, avec la tolérance par défaut")

Avec `dense_output=True`, `sol.sol` est une fonction, que l'on évalue à tout
instant de l'intervalle. Elle utilise un polynôme sur chaque pas, bien plus
précis que des segments de droite.

## Tolérance

L'erreur estimée à chaque pas reste sous `atol + rtol * abs(y)`. Les valeurs par
défaut, `rtol=1e-3` et `atol=1e-6`, sont **grossières** : elles conviennent pour
un premier essai, pas pour un résultat.

```python
print("rtol    atol = 1e-6         atol = rtol / 1000")
for rtol in [1e-3, 1e-5, 1e-7, 1e-9]:
    erreurs = []
    for atol in [1e-6, rtol / 1000]:
        sol = solve_ivp(equation, [0, 10], [2], args=(0.5,), rtol=rtol, atol=atol)
        erreurs.append(abs(sol.y[0, -1] / (2 * np.exp(-5)) - 1))
    print(f"{rtol:.0e}   {erreurs[0]:.0e}               {erreurs[1]:.0e}")
```

```text
rtol    atol = 1e-6         atol = rtol / 1000
1e-03   2e-03               2e-03
1e-05   3e-05               2e-05
1e-07   1e-05               1e-07
1e-09   1e-05               1e-09
```

> [!WARNING]
> Les deux tolérances comptent. Si l'on ne diminue que `rtol`, l'erreur cesse de
> baisser : c'est alors `atol` qui la limite. Une grandeur très petite, comme une
> longueur de quelques micromètres en mètres, est même **entièrement** sous `atol`
> par défaut. On change d'unité, ou l'on diminue `atol`.

L'erreur sur le résultat n'est pas la tolérance : les erreurs de tous les pas
s'accumulent. On la mesure, en divisant la tolérance par 100.

`first_step` ne règle que le tout premier pas, et ne sert donc pas à vérifier la
précision. Pour limiter tous les pas, il y a `max_step`.

## Choix de la méthode

| Méthode | Type | Usage |
| --- | --- | --- |
| `RK45` | explicite, ordre 5 | par défaut, presque toujours |
| `RK23` | explicite, ordre 3 | faible précision |
| `DOP853` | explicite, ordre 8 | grande précision |
| `Radau`, `BDF` | implicites | équations **raides** |
| `LSODA` | choisit seul entre les deux | quand on ne sait pas |

Une équation est raide quand elle mêle des durées très différentes. Une méthode
explicite doit alors garder un pas minuscule, même quand la solution ne varie
presque plus. L'oscillateur de Van der Pol, à la fin de cette fiche, en donne un
exemple.

## Événements

Un **événement** est une fonction qui s'annule à l'instant cherché : l'arrivée
au sol, le sommet d'une trajectoire. `solve_ivp` affine alors cet instant.

```python
g = 9.81


def chute(t, etat):
    """etat = [altitude, vitesse]"""
    z, v = etat
    return [v, -g]


def sol_atteint(t, etat):
    return etat[0]


def sommet(t, etat):
    return etat[1]


sol_atteint.terminal = True  # arrête l'intégration
sol_atteint.direction = -1  # seulement quand z décroît, donc pas au départ

vol = solve_ivp(
    chute, [0, 100], [0, 20], events=[sol_atteint, sommet], dense_output=True
)
arrivee, haut = vol.t_events
print(arrivee.round(6), round(2 * 20 / g, 6))
print(haut.round(6), vol.y_events[1][0][0].round(6), round(20**2 / (2 * g), 6))
```

```text
[4.077472] 4.077472
[2.038736] 20.38736 20.38736
```

`t_events` et `y_events` donnent, pour chaque événement, les instants et les
états.

> [!WARNING]
> Après un arrêt, `sol.sol` n'a de sens que jusqu'à l'instant d'arrêt. Au-delà,
> elle **extrapole sans prévenir**, et peut donner n'importe quoi. On s'arrête à
> `sol.t[-1]`.

```python
def freinee(t, etat):
    """Objet qui tombe de haut, freiné par l'air ; vitesse limite 50 m/s."""
    z, v = etat
    return [v, -g + g * (v / 50) ** 2]


vol = solve_ivp(freinee, [0, 200], [2000, 0], events=sol_atteint, dense_output=True)
print(f"arrivée à {vol.t[-1]:.1f} s")
print(f"altitude à l'arrivée : {abs(vol.sol(vol.t[-1])[0]):.3f} m")
print(f"altitude prétendue à 200 s : {vol.sol(200)[0]:.1e} m")
```

```text
arrivée à 43.5 s
altitude à l'arrivée : 0.000 m
altitude prétendue à 200 s : 1.9e+05 m
```

Un événement peut aussi être manqué : si le pas est si grand que la fonction
change deux fois de signe pendant le même pas, rien n'est vu. On ajoute alors
`max_step`.

## Équations d'ordre supérieur

`solve_ivp` ne connaît que le premier ordre. On prend donc pour inconnue le
**vecteur** de la fonction et de sa dérivée :

```math
Y = \left(y,\; \frac{\mathrm{d}y}{\mathrm{d}t}\right) \qquad \frac{\mathrm{d}Y}{\mathrm{d}t} = \left(\frac{\mathrm{d}y}{\mathrm{d}t},\; \frac{\mathrm{d}^2 y}{\mathrm{d}t^2}\right)
```

La première composante de la dérivée est simplement la seconde de $`Y`$. Avec deux
coordonnées, l'état a quatre composantes, et ainsi de suite. Exemple du pendule
amorti, $`\ddot\theta + \alpha \dot\theta + \omega_0^2 \sin\theta = 0`$ :

```python
def pendule(t, etat, alpha, w0):
    angle, vitesse = etat
    return [vitesse, -alpha * vitesse - w0**2 * np.sin(angle)]


w0, duree = 1, 60
t = np.linspace(0, duree, 1000)
options = {"t_eval": t, "rtol": 1e-8, "atol": 1e-10}
sol = solve_ivp(pendule, [0, duree], [1, 0], args=(0.1, w0), **options)
angle, vitesse = sol.y

fig, (gauche, droite) = plt.subplots(1, 2, figsize=(9, 3.6), layout="constrained")
gauche.plot(t, angle)
gauche.set(xlabel="t (s)", ylabel="angle (rad)")
droite.plot(angle, vitesse)
droite.set(xlabel="angle (rad)", ylabel="vitesse angulaire (rad/s)")
plt.show()
```

![Angle d'un pendule amorti et portrait de phase](figures/ode_pendule.png "À droite, le portrait de phase s'enroule vers l'équilibre")

## Vérifications du pendule

**Une solution connue.** Sans frottement et aux petits angles, on retrouve
$`\theta_0 \cos\omega_0 t`$. À $`\theta_0`$ = 0,01 rad, l'écart doit être très petit
:

```python
sol = solve_ivp(pendule, [0, duree], [0.01, 0], args=(0, w0), **options)
print(f"{np.max(abs(sol.y[0] / 0.01 - np.cos(w0 * t))):.1e}")
```

```text
3.6e-04
```

**La période.** On la mesure par un événement, puis on la compare à la valeur
exacte et à la formule de Borda, $`T = T_0(1 + \theta_0^2/16)`$.

```python
from scipy.special import ellipk


def passage(t, etat, alpha, w0):
    return etat[0]


passage.direction = 1  # un seul passage par période

print("theta0 (degrés)   T / T0   exact     Borda")
for degres in [10, 45, 90, 150]:
    theta0 = np.radians(degres)
    sol = solve_ivp(
        pendule,
        [0, 100],
        [theta0, 0],
        args=(0, w0),
        events=passage,
        rtol=1e-9,
        atol=1e-10,
    )
    periode = np.mean(np.diff(sol.t_events[0])) * w0 / (2 * np.pi)
    exact = 2 / np.pi * ellipk(np.sin(theta0 / 2) ** 2)
    print(f"{degres:<18}{periode:<9.5f}{exact:<10.5f}{1 + theta0**2 / 16:.5f}")
```

```text
theta0 (degrés)   T / T0   exact     Borda
10                1.00191  1.00191   1.00190
45                1.03997  1.03997   1.03855
90                1.18034  1.18034   1.15421
150               1.76220  1.76220   1.42837
```

Le calcul est juste ; c'est la formule de Borda qui est approchée. Elle est
bonne à 3 % près jusqu'à 90°. Il ne faut donc pas s'en servir pour juger la
précision du calcul : **une vérification ne vaut que par sa référence**.

**L'énergie.** Sans frottement, $`\frac{1}{2}\dot\theta^2 - \omega_0^2\cos\theta`$
est constante. On en profite pour comparer les méthodes, à la même tolérance :

```python
def energie(etat, w0):
    angle, vitesse = etat
    return vitesse**2 / 2 - w0**2 * np.cos(angle)


e0 = energie([1, 0], w0)
print("méthode   rtol = 1e-3        rtol = 1e-6        rtol = 1e-9")
for methode in ["RK45", "RK23", "DOP853", "LSODA", "Radau", "BDF"]:
    ligne = f"{methode:<10}"
    for rtol in [1e-3, 1e-6, 1e-9]:
        sol = solve_ivp(
            pendule, [0, 60], [1, 0], methode, args=(0, w0), rtol=rtol, atol=rtol / 1000
        )
        derive = abs(energie(sol.y[:, -1], w0) - e0)
        ligne += f"{derive:.0e} ({sol.nfev:>5})    "
    print(ligne.rstrip())
```

```text
méthode   rtol = 1e-3        rtol = 1e-6        rtol = 1e-9
RK45      2e-02 (  464)    9e-06 ( 2048)    9e-09 ( 6524)
RK23      4e-02 (  833)    4e-05 ( 7514)    3e-08 (72017)
DOP853    3e-04 (  662)    4e-06 ( 1106)    4e-10 ( 2786)
LSODA     3e-02 (  787)    4e-06 ( 1628)    4e-09 ( 2566)
Radau     3e-04 (  817)    7e-08 ( 4187)    1e-11 (23688)
BDF       3e-02 (  786)    8e-05 ( 1918)    8e-09 ( 5528)
```

Entre parenthèses, le nombre d'appels à l'équation, qui mesure le travail. Ces
valeurs changent un peu d'un ordinateur à l'autre. `DOP853` est la plus efficace
quand on veut de la précision. Aucune de ces méthodes ne conserve l'énergie
exactement : pour des milliers de tours, on préfère la méthode de Verlet,
expliquée dans le billet sur les planètes.

## Équation raide

L'oscillateur de Van der Pol, que l'on rencontre en électronique, obéit à :

```math
\ddot y - \varepsilon\,\omega_0 (1 - y^2)\,\dot y + \omega_0^2 y = 0
```

Tant que $`|y| < 1`$, le frottement est négatif et l'oscillation grandit. Au-delà,
il l'amortit. Un régime périodique s'établit, quelle que soit la condition
initiale.

```python
def van_der_pol(t, etat, w0, eps):
    y, v = etat
    return [v, eps * w0 * (1 - y**2) * v - w0**2 * y]


fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), layout="constrained")
for axe, eps, duree in [(axes[0], 0.1, 120), (axes[1], 10, 60)]:
    sol = solve_ivp(
        van_der_pol, [0, duree], [0.1, 0], "LSODA", args=(1, eps), rtol=1e-8, atol=1e-10
    )
    axe.plot(sol.t, sol.y[0])
    axe.set(xlabel="t (s)", ylabel="y", title=f"ε = {eps}")
    print(f"eps = {eps} : amplitude finale {np.max(sol.y[0][sol.t > duree / 2]):.3f}")
plt.show()
```

```text
eps = 0.1 : amplitude finale 1.997
eps = 10 : amplitude finale 2.014
```

![Oscillateur de Van der Pol, presque sinusoïdal puis de relaxation](figures/ode_van_der_pol.png "À gauche, presque une sinusoïde ; à droite, des sauts brusques")

Pour $`\varepsilon`$ petit, l'amplitude attendue est 2 : c'est une vérification.
Pour $`\varepsilon`$ grand, l'équation est raide, et une méthode implicite devient
nécessaire :

```python
print("eps    RK45      Radau     (appels à l'équation)")
for eps in [1, 10, 100]:
    appels = [
        solve_ivp(van_der_pol, [0, 2 * eps], [2, 0], methode, args=(1, eps)).nfev
        for methode in ["RK45", "Radau"]
    ]
    print(f"{eps:<7}{appels[0]:<10}{appels[1]}")
```

```text
eps    RK45      Radau     (appels à l'équation)
1      50        87
10     956       958
100    80588     1432
```

## Système chaotique

Le système de Lorenz, tiré d'un modèle simplifié de convection [2], s'écrit :

```math
\dot x = \sigma (y - x) \qquad \dot y = x(\rho - z) - y \qquad \dot z = xy - \beta z
```

```python
def lorenz(t, etat, sigma, beta, rho):
    x, y, z = etat
    return [sigma * (y - x), x * (rho - z) - y, x * y - beta * z]


t = np.linspace(0, 40, 8000)
fig = plt.figure(figsize=(9, 3.8), layout="constrained")
gauche = fig.add_subplot(1, 2, 1, projection="3d")
droite = fig.add_subplot(1, 2, 2)
solutions = {}
for rtol in [1e-6, 1e-9, 1e-12]:
    sol = solve_ivp(
        lorenz,
        [0, 40],
        [1, 1, 1],
        "DOP853",
        t,
        args=(10, 8 / 3, 28),
        rtol=rtol,
        atol=rtol,
    )
    solutions[rtol] = sol.y
    droite.plot(t, sol.y[0], linewidth=0.8, label=f"rtol = {rtol:.0e}")
gauche.plot(*solutions[1e-12], linewidth=0.4)
droite.set(xlabel="t", ylabel="x")
droite.legend(fontsize="small")
plt.show()

for rtol in [1e-6, 1e-9]:
    ecart = abs(solutions[rtol][0] - solutions[1e-12][0])
    print(
        f"rtol = {rtol:.0e} : les courbes se séparent vers t = {t[np.argmax(ecart > 1)]:.0f}"
    )
```

```text
rtol = 1e-06 : les courbes se séparent vers t = 18
rtol = 1e-09 : les courbes se séparent vers t = 27
```

![Attracteur de Lorenz, et trois solutions qui se séparent](figures/ode_lorenz.png "Les mêmes équations, le même départ, trois tolérances")

Une tolérance mille fois plus petite ne fait que retarder la séparation. Dans un
système chaotique, la moindre erreur grandit exponentiellement : au-delà d'une
certaine date, **aucune des solutions n'est la bonne**. On étudie alors ce qui
ne dépend pas du détail, comme la forme de l'attracteur ou une moyenne dans le
temps.

## Ancienne fonction odeint

Beaucoup d'exemples emploient `odeint`. Elle marche toujours, mais sa
documentation conseille `solve_ivp` pour un code neuf. Trois différences
comptent :

- l'équation s'écrit `f(y, t)`, et non `f(t, y)` ;
- le résultat a une ligne par **instant**, et non par inconnue ;
- il n'y a pas d'événement.

Sa tolérance par défaut, 1,5·10⁻⁸, est bien plus fine que celle de `solve_ivp`.
C'est souvent la vraie raison quand `odeint` semble « plus précise ».

## Bibliographie

1. [solve_ivp](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html),
   documentation officielle de SciPy.
2. E. N. Lorenz, « Deterministic nonperiodic flow », *Journal of the Atmospheric
   Sciences* 20, 130-141 (1963),
   [10.1175/1520-0469(1963)020<0130:DNF>2.0.CO;2](https://doi.org/10.1175/1520-0469%281963%29020%3C0130%3ADNF%3E2.0.CO%3B2).
3. J. R. Dormand, P. J. Prince, *Journal of Computational and Applied
   Mathematics* 6, 19-26 (1980),
   [10.1016/0771-050X(80)90013-3](https://doi.org/10.1016/0771-050X%2880%2990013-3).
   La méthode `RK45`.
4. E. Hairer, S. P. Nørsett, G. Wanner, *Solving Ordinary Differential Equations
   I*, 2ᵉ éd., Springer, 1993,
   [10.1007/978-3-540-78862-1](https://doi.org/10.1007/978-3-540-78862-1).
5. P. Virtanen et al., « SciPy 1.0 », *Nature Methods* 17, 261-272 (2020),
   [10.1038/s41592-019-0686-2](https://doi.org/10.1038/s41592-019-0686-2).
   L'article à citer si l'on cite SciPy.
