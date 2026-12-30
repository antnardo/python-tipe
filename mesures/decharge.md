# Décharge d'un condensateur

On tire une constante de temps, puis une capacité, de vingt mesures de tension,
avec leurs incertitudes. Le script est `decharge.py`.

## Le problème

Un condensateur se décharge dans une résistance $`R`$ = 10,0 kΩ, connue à 0,1 kΩ
près :

```math
U(t) = U_0\, \mathrm{e}^{-t/\tau} \qquad \text{avec} \quad \tau = RC
```

On mesure $`U`$ toutes les 0,4 s, avec une incertitude-type $`u(U)`$ = 0,05 V. On
cherche $`\tau`$, puis $`C`$.

> [!WARNING]
> Les données de `decharge.csv` sont **simulées**, par `fabriquer_donnees.py`,
> avec $`U_0`$ = 5 V et $`\tau`$ = 2,2 s. On sait donc ce qu'il faut retrouver.

## L'algorithme

On cherche les paramètres qui rendent minimale la somme des carrés des **résidus
normalisés** :

```math
\chi^2 = \sum_i \left( \frac{U_i - U(t_i)}{u(U_i)} \right)^2
```

L'exponentielle n'est pas linéaire en $`\tau`$ : il n'y a pas de formule. La
méthode de Levenberg-Marquardt [1, 2] part d'une valeur approchée et descend pas
à pas. C'est ce que fait `curve_fit` de `scipy`.

L'incertitude sur $`C = \tau/R`$ s'obtient par **tirages au sort** (Monte-Carlo) :
on tire dix mille couples $`(\tau, R)`$, et l'on prend l'écart-type des $`C`$ [3].

## Le code

```python
def exponentielle(t, u0, tau):
    return u0 * np.exp(-t / tau)


mesures = lire_csv(dossier / "decharge.csv")
t, tension = mesures["t"], mesures["U"]
resultat = ajuster(exponentielle, t, tension, u_tension, depart)
```

`resultat` contient les paramètres, leurs incertitudes, les résidus et le
$`\chi^2`$ réduit. Les valeurs de départ se lisent sur la courbe.

## Le résultat

![Tension mesurée, exponentielle ajustée et résidus](figures/decharge.png "En bas, les résidus : deux tiers doivent tenir entre -1 et 1")

| Grandeur | Valeur | Incertitude-type |
| --- | --- | --- |
| $`U_0`$ | 4,967 V | 0,036 V |
| $`\tau`$ | 2,211 s | 0,025 s |
| $`C`$ | 221 µF | 3 µF |

Le $`\chi^2`$ réduit, c'est-à-dire $`\chi^2`$ divisé par le nombre de points moins
le nombre de paramètres, vaut 0,94. Il doit être voisin de 1. Les résidus se
répartissent au hasard : le modèle convient.

**Le piège du logarithme.** Tracer $`\ln U`$ et chercher une droite donne ici
$`\tau`$ = 2,06 s, à six incertitudes-types de l'ajustement. Les derniers points,
presque nuls, ont une incertitude énorme sur $`\ln U`$, et comptent pourtant
autant que les autres. Avec la pondération $`u(\ln U) = u(U)/U`$, on retrouve 2,21
s.

## Les preuves

Obtenues par `mesures_preuves.py`.

| Vérification | Attendu | Obtenu |
| --- | --- | --- |
| données de référence du NIST [4], paramètres et incertitudes | valeurs certifiées | écart relatif sous 10⁻⁷ |
| droite pondérée, face aux formules de la régression | pente 3,003159 | 3,003159 |
| 2000 séries simulées : dispersion des résultats | 0,0420 s, l'incertitude annoncée | 0,0421 s |
| vraie valeur à moins d'une incertitude-type | 68 % des séries | 68 % |
| $`\chi^2`$ réduit moyen | 1 | 0,99 |
| 1000 droites, incertitudes sur $`x`$ et $`y`$ : $`\chi^2`$ réduit moyen | 1 | 0,98, et 2,72 si l'on oublie $`u(x)`$ |

La troisième et la quatrième ligne disent ce qu'est une incertitude-type : la
dispersion qu'on aurait en refaisant toute l'expérience.

## Les limites

- L'incertitude sur le temps est négligée ici. Quand elle compte, on la donne à
  `ajuster` par l'argument `u_x` : elle s'ajoute à celle de $`y`$, multipliée par
  la pente [5].
- Un défaut commun à toutes les mesures, comme un zéro mal réglé, ne se voit pas
  dans les résidus et n'est pas dans l'incertitude.
- Un mauvais point de départ peut mener à un mauvais minimum : toujours regarder
  la courbe.
- Si l'incertitude $`u(U)`$ est mal estimée, le $`\chi^2`$ réduit s'éloigne de 1,
  même avec un bon modèle.

## À adapter

- Le fichier : une ligne de titres, une colonne par grandeur. Pour un tableur en
  français, `lire_csv(fichier, separateur=";")` accepte les virgules décimales.
- Le modèle : une fonction dont le premier argument est l'abscisse.
- L'incertitude : un nombre, ou une valeur par point.

## Bibliographie

1. K. Levenberg, *Quarterly of Applied Mathematics* 2, 164-168 (1944),
   [10.1090/qam/10666](https://doi.org/10.1090/qam/10666).
2. D. W. Marquardt, *Journal of the Society for Industrial and Applied
   Mathematics* 11, 431-441 (1963),
   [10.1137/0111030](https://doi.org/10.1137/0111030).
3. BIPM,
   [JCGM 101:2008](https://www.bipm.org/documents/20126/2071204/JCGM_101_2008_E.pdf),
   propagation des distributions par la méthode de Monte-Carlo. Les définitions
   sont dans
   [JCGM 100:2008](https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf).
4. NIST,
   [Statistical Reference Datasets](https://www.itl.nist.gov/div898/strd/), jeu
   Misra1a.
5. J. Orear, « Least squares when both variables have uncertainties », *American
   Journal of Physics* 50, 912-916 (1982),
   [10.1119/1.12972](https://doi.org/10.1119/1.12972).
