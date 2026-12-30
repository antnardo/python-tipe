# Bobines de Helmholtz

On calcule le champ magnétique de deux bobines, et la zone où il est uniforme.
Le script est `helmholtz.py`, les fonctions sont dans `champs.py`.

## Le problème

Deux bobines de même axe, de rayon $`R`$ = 15 cm et de $`N`$ = 100 spires, sont
parcourues par le même courant de 1 A. On veut un champ uniforme pour une
expérience. À quelle distance les placer, et de quelle place dispose-t-on ?

## L'algorithme

La loi de Biot et Savart donne le champ d'un circuit par une intégrale le long
du fil. On remplace le circuit par une ligne brisée, dont chaque segment droit a
un champ connu exactement [1]. En notant $`\vec r_1`$ et $`\vec r_2`$ les vecteurs
qui vont des extrémités du segment au point étudié :

```math
\vec B = \frac{\mu_0 I}{4\pi} \, \frac{r_1 + r_2}{r_1 r_2 (r_1 r_2 + \vec r_1 \cdot \vec r_2)} \, \vec r_1 \wedge \vec r_2
```

La seule approximation est donc la forme du fil. Pour une spire, on prend un
polygone de 200 côtés, un peu plus grand que le cercle pour avoir **la même
aire**. Loin de la spire, seul compte son moment magnétique, proportionnel à
l'aire.

## Le code

```python
for debut, fin in zip(sommets[:-1], sommets[1:], strict=True):
    vers_debut, vers_fin = points - debut, points - fin
    r1 = np.linalg.norm(vers_debut, axis=-1)
    r2 = np.linalg.norm(vers_fin, axis=-1)
    denominateur = r1 * r2 * (r1 * r2 + np.sum(vers_debut * vers_fin, axis=-1))
    facteur = K_BIOT * courant * (r1 + r2) / denominateur
    b += facteur[..., None] * np.cross(vers_debut, vers_fin)
```

La boucle porte sur les segments, et chaque tour traite tous les points à la
fois. Un circuit de forme quelconque se décrit par la liste de ses sommets.

## Le résultat

![Champ sur l'axe pour trois écartements, et carte de la zone uniforme](figures/helmholtz.png "À droite, en vert foncé, le champ vaut celui du centre à 1 % près")

Le champ au centre vaut 0,60 mT. L'écartement change surtout son uniformité :

| Écart entre les bobines | Longueur, sur l'axe, où le champ varie de moins de 1 % |
| --- | --- |
| 0,8 $`R`$ | 4,6 cm |
| $`R`$ | 9,4 cm |
| 1,2 $`R`$ | 5,2 cm |

À l'écart $`R`$, la dérivée seconde du champ s'annule au centre : c'est le choix
de Helmholtz. La zone utile est une étoile d'environ 10 cm.

## Les preuves

| Vérification | Résultat |
| --- | --- |
| Champ au centre, face à $`(4/5)^{3/2} \mu_0 N I / R`$ | 0,5995 mT dans les deux cas |
| Axe d'une spire, 50, 100, 200 segments | écart 5·10⁻⁷, 3·10⁻⁸, 2·10⁻⁹ |
| Fil très long, face à $`\mu_0 I / 2\pi r`$ | écart inférieur à 10⁻⁶ |
| Théorème d'Ampère, contour autour du fil | 1,000000 fois $`\mu_0 I`$ |
| Théorème d'Ampère, contour à côté du fil | 5·10⁻¹⁸ fois $`\mu_0 I`$ |

## Les limites

- Chaque bobine est réduite à **une seule spire** parcourue par $`N I`$. Pour une
  bobine épaisse, on additionne des spires de rayons et de cotes différents.
- **Près du fil**, à moins d'une longueur de segment, le polygone se voit. Sur
  le fil, le champ diverge.
- **Aucun matériau magnétique** : un noyau de fer change tout, et demande un
  calcul par éléments finis.
- Le courant est permanent, ou varie lentement.

## À adapter

- Un solénoïde : une liste de spires, ou une hélice décrite par ses sommets.
- Des bobines en opposition : changer le signe d'un courant donne un champ nul
  au centre et un gradient uniforme.
- Une comparaison à des mesures : relever le champ sur l'axe au teslamètre, et
  ajuster $`R`$ et $`N I`$ avec le dossier `mesures`.
- Une particule chargée dans ce champ : une force $`q \vec v \wedge \vec B`$ dans
  le dossier `trajectoire`.

## Bibliographie

1. J. D. Hanson, S. P. Hirshman, « Compact expressions for the Biot-Savart
   fields of a filamentary segment », *Physics of Plasmas* 9, 4410-4412 (2002),
   [10.1063/1.1507589](https://doi.org/10.1063/1.1507589). La formule du
   segment.
2. D. J. Griffiths, *Introduction to Electrodynamics*, 4ᵉ éd., Cambridge
   University Press, 2017,
   [10.1017/9781108333511](https://doi.org/10.1017/9781108333511). La loi de
   Biot et Savart, et le champ d'une spire.
