# Module `mesures.py`

Ajuster un modèle à des mesures, avec leurs incertitudes. On cherche les
paramètres qui minimisent la somme des carrés des résidus normalisés,
$`(y - f(x)) / u(y)`$, puis on juge le modèle par ces résidus.

Exemples complets : [`decharge.md`](decharge.md), [`vitesse_limite.md`](vitesse_limite.md).

Ce module tient en un fichier court, à lire et à modifier. Pour aller plus loin, voir
tpllg, à la fin de cette page.

## Premier calcul

```python
import matplotlib.pyplot as plt
import numpy as np

from mesures import ajuster, tracer


def droite(x, pente, origine):
    return pente * x + origine


x = np.array([1.0, 2, 3, 4, 5, 6])
y = np.array([2.9, 5.2, 6.8, 9.1, 11.2, 12.8])
resultat = ajuster(droite, x, y, u_y=0.2, depart=[1, 0])
for nom, a, u in zip(["pente", "origine"], *resultat[:2], strict=True):
    print(f"{nom:<8} {a:.2f}, incertitude-type {u:.2f}")
print(f"khi-deux réduit : {resultat.chi2_reduit:.2f}")

fig, axes = tracer(x, y, 0.2, {"droite": (droite, resultat)})
axes[1].set_xlabel("x")
plt.show()
```

```text
pente    1.99, incertitude-type 0.05
origine  1.02, incertitude-type 0.19
khi-deux réduit : 1.12
```

![Mesures, droite ajustée et résidus normalisés](figures/mesures_module.png "En bas, des résidus sans tendance, dans la bande de -2 à 2")

## Résultat

### `Ajustement`

Ce que renvoie `ajuster`.

- `parametres` : valeurs ajustées, dans l'ordre des arguments du modèle ;
- `incertitudes` : leurs incertitudes-types ;
- `covariance` : matrice de covariance ; hors de la diagonale, elle dit si deux
  paramètres sont liés ;
- `residus` : résidus normalisés, sans unité, un par mesure ;
- `chi2_reduit` : somme de leurs carrés, divisée par le nombre de mesures moins
  le nombre de paramètres.

| Khi-deux réduit | Lecture |
| --- | --- |
| voisin de 1 | le modèle et les incertitudes conviennent |
| très supérieur à 1 | modèle faux, ou incertitudes sous-estimées |
| très inférieur à 1 | incertitudes surestimées |

## Lecture

### `lire_csv`

`lire_csv(fichier, separateur=',')` : colonnes d'un fichier CSV, dans un
dictionnaire `{titre: tableau}`.

- `fichier` : chemin du fichier, encodé en UTF-8 ; sa première ligne donne les
  titres, et les lignes qui commencent par `#` sont ignorées ;
- `separateur` : `","`, ou `";"` pour un tableur en français, dont les virgules
  sont alors lues comme décimales.

```python
from pathlib import Path

from mesures import lire_csv

Path("essai.csv").write_text("# essai du lundi\nt;z\n0,0;1,50\n0,1;1,45\n", "utf-8")
colonnes = lire_csv("essai.csv", separateur=";")
print(colonnes["t"], colonnes["z"])
```

```text
[0.  0.1] [1.5  1.45]
```

## Ajustement par un modèle

### `ajuster`

`ajuster(modele, x, y, u_y, depart, u_x=0)` : renvoie un `Ajustement`.

- `modele` : fonction `modele(x, a, b, ...)` ; `x` peut être un tableau ;
- `x`, `y` : les mesures ;
- `u_y` : incertitude-type sur `y`, un nombre ou un tableau ;
- `depart` : valeurs approchées des paramètres, à estimer sur la courbe ; un
  mauvais départ peut faire échouer le calcul ;
- `u_x` : incertitude-type sur `x`, un nombre ou un tableau.

L'algorithme est celui de Levenberg [1] et Marquardt [2]. Une incertitude sur $`x`$
compte comme $`|f'(x)| \, u(x)`$ sur $`y`$ [3] : l'ajustement est refait jusqu'à ce que
les paramètres ne bougent plus.

```python
def exponentielle(t, u0, tau):
    return u0 * np.exp(-t / tau)


hasard = np.random.default_rng(1)
t = np.linspace(0, 5, 20)
mesure = exponentielle(t, 4.0, 1.5) + hasard.normal(0, 0.05, 20)
sans = ajuster(exponentielle, t, mesure, 0.05, depart=[3, 1])
avec = ajuster(exponentielle, t, mesure, 0.05, depart=[3, 1], u_x=0.02)
print(f"tau = {sans.parametres[1]:.3f}, u = {sans.incertitudes[1]:.3f}")
print(f"tau = {avec.parametres[1]:.3f}, u = {avec.incertitudes[1]:.3f} avec u(t)")
```

```text
tau = 1.495, u = 0.021
tau = 1.495, u = 0.024 avec u(t)
```

## Incertitudes

### `monte_carlo`

`monte_carlo(fonction, valeurs, incertitudes, tirages=10000, graine=0)` :
moyenne et incertitude-type d'une grandeur calculée, par tirages au sort [4].

- `fonction` : `fonction(a, b, ...)`, qui doit accepter des tableaux ;
- `valeurs`, `incertitudes` : valeurs et incertitudes-types de `a`, `b`...,
  supposées indépendantes et gaussiennes ;
