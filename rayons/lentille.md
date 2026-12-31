# Aberration sphérique d'une lentille

On trace des rayons exacts à travers une lentille épaisse, et l'on voit qu'elle
n'a pas un foyer, mais plusieurs. Le script est `lentille.py`.

## Le problème

Une lentille plan-convexe en verre BK7, d'indice $`n`$ = 1,5168 [1], a une face
bombée de rayon $`R`$ = 51,68 mm. Près de l'axe, sa distance focale vaut
$`f = R/(n-1)`$ = 100 mm. Les rayons éloignés de l'axe convergent plus près :
c'est l'aberration sphérique. Dans quel sens faut-il placer la lentille ?

## L'algorithme

Un rayon est un point $`\vec p`$ et une direction unitaire $`\vec u`$. À chaque
surface [2] :

1. on cherche le point d'impact, en résolvant une équation du second degré ;
2. on calcule la normale $`\vec N`$, tournée vers le rayon ;
3. on applique la loi de Snell-Descartes, écrite avec des vecteurs :

```math
\vec u\,' = \frac{n_1}{n_2} \vec u + \left( \frac{n_1}{n_2} \cos i_1 - \cos i_2 \right) \vec N
```

Il n'y a aucun angle à orienter, et aucune approximation : ni petits angles, ni
lentille mince. Si $`\cos^2 i_2`$ est négatif, la réflexion est totale.

## Le code

Une lentille est une liste de surfaces, dans l'ordre où la lumière les
rencontre :

```python
"face bombée vers la source": [
    Surface(0, rayon, n, demi_hauteur),
    Surface(epaisseur, np.inf, 1.0, demi_hauteur),
],
```

Chaque surface donne son abscisse, son rayon de courbure (positif si le centre
est après elle, `np.inf` si elle est plane), l'indice du milieu qui suit et sa
demi-hauteur. Un miroir a pour indice `None`.

## Le résultat

![Rayons à travers la lentille dans ses deux sens, zoom au foyer et aberration](figures/lentille.png "Le même verre, deux fois : la face bombée vers la source donne un foyer bien plus net")

Écart entre le foyer d'un rayon à la hauteur $`h`$ et celui des rayons proches de
l'axe :

| Sens | $`h`$ = 5 mm | $`h`$ = 10 mm | $`h`$ = 15 mm |
| --- | --- | --- | --- |
| face plane vers la source | −1,08 mm | −4,38 mm | −10,09 mm |
| face bombée vers la source | −0,27 mm | −1,09 mm | −2,50 mm |

L'aberration croît comme $`h^2`$, et elle est quatre fois plus faible quand la
face bombée regarde la source. La déviation se partage alors entre les deux
faces, au lieu de se faire toute à la dernière.

## Les preuves

Obtenues par `rayons_preuves.py`.

| Vérification | Attendu | Obtenu |
| --- | --- | --- |
| $`n_1 \sin i_1 = n_2 \sin i_2`$, 1000 rayons au hasard | égalité | écart de 2·10⁻¹⁶ |
| réflexion totale | quand $`n_1 \sin i_1 > n_2`$ | toujours |
| foyer près de l'axe, $`n`$ = 1,5 et $`R`$ = 1 | 2 | 1,99978 à $`h`$ = 0,01 |
| aberration, face plane vers la source | $`-2{,}25\,h^2`$ | $`-2{,}2501\,h^2`$ |
| foyer d'un miroir concave, $`h`$ = 0,3 | 0,4758575816 | 0,4758575816 |

## Les limites

- Une seule couleur : l'indice dépend de la longueur d'onde, d'où une aberration
  chromatique que l'on peut ajouter.
- Le calcul se fait dans un plan qui contient l'axe. Un rayon quelconque demande
  la 3D, avec les mêmes formules : c'est ce que fait `rayons3d.py`.
- La diffraction est ignorée. Un foyer parfaitement ponctuel n'existe pas.

## À adapter

- Une autre lentille, un doublet, un télescope : une liste de surfaces.
- Une source proche : partir d'un même point, avec des directions différentes.
- L'aberration chromatique : refaire le tracé avec l'indice de chaque couleur.

## Bibliographie

1. Schott, verre N-BK7, indice à 588 nm, d'après la base
   [refractiveindex.info](https://refractiveindex.info/?shelf=specs&book=SCHOTT-optical&page=N-BK7).
2. G. H. Spencer, M. V. R. K. Murty, « General ray-tracing procedure », *Journal
   of the Optical Society of America* 52, 672 (1962),
   [10.1364/JOSA.52.000672](https://doi.org/10.1364/JOSA.52.000672).
   L'algorithme.
3. E. Hecht, *Optique*, 4ᵉ éd., Pearson Education, 2005, ISBN 2-7440-7063-7.
   Un manuel, pour revoir l'optique géométrique.
