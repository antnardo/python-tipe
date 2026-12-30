# Graphiques avec Matplotlib

Matplotlib trace les courbes, et les enregistre dans un format imprimable. Cette
fiche va de la première courbe à la figure d'un exposé.

## L'essentiel

Une figure présentable a toujours :

- un nom **et une unité** sur chaque axe ;
- une légende dès qu'il y a deux courbes ;
- des **points** pour des mesures, avec leurs barres d'incertitude, et un
  **trait** pour un modèle ;
- des caractères lisibles à la taille où elle sera projetée.

## Première courbe

```python
import matplotlib.pyplot as plt
import numpy as np

t = np.linspace(0, 10, 200)
fig, axe = plt.subplots()
axe.plot(t, np.sin(t))
axe.set_xlabel("t (s)")
axe.set_ylabel("x (cm)")
plt.show()
```

![Une sinusoïde, avec le nom et l'unité des axes](figures/graphique_premier.png "Le minimum acceptable")

`fig` est la feuille, `axe` le graphique posé dessus. On rencontre aussi la
forme courte `plt.plot(...)`, `plt.xlabel(...)`, qui agit sur le graphique en
cours. Elle convient pour un essai. Avec plusieurs graphiques, passer par `axe`
évite les erreurs.

`plt.show()` ouvre une fenêtre et, dans un script, **attend qu'on la ferme**. On
l'écrit donc une seule fois, à la fin.

## Plusieurs courbes

```python
fig, axe = plt.subplots(layout="constrained")
axe.plot(t, np.sin(t), label="sans frottement")
axe.plot(t, np.exp(-t / 5) * np.sin(t), "--", color="tab:red", label="amorti")
axe.set(xlabel="t (s)", ylabel="x (cm)", xlim=(0, 10), title="Oscillations")
axe.legend()
axe.grid(alpha=0.3)
plt.show()
```

![Deux courbes avec leur légende](figures/graphique_plusieurs.png "Les étiquettes données à plot font la légende")

L'option `layout="constrained"` ajuste les marges, pour que rien ne soit coupé.

| Réglage | Valeurs courantes |
| --- | --- |
| `color` | `"tab:blue"`, `"tab:red"`, `"black"`, `"gray"` |
| `linestyle` | `"-"` plein, `"--"` tirets, `":"` pointillés, `"-."` mixte, `""` aucun |
| `marker` | `"o"` rond, `"+"` croix, `"x"`, `"s"` carré, `"D"` losange |
| `linewidth`, `markersize` | un nombre de points |

La forme courte `"ro--"` réunit couleur, marqueur et trait.

## Mesures et incertitudes

```python
hasard = np.random.default_rng(1)
x = np.linspace(0.5, 4, 8)
u_x, u_y = 0.05, 0.08
y = 2 * np.exp(-x / 2) + hasard.normal(0, u_y, len(x))

fig, axe = plt.subplots(layout="constrained")
axe.errorbar(x, y, yerr=u_y, xerr=u_x, fmt="k.", capsize=2, label="mesures")
fin = np.linspace(0.3, 4.2, 200)
axe.plot(fin, 2 * np.exp(-fin / 2), label="modèle")
axe.set(xlabel="x (mm)", ylabel="U (V)")
axe.legend()
plt.show()
```

![Points de mesure avec barres d'incertitude, et modèle en trait plein](figures/graphique_incertitudes.png "Des points pour les mesures, un trait pour le modèle")

On ne relie pas des mesures par un trait : il affirmerait quelque chose entre
les points. Une incertitude propre à chaque point se donne par un tableau. La
légende dit si les barres représentent une incertitude-type ou deux.

## Échelles logarithmiques

```python
f = np.logspace(1, 5, 200)
gain = 1 / np.sqrt(1 + (f / 1e3) ** 2)
fig, (gauche, droite) = plt.subplots(1, 2, figsize=(9, 3.5), layout="constrained")
gauche.plot(f, gain)
droite.loglog(f, gain)
for axe in (gauche, droite):
    axe.set(xlabel="f (Hz)", ylabel="gain")
    axe.grid(alpha=0.3)
plt.show()
```

![Le même filtre en échelles linéaires et logarithmiques](figures/graphique_logarithme.png "À droite, la pente -1 du filtre apparaît")

En échelles logarithmiques, une loi de puissance devient une droite, dont la
pente est l'exposant. Pour une seule échelle : `semilogx`, `semilogy`, ou
`axe.set_xscale("log")`. `subplots(1, 2)` crée une ligne et deux colonnes de
graphiques.

## Histogramme

```python
tirages = hasard.normal(0, 1, 5000)
fig, axe = plt.subplots(layout="constrained")
axe.hist(tirages, bins=40, density=True, alpha=0.5, label="5000 tirages")
u = np.linspace(-4, 4, 200)
axe.plot(u, np.exp(-(u**2) / 2) / np.sqrt(2 * np.pi), "k", label="loi normale")
axe.set(xlabel="x", ylabel="densité de probabilité")
axe.legend()
plt.show()
```

![Histogramme de tirages gaussiens et loi normale](figures/graphique_histogramme.png "Avec density=True, l'aire vaut 1 et la comparaison à une loi est directe")

## Fonctions de deux variables

```python
x = np.linspace(-2, 2, 100)
y = np.linspace(-1.5, 1.5, 80)
x2, y2 = np.meshgrid(x, y)
v = 1 / np.hypot(x2 + 1, y2) - 1 / np.hypot(x2 - 1, y2)

fig, axe = plt.subplots(layout="constrained")
image = axe.pcolormesh(x, y, v, cmap="RdBu_r", vmin=-3, vmax=3)
fig.colorbar(image, label="V (V)")
axe.contour(x, y, v, np.arange(-2.5, 3, 0.5), colors="black", linewidths=0.6)
ey, ex = np.gradient(-v, y, x)
axe.streamplot(x, y, ex, ey, color="gray", density=0.8, linewidth=0.6)
axe.set(xlabel="x (m)", ylabel="y (m)", aspect="equal")
plt.show()
```

![Potentiel d'un doublet de charges, équipotentielles et lignes de champ](figures/graphique_carte.png "Couleurs pour le potentiel, traits noirs pour les équipotentielles")

- **La barre de couleurs** est obligatoire : sans elle, la carte n'a pas
  d'unité.
- **L'échelle de couleurs** : `RdBu_r` pour une grandeur signée, centrée sur 0 ;
  `viridis` pour une grandeur positive. On évite `jet`, qui crée de faux
  contours.
- **L'ordre des indices** : `v[i, j]` est la valeur en `y[i]` et `x[j]`. Le
  gradient rend donc d'abord la dérivée selon `y`.
- **`aspect="equal"`** : un mètre a la même longueur sur les deux axes. Sans
  lui, les lignes de champ ne sont plus perpendiculaires aux équipotentielles.

## Surface en trois dimensions

```python
fig = plt.figure(layout="constrained")
axe = fig.add_subplot(projection="3d")
z = np.sinc(np.hypot(x2, y2) * 2)
surface = axe.plot_surface(x2, y2, z, cmap="viridis", rcount=80, ccount=80)
fig.colorbar(surface, shrink=0.6, label="amplitude")
axe.set(xlabel="x (cm)", ylabel="y (cm)")
axe.view_init(elev=35, azim=-60)  # angles de vue, en degrés
plt.show()
```

![Surface colorée en trois dimensions](figures/graphique_surface.png "Belle à l'écran, mais on n'y lit aucune valeur")

Une surface cache une partie d'elle-même. Pour lire des valeurs, une carte ou
quelques coupes valent mieux.

## Annotations

```python
theta = np.linspace(-np.pi, np.pi, 300)
fig, axe = plt.subplots(layout="constrained")
axe.plot(theta, 1 - np.cos(theta))
axe.set_xticks([-np.pi, 0, np.pi], [r"$-\pi$", "0", r"$\pi$"])
axe.set(xlabel=r"$\theta$ (rad)", ylabel=r"$E_p / mg\ell$")
axe.annotate(
    "équilibre stable",
    xy=(0, 0),
    xytext=(0, 0.8),
    ha="center",
    arrowprops={"arrowstyle": "->"},
)
axe.axhline(2, color="gray", linestyle=":")
plt.show()
```

![Énergie potentielle d'un pendule, annotée](figures/graphique_annotations.png "Des graduations choisies et une flèche")

Les formules s'écrivent entre dollars, dans une chaîne précédée de `r`. Sans ce
`r`, Python lit `\t` dans `"$\theta$"` comme une tabulation.

## Enregistrement

```python
fig, axe = plt.subplots(figsize=(6, 4), layout="constrained")  # en pouces
axe.plot(t, np.cos(t))
fig.savefig("figure.pdf")
fig.savefig("figure.png", dpi=200)
```

- **PDF** pour un document ou des diapositives : les traits restent nets à toute
  taille.
- **PNG** pour une carte de couleurs ou une page web.
- `savefig` s'écrit **avant** `plt.show()` : après, la fenêtre est fermée et la
  figure peut être vide.

Pour un exposé, on règle la taille plutôt que les caractères : une figure de 6
pouces sur 4, agrandie à toute la diapositive, a des caractères lisibles. Pour
tout grossir d'un coup : `plt.rcParams["font.size"] = 14`, en tête du script.

## Bibliographie

1. [Matplotlib : quick start guide](https://matplotlib.org/stable/users/explain/quick_start.html),
   documentation officielle. La
   [galerie](https://matplotlib.org/stable/gallery/) donne un code pour chaque
   type de figure.
2. J. D. Hunter, « Matplotlib : a 2D graphics environment », *Computing in
   Science & Engineering* 9, 90-95 (2007),
   [10.1109/MCSE.2007.55](https://doi.org/10.1109/MCSE.2007.55).
3. N. P. Rougier, M. Droettboom, P. E. Bourne, « Ten simple rules for better
   figures », *PLOS Computational Biology* 10, e1003833 (2014),
   [10.1371/journal.pcbi.1003833](https://doi.org/10.1371/journal.pcbi.1003833).
   En accès libre, court et utile.
