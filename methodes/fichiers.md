# Fichiers, chemins et texte

On lit et on écrit des données sans se tromper de dossier, d'encodage ni de
séparateur.

## Chemins

Un chemin se manipule avec `pathlib`, qui marche de la même façon sous Windows,
macOS et Linux. L'opérateur `/` assemble les morceaux.

```python
from pathlib import Path

dossier = Path("mesures")
dossier.mkdir(exist_ok=True)  # pas d'erreur s'il existe déjà
fichier = dossier / "essai_1.txt"
print(fichier.name, fichier.stem, fichier.suffix, fichier.parent)
print(fichier.exists(), fichier.with_suffix(".csv").name)
```

```text
essai_1.txt essai_1 .txt mesures
False essai_1.csv
```

Un chemin **relatif** part du dossier d'où l'on lance Python, et non de celui du
script. C'est la cause la plus fréquente de l'erreur `FileNotFoundError`. `.`
désigne ce dossier, `..` son parent, et `Path.cwd()` dit lequel c'est. Pour un
fichier rangé à côté du script, on écrit :

```py
donnees = Path(__file__).parent / "mesures.csv"
```

Dans un nom de fichier, on évite les accents, les espaces et les majuscules :
Linux distingue `Essai.txt` de `essai.txt`, Windows et macOS en général non.

## Lire et écrire du texte

```python
fichier.write_text("Première série\nT = 20,5 °C\n", encoding="utf-8")
print(fichier.read_text(encoding="utf-8"))

with open(fichier, "a", encoding="utf-8") as f:  # "a" ajoute à la fin
    f.write("T = 21,0 °C\n")

with open(fichier, encoding="utf-8") as f:
    for ligne in f:
        print(ligne.strip())
```

```text
Première série
T = 20,5 °C

Première série
T = 20,5 °C
T = 21,0 °C
```

Le bloc `with` ferme le fichier même en cas d'erreur. Les modes sont `"r"` pour
lire, `"w"` pour écrire et `"a"` pour ajouter.

> [!WARNING]
> Le mode `"w"`, comme `write_text`, **efface** le contenu d'un fichier existant,
> sans rien demander. On garde les mesures brutes dans un fichier que le programme
> ne fait que lire.

## Encodage

Un fichier ne contient que des octets. L'**encodage** est la table qui les
traduit en caractères. Lire avec la mauvaise table donne des accents faux :

```python
octets = "é".encode("utf-8")
print(octets, octets.decode("latin-1"))
```

```text
b'\xc3\xa9' Ã©
```

Unicode donne un numéro à chaque caractère. UTF-8 code ce numéro sur un à quatre
octets : un seul pour les 128 caractères ASCII, sans accent. On précise toujours
`encoding="utf-8"`. Si un fichier de Windows résiste, on essaie `"cp1252"` ;
s'il commence par un caractère bizarre, `"utf-8-sig"`.

Les fins de ligne diffèrent aussi : `\n` sous macOS et Linux, `\r\n` sous
Windows. Ouvert en mode texte, un fichier est lu avec `\n` partout.

## Fichiers CSV

Un fichier CSV est un texte : une ligne par ligne du tableau, un séparateur
entre les colonnes. Un tableur réglé en français met un point-virgule, et une
**virgule décimale**.

```python
Path("tableur.csv").write_text("t (s);U (V)\n0,0;5,02\n0,5;3,98\n1,0;3,21\n")

import numpy as np

texte = Path("tableur.csv").read_text(encoding="utf-8-sig").replace(",", ".")
t, u = np.loadtxt(texte.splitlines(), delimiter=";", skiprows=1, unpack=True)
print(t, u)
```

```text
[0.  0.5 1. ] [5.02 3.98 3.21]
```

La fonction `lire_csv` du dossier `mesures` fait la même chose et garde les
titres des colonnes. Pour un tableau avec du texte ou des dates, il y a
`pandas.read_csv`, qui accepte `sep=";"` et `decimal=","`. Un classeur de
tableur se convertit d'abord en CSV, par « Enregistrer sous ».

## Parcourir un dossier

```python
for i in range(1, 4):
    np.savetxt(dossier / f"serie_{i:02d}.csv", [[0, i], [1, 2 * i]], delimiter=",")

for chemin in sorted(dossier.glob("serie_*.csv")):
    donnees = np.loadtxt(chemin, delimiter=",")
    print(chemin.name, donnees[:, 1].mean())
```

```text
serie_01.csv 1.5
serie_02.csv 3.0
serie_03.csv 4.5
```

`glob` ne garantit aucun ordre, d'où `sorted`. Et les numéros à deux chiffres
comptent : sans eux, `serie_10` passerait avant `serie_2`.

Pour copier un fichier, `shutil.copy(source, copie)` ; pour le renommer,
`chemin.rename(nouveau)`.

## Écrire un résultat

Une chaîne précédée de `f` contient des valeurs entre accolades. Après les
deux-points vient le format :

```python
tau, u_tau, n = 0.0022113, 0.0000251, 12
print(f"tau = {tau:.4f} s")  # 4 décimales
print(f"tau = {tau:.3e} s")  # notation scientifique
print(f"tau = {1e3 * tau:.3f} ms, u = {1e3 * u_tau:.3f} ms")
print(f"essai {n:03d}, écart de {u_tau / tau:.1%}")
print(f"{'gauche':<10}|{'droite':>10}|{3.14159:^10.2f}|")
print(f"{tau = }")  # affiche le nom et la valeur : pratique pour chercher une erreur
```

```text
tau = 0.0022 s
tau = 2.211e-03 s
tau = 2.211 ms, u = 0.025 ms
essai 012, écart de 1.1%
gauche    |    droite|   3.14   |
tau = 0.0022113
```

Python ne choisit pas le nombre de décimales. On garde l'incertitude avec deux
chiffres significatifs, la valeur avec autant de décimales qu'elle.

Dans une chaîne, `\n` passe à la ligne et `\t` est une tabulation. Précédée de
`r`, une chaîne garde ses barres obliques inverses : c'est utile pour LaTeX et
pour les chemins de Windows.

## Bibliographie

1. [pathlib](https://docs.python.org/fr/3/library/pathlib.html), documentation
   officielle de Python.
2. [Mini-langage de format](https://docs.python.org/fr/3/library/string.html#format-specification-mini-language),
   documentation officielle de Python.
