# Vitesse limite et choix d'un modèle

On ajuste deux lois de frottement à une même chute, et les résidus disent
laquelle rejeter. Le script est `vitesse_limite.py`.

## Le problème

Un objet léger, comme un filtre à café, tombe et atteint vite sa vitesse limite
$`V`$. Le frottement est-il proportionnel à $`v`$ ou à $`v^2`$ ? Avec $`t_0`$ l'instant
du lâcher, la hauteur de chute vaut, dans chaque cas :

```math
z = \frac{V^2}{g} \ln\cosh\frac{g(t - t_0)}{V} \quad \text{(en } v^2 \text{)} \qquad z = V\left[t - t_0 - \frac{V}{g}\left(1 - \mathrm{e}^{-g(t-t_0)/V}\right)\right] \quad \text{(en } v \text{)}
```

Les deux lois ont les mêmes paramètres, $`V`$ et $`t_0`$. On pointe l'objet sur une
vidéo à 30 images par seconde, à 5 mm près.

> [!WARNING]
> Les données de `chute.csv` sont **simulées**, par `fabriquer_donnees.py`, avec
> un frottement en $`v^2`$, $`V`$ = 1,5 m/s et $`t_0`$ = 0,05 s.

## L'algorithme

C'est celui du billet sur la décharge du condensateur : moindres carrés
pondérés, par la méthode de Levenberg-Marquardt [1]. On compare ensuite les deux
ajustements par leurs résidus et leur $`\chi^2`$ réduit, noté $`\chi^2_r`$.

Avec $`N`$ points et $`p`$ paramètres, un bon modèle donne $`\chi^2_r`$ voisin de 1, à
$`\sqrt{2/(N-p)}`$ près. Ici, $`N`$ = 30 et $`p`$ = 2 : 1 ± 0,27.

## Le code

```python
modeles = {"frottement en v²": quadratique, "frottement en v": lineaire}
courbes = {}
for nom, modele in modeles.items():
    resultat = ajuster(modele, t, z, u_z, depart)
    courbes[nom] = (modele, resultat)
```

L'instant du lâcher est un paramètre ajusté, pas une valeur lue sur la vidéo :
le lâcher tombe entre deux images.

## Le résultat

![Hauteur de chute, deux modèles et leurs résidus](figures/vitesse_limite.png "En haut, les deux courbes semblent bonnes ; en bas, une seule l'est")

| Modèle | $`V`$ | $`t_0`$ | $`\chi^2_r`$ |
| --- | --- | --- | --- |
| en $`v^2`$ | 1,502 ± 0,004 m/s | 0,052 ± 0,001 s | 0,71 |
| en $`v`$ | 1,557 ± 0,005 m/s | 0,024 ± 0,001 s | 3,07 |

Sur la courbe du haut, les deux modèles se valent. Les résidus tranchent : ceux
du frottement en $`v`$ dessinent une vague au lieu de se répartir au hasard, et
$`\chi^2_r`$ est à huit écarts-types de 1. Ce modèle est rejeté.

Son incertitude sur $`V`$ est pourtant petite. **Une petite incertitude ne prouve
pas que le modèle est bon.**

## Les preuves

Les vérifications de `mesures.py` sont dans le billet sur la décharge. Ici, une
seule s'ajoute : le bon modèle retrouve les valeurs qui ont servi à fabriquer
les données, à deux incertitudes-types près.

## Les limites

- Un bon $`\chi^2`$ ne prouve pas un modèle, il ne le rejette pas. Un autre modèle
  peut convenir aussi bien.
- Le verdict dépend de $`u(z)`$. Avec un pointage à 2 cm près, les deux lois
  passeraient.
- La vidéo a ses propres défauts : la perspective, l'échelle, le flou.
- La poussée d'Archimède et l'air entraîné sont négligés.

## À adapter

- Une expérience réelle : lâcher un, puis plusieurs filtres empilés. La vitesse
  limite croît comme $`\sqrt{m}`$ si le frottement est en $`v^2`$, comme $`m`$ s'il
  est en $`v`$.
- Les modèles du dictionnaire `modeles` : on peut en comparer plus de deux.

## Bibliographie

1. D. W. Marquardt, *Journal of the Society for Industrial and Applied
   Mathematics* 11, 431-441 (1963),
   [10.1137/0111030](https://doi.org/10.1137/0111030).
2. S. Witkov, K. Zengel, *Chi-Squared Data Analysis and Model Testing for
   Beginners*, Oxford University Press, 2019, chap. 6, sur la chute de filtres à
   café,
   [10.1093/oso/9780198847144.003.0006](https://doi.org/10.1093/oso/9780198847144.003.0006).
3. R. A. Young, « Improving the data analysis for falling coffee filters », *The
   Physics Teacher* 39, 398-400 (2001),
   [10.1119/1.1416306](https://doi.org/10.1119/1.1416306).
