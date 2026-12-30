# Calculs longs

On mesure la durée d'un calcul, on suit sa progression, on garde ses résultats.

## Mesurer une durée

`time.perf_counter` donne un instant. La différence de deux instants est une
durée :

```python
import time

import numpy as np

debut = time.perf_counter()
total = sum(i**2 for i in range(1_000_000))
duree = time.perf_counter() - debut
print(f"{duree:.2f} s")
```

Un calcul très court se mesure en le répétant, avec `timeit` :

```python
import timeit

x = np.linspace(0, 1, 10_000)


def avec_boucle():
    return [valeur**2 for valeur in x]


def sans_boucle():
    return x**2


for fonction in (avec_boucle, sans_boucle):
    durees = timeit.repeat(fonction, number=100, repeat=5)
    print(f"{fonction.__name__:<12} {1e6 * min(durees) / 100:.1f} µs")
```

La version sans boucle est des centaines de fois plus rapide. On garde le
**minimum** des répétitions : les autres sont ralenties par le reste de
l'ordinateur.

## Prévoir la durée

Avant un long calcul, on en fait un petit, et l'on extrapole. Il faut savoir
comment la durée dépend de la taille : si l'on double le nombre d'objets d'une
simulation où chacun agit sur tous les autres, elle est multipliée par 4. Pour
une grille à trois dimensions, diviser la maille par 2 multiplie par 8 le nombre
de points, et souvent aussi le nombre de pas de temps.

On n'accélère un programme qu'**après** l'avoir vérifié. On garde la version
lente et simple, pour comparer.

## Suivre la progression

Le module `tqdm` (à installer : `pip install tqdm`) affiche une barre et une
estimation du temps restant. Il suffit d'entourer ce que parcourt la boucle :

```py
from tqdm import tqdm

for i in tqdm(range(1000)):
    un_pas_de_calcul(i)
```

Sans rien installer, on affiche une ligne de temps en temps :

```python
pas = 5000
for i in range(pas):
    if i % 1000 == 0:
        print(f"{100 * i / pas:.0f} %")
```

```text
0 %
20 %
40 %
60 %
80 %
```

## Garder les résultats

On sépare le calcul du tracé : refaire dix fois une figure ne doit pas demander
de refaire dix fois le calcul.

```python
from pathlib import Path

sauvegarde = Path("resultat.npz")
if sauvegarde.exists():
    donnees = np.load(sauvegarde)
else:
    t = np.linspace(0, 1, 5)
    donnees = {"t": t, "y": t**2, "pas": 0.25}
    np.savez(sauvegarde, **donnees)
print(donnees["y"])
```

```text
[0.     0.0625 0.25   0.5625 1.    ]
```

> [!WARNING]
> Si l'on change un paramètre, il faut effacer la sauvegarde. Sinon, le programme
> relit l'ancien résultat sans rien dire. On enregistre donc aussi les paramètres,
> comme `pas` ici, et on les met dans le nom du fichier.

## Tenir un journal

Pour un calcul lancé la nuit, `print` ne suffit pas : on veut une trace, avec
l'heure. Le module `logging` écrit dans un fichier :

```python
import logging

logging.basicConfig(
    filename="calcul.log",
    level=logging.INFO,
    format="{asctime} {levelname} {message}",
    style="{",
    encoding="utf-8",
    force=True,
)
logging.info("Départ, pas = %s s", 0.25)
logging.warning("L'énergie a varié de %s %%", 2)
lignes = Path("calcul.log").read_text(encoding="utf-8").splitlines()
print(len(lignes), lignes[1].split(" ", 2)[2])
```

```text
2 WARNING L'énergie a varié de 2 %
```

Les niveaux sont, par gravité croissante, `debug`, `info`, `warning`, `error` et
`critical`. Avec `level=logging.INFO`, les messages `debug` ne sont pas écrits.

## Bibliographie

1. [timeit](https://docs.python.org/fr/3/library/timeit.html), documentation
   officielle de Python.
2. [logging : tutoriel](https://docs.python.org/fr/3/howto/logging.html),
   documentation officielle de Python.
3. [tqdm](https://github.com/tqdm/tqdm), documentation du module.
