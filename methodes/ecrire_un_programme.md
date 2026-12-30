# Écrire un programme

Un programme de TIPE est lu, modifié et présenté au jury. Il doit donc être
clair, et surtout **vérifié**.

## Structure

```python
"""Chute d'une bille dans l'air : durée et vitesse d'impact."""

import numpy as np

# ---------- Paramètres ----------
masse = 2.7e-3  # kg
rayon = 20e-3  # m
hauteur = 10  # m
g, rho, cx = 9.81, 1.2, 0.45  # m/s², kg/m³, sans unité


# ---------- Fonctions ----------
def vitesse_limite(masse, rayon, cx=0.45, rho=1.2, g=9.81):
    """Vitesse limite (m/s) d'une sphère en chute dans un fluide."""
    return np.sqrt(2 * masse * g / (rho * np.pi * rayon**2 * cx))


def impact(hauteur, limite, g=9.81):
    """Durée de chute (s) et vitesse à l'arrivée (m/s), sans vitesse initiale."""
    duree = limite / g * np.arccosh(np.exp(g * hauteur / limite**2))
    return duree, limite * np.tanh(g * duree / limite)


# ---------- Calcul ----------
limite = vitesse_limite(masse, rayon, cx, rho, g)
duree, vitesse = impact(hauteur, limite, g)
print(f"vitesse limite {limite:.1f} m/s, durée {duree:.2f} s, impact {vitesse:.1f} m/s")
```

```text
vitesse limite 8.8 m/s, durée 1.74 s, impact 8.5 m/s
```

- **Les paramètres en tête**, avec leurs unités. Aucune valeur ne traîne dans
  une formule.
- **Une fonction par tâche**, qui reçoit ses données et renvoie son résultat.
  Elle ne trace rien et n'affiche rien : on peut donc la vérifier.
- **Une docstring** par fonction : ce qu'elle calcule, avec les unités.
- **Tout en unités SI** à l'intérieur ; les conversions se font à la lecture et
  à l'affichage.

## Nommer et commenter

- Un nom dit ce que contient la variable : `rayon`, pas `r2` ni `truc`. Un
  symbole court est acceptable quand il est celui de la formule.
- Un commentaire dit **pourquoi**, pas ce que la ligne fait déjà lire :
  `# le premier point est faux, le capteur s'initialise`.
- La source d'une formule s'écrit à côté d'elle.

Un outil comme [ruff](https://docs.astral.sh/ruff/) met le code en forme et
signale les variables inutilisées ou les noms inconnus. Les règles d'écriture
communes sont dans la PEP 8 [1].

## Valider par étapes

On n'écrit pas deux cents lignes avant le premier essai. Après chaque fonction,
on vérifie un cas dont on connaît la réponse, avec `assert` : le programme
s'arrête si la condition est fausse.

```python
# Sans air, ou de très peu haut : chute libre
duree, vitesse = impact(0.01, limite)
assert abs(duree / np.sqrt(2 * 0.01 / g) - 1) < 1e-3
# De très haut : vitesse limite
assert abs(impact(1000, limite)[1] / limite - 1) < 1e-6
# Une masse 4 fois plus grande tombe 2 fois plus vite
assert abs(vitesse_limite(4 * masse, rayon) / limite - 2) < 1e-12
print("vérifications passées")
```

```text
vérifications passées
```

Les vérifications habituelles :

- un **cas limite**, où la solution est connue ;
- une **grandeur conservée** ;
- un calcul **plus fin** : deux fois plus de points ne doivent rien changer ;
- un **ordre de grandeur** fait à la main ;
- une **autre méthode**, ou un résultat publié.

Elles se gardent dans un fichier à part, que l'on relance après chaque
changement. C'est le rôle des fichiers `_preuves.py`.

## Chercher une erreur

1. Lire **la dernière ligne** du message, puis remonter jusqu'à la première
   ligne de son propre fichier.
2. Afficher les valeurs suspectes, avec leur nom et leur taille :
   `print(f"{x.shape = }")`.
3. Retirer tout ce qui n'est pas nécessaire à l'erreur. Ce **plus petit exemple
   qui échoue** montre souvent la cause. C'est aussi lui qu'il faut montrer
   quand on demande de l'aide, avec le message complet.

```python
import traceback

try:
    np.zeros(3) + np.zeros(4)
except ValueError:
    print(traceback.format_exc().splitlines()[-1])
```

```text
ValueError: operands could not be broadcast together with shapes (3,) (4,)
```

## Quand utiliser une classe

Une fonction suffit presque toujours. Une classe devient utile quand les mêmes
données passent à toutes les fonctions. Pour seulement regrouper des valeurs,
une `dataclass` :

```python
from dataclasses import dataclass


@dataclass
class Bille:
    """Une sphère pleine homogène, en unités SI."""

    rayon: float
    masse_volumique: float

    @property
    def masse(self):
        return 4 / 3 * np.pi * self.rayon**3 * self.masse_volumique


acier = Bille(rayon=5e-3, masse_volumique=7800)
print(acier)
print(f"{1e3 * acier.masse:.2f} g")
```

```text
Bille(rayon=0.005, masse_volumique=7800)
4.08 g
```

## Garder les versions

On garde chaque version qui marche, par [git](https://git-scm.com/book/fr/v2)
ou, à défaut, par une copie datée. On note avec chaque figure le programme et
les paramètres qui l'ont produite.

## Bibliographie

1. G. van Rossum, B. Warsaw, A. Coghlan,
   [PEP 8 : style guide for Python code](https://peps.python.org/pep-0008/),
   2001.
2. G. Wilson et al., « Good enough practices in scientific computing », *PLOS
   Computational Biology* 13, e1005510 (2017),
   [10.1371/journal.pcbi.1005510](https://doi.org/10.1371/journal.pcbi.1005510).
   En accès libre.