- `tirages` : nombre de tirages ; l'incertitude trouvée est connue à
  $`1/\sqrt{2N}`$ près, soit 0,7 % pour 10 000 ;
- `graine` : la même graine redonne les mêmes tirages.

### `ecart_normalise`

`ecart_normalise(a, u_a, b, u_b=0)` : $`|a - b| / \sqrt{u_a^2 + u_b^2}`$. Deux
valeurs sont compatibles s'il ne dépasse pas 2.

- `a`, `b` : les deux valeurs ;
- `u_a`, `u_b` : leurs incertitudes-types ; `u_b` est nulle si `b` est une valeur
  de référence.

```python
from mesures import ecart_normalise, monte_carlo


def pesanteur(longueur, periode):
    return 4 * np.pi**2 * longueur / periode**2


g, u_g = monte_carlo(pesanteur, [1.000, 2.01], [0.002, 0.01])
print(f"g = {g:.2f} m/s², incertitude-type {u_g:.2f}")
print(f"écart normalisé à 9,81 : {ecart_normalise(g, u_g, 9.81):.1f}")
```

```text
g = 9.77 m/s², incertitude-type 0.10
écart normalisé à 9,81 : 0.4
```

## Tracé

### `tracer`

`tracer(x, y, u_y, courbes)` : mesures et modèles en haut, résidus normalisés en
bas. Renvoie la figure et ses deux axes, pour ajouter les noms et les unités. La
bande grise va de −2 à 2.

- `x`, `y`, `u_y` : les mesures, comme pour `ajuster` ;
- `courbes` : dictionnaire `{nom: (modele, ajustement)}` ; plusieurs modèles se
  comparent ainsi sur les mêmes mesures.

## Preuves

`mesures_preuves.py` contrôle les paramètres **et** leurs incertitudes.

- **Référence du NIST** : un problème dont les réponses sont certifiées.
- **Droite** : comparaison aux formules de la régression linéaire.
- **Séries simulées** : la dispersion des résultats doit être l'incertitude
  annoncée, et la vraie valeur s'y trouver dans 68 % des cas.
- **Incertitudes sur x et y** : le khi-deux réduit s'éloigne de 1 si l'on
  oublie $`u(x)`$.
- **Quotient** : les tirages retrouvent la formule de propagation.

```python
import runpy

runpy.run_module("mesures_preuves", run_name="__main__")
```

```text
Référence du NIST, puis ajuster : b1, u(b1), b2, u(b2)
  2.389421e+02  2.389421e+02
  2.707008e+00  2.707008e+00
  5.501564e-04  5.501564e-04
  7.266869e-06  7.266869e-06
Droite, formules puis ajuster : pente, u(pente)
  3.003159  3.003159
  0.017089  0.017089
2000 séries de mesures simulées, paramètre tau = 1,5 s
  dispersion des résultats   0.0421 s
  incertitude annoncée       0.0420 s
  vraie valeur à moins de u  68 % (attendu : 68 %)
  khi-deux réduit moyen      0.992 (attendu : 1)
Incertitudes sur x et y : 1000 droites simulées
  dispersion des pentes 0.0406, annoncée 0.0417
  khi-deux réduit moyen 0.98, et 2.72 si l'on oublie u(x)
Quotient : formule 2.973e-06, tirages 2.982e-06
```

## Pour aller plus loin

[tpllg](https://github.com/antnardo/tpllg), le module de mes TP, est beaucoup plus
complet. Il s'installe avec pip, ou se copie à côté du programme.

| Besoin | Documentation de tpllg |
| --- | --- |
| droite avec des incertitudes sur $`x`$ et $`y`$ (régression de York), gain et phase ajustés ensemble, choix des valeurs de départ, écriture d'un résultat | [ajustement](https://github.com/antnardo/tpllg/blob/master/doc/ajustement.md) |
| série de mesures répétées, coefficient de Student, tolérance d'un appareil, part de chaque grandeur dans l'incertitude | [incertitudes](https://github.com/antnardo/tpllg/blob/master/doc/incertitudes.md) |
| fichiers de Latis Pro, de Regressi ou d'un tableur | [fichiers](https://github.com/antnardo/tpllg/blob/master/doc/fichiers.md) |
| fronts, pics, fréquence et amortissement d'un signal | [signaux](https://github.com/antnardo/tpllg/blob/master/doc/signaux.md) |
| spectre, harmoniques | [spectres](https://github.com/antnardo/tpllg/blob/master/doc/spectres.md) |
| diagramme de Bode | [bode](https://github.com/antnardo/tpllg/blob/master/doc/bode.md) |
| acquisition avec la centrale Sysam SP5 | [centrale](https://github.com/antnardo/tpllg/blob/master/doc/centrale.md) |

## Bibliographie

1. K. Levenberg, *Quarterly of Applied Mathematics* 2, 164-168 (1944),
   [10.1090/qam/10666](https://doi.org/10.1090/qam/10666).
2. D. W. Marquardt, *Journal of the Society for Industrial and Applied
   Mathematics* 11, 431-441 (1963),
   [10.1137/0111030](https://doi.org/10.1137/0111030).
3. J. Orear, *American Journal of Physics* 50, 912-916 (1982),
   [10.1119/1.12972](https://doi.org/10.1119/1.12972).
4. JCGM 101:2008, propagation des distributions par la méthode de Monte-Carlo,
   Bureau international des poids et mesures.
