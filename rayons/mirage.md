# Mirage sur une route

On calcule des rayons lumineux courbés par l'air chaud, et la distance à partir
de laquelle la route semble mouillée. Le script est `mirage.py`.

## Le problème

L'été, l'air est plus chaud au contact de la route. Son indice y est plus
faible, et un rayon qui descend en rasant le sol se redresse. On voit alors le
ciel dans la direction de la route.

L'écart de l'indice à 1 est proportionnel à la densité de l'air, donc à $`1/T`$ à
pression constante, avec $`n - 1`$ = 2,72·10⁻⁴ à 20 °C [1]. On choisit un profil
de température :

```math
T(y) = T_0 + \Delta T\, \mathrm{e}^{-y/\ell} \qquad \Delta T = 30\ \text{K} \qquad \ell = 2\ \text{cm}
```

La surchauffe et l'épaisseur de la couche sont des choix : ce sont elles qu'il
faudrait mesurer.

## L'algorithme

Avec un paramètre $`\sigma`$ bien choisi le long du rayon, l'équation de l'optique
géométrique devient [2] :

```math
\frac{\mathrm{d}^2 \vec r}{\mathrm{d}\sigma^2} = \overrightarrow{\mathrm{grad}} \left( \frac{n^2}{2} \right)
```

C'est l'équation du mouvement d'un point de masse 1, d'énergie potentielle
$`-n^2/2`$. On l'intègre donc comme une trajectoire, avec `solve_ivp`. La fiche
`equations_differentielles.md` du dossier `methodes` explique la tolérance et
les événements.

On suit la lumière à l'envers, de l'œil vers la route : le chemin est le même.

## Le code

L'indice est une simple fonction, que l'on peut remplacer :

```python
def indice(x, y):
    locale = temperature + surchauffe * np.exp(-y / couche)
    return 1 + refraction * temperature / locale
```

`rayon_gradient` en calcule le gradient, et s'arrête au sol ou à une hauteur
donnée.

> [!WARNING]
> Un pas adaptatif peut **sauter une couche mince sans la voir**. Loin du sol, le
> rayon est droit et le pas devient très grand, bien plus que la traversée des
> derniers centimètres. Sans `pas_max = 1`, certains rayons touchent le sol alors
> qu'ils devraient se redresser. Rien ne signale l'erreur.

## Le résultat

![Rayons issus de l'œil, vue d'ensemble et zoom près du sol](figures/mirage.png "Les échelles verticale et horizontale sont très différentes : les rayons sont presque horizontaux")

La baisse d'indice n'est que de 2,5·10⁻⁵, et suffit pourtant. Un rayon incliné
de moins de 7,1 mrad, soit 0,4°, repart vers le ciel. Pour un œil à 1,5 m de
haut, la route semble mouillée au-delà de 210 m environ.

## Les preuves

**Sur ce problème.** Dans des couches horizontales, $`n \cos\alpha`$ se conserve,
où $`\alpha`$ est l'angle avec l'horizontale. On en tire la hauteur minimale, sans
intégrer :

| Angle de départ | Hauteur minimale calculée | Attendue |
| --- | --- | --- |
| 3,554 mrad | 2,923 cm | 2,921 cm |
| 6,397 mrad | 0,461 cm | 0,460 cm |
| 7,036 mrad | 0,047 cm | 0,044 cm |
| 7,178 mrad | touche le sol | touche le sol |

L'angle limite attendu, $`\arccos(n_\text{sol}/n_\text{œil})`$, vaut 7,107 mrad :
les deux derniers rayons l'encadrent.

**Sur un cas exact**, par `rayons_preuves.py` : dans un indice tel que
$`n^2 = n_0^2(1 - g^2 y^2)`$, comme dans certaines fibres optiques, le rayon est
une sinusoïde. L'écart est de 10⁻⁷ avec `rtol = 1e-9`, et de 10 % avec
`rtol = 1e-3`.

## Les limites

- Le profil de température réel n'est pas une exponentielle, et il fluctue : le
  mirage tremble.
- L'optique géométrique suppose que l'indice varie peu sur une longueur d'onde,
  ce qui est très bien vérifié ici.
- Le sol est supposé plat sur des centaines de mètres.

## À adapter

- Un profil mesuré, avec quelques thermomètres près d'une plaque chauffée, et
  une interpolation.
- Un mirage de laboratoire, sur une plaque chaude [3] ou dans une cuve d'eau
  sucrée : changer `indice`, les longueurs et `pas_max`.
- Le mirage supérieur : `surchauffe` négative.

## Bibliographie

1. P. E. Ciddor, *Applied Optics* 35, 1566 (1996),
   [10.1364/AO.35.001566](https://doi.org/10.1364/AO.35.001566). L'indice de
   l'air, selon la température et la longueur d'onde.
2. A. Sharma, D. V. Kumar, A. K. Ghatak, *Applied Optics* 21, 984 (1982),
   [10.1364/AO.21.000984](https://doi.org/10.1364/AO.21.000984). L'équation, et
   une façon de l'intégrer.
3. E. Fabri et al., « Mirage in the laboratory », *American Journal of Physics*
   50, 517-520 (1982), [10.1119/1.12800](https://doi.org/10.1119/1.12800).
4. M. J. Ruiz, « Road mirage angle », *Physics Education* 54, 065009 (2019),
   [10.1088/1361-6552/ab3c28](https://doi.org/10.1088/1361-6552/ab3c28). L'angle
   du mirage sur une route.
5. E. Hecht, *Optique*, 4ᵉ éd., Pearson Education, 2005, ISBN 2-7440-7063-7.
   Un manuel, pour revoir l'optique géométrique.
