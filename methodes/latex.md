# Figures et tableaux pour LaTeX

On produit une figure à la bonne taille et avec les bons caractères, et un
tableau écrit par le programme.

## Figure à la taille finale

Une figure ne se redimensionne pas dans LaTeX : ses caractères changeraient de
taille. On la trace à sa largeur définitive, avec la taille de caractères du
document.

```python
import matplotlib.pyplot as plt
import numpy as np

CM = 1 / 2.54  # un centimètre, en pouces

plt.rcParams.update(
    {
        "font.size": 10,
        "font.family": "serif",
        "mathtext.fontset": "cm",  # la police des formules de LaTeX
        "axes.formatter.use_locale": False,
        "pdf.fonttype": 42,  # texte modifiable et cherchable dans le PDF
    }
)

t = np.linspace(0, 5, 200)
fig, axe = plt.subplots(figsize=(12 * CM, 7 * CM), layout="constrained")
axe.plot(t, np.exp(-t / 2) * np.cos(4 * t))
axe.set(xlabel=r"$t$ (s)", ylabel=r"$\theta$ (rad)")
fig.savefig("pendule.pdf")
plt.show()
```

![Oscillations amorties, avec les caractères de LaTeX](figures/latex_figure.png "Largeur de 12 cm, caractères de 10 points")

Dans le document, on l'inclut **sans** option de largeur :

```latex
\begin{figure}
  \centering
  \includegraphics{pendule.pdf}
  \caption{Oscillations amorties.}
\end{figure}
```

La largeur du texte s'obtient en écrivant `\the\textwidth` dans le document.
Elle est donnée en points : on la divise par 72,27 pour l'avoir en pouces.

## Tableau écrit par le programme

Recopier des nombres à la main crée des erreurs, et il faut recommencer après
chaque calcul. Le programme écrit donc le tableau :

```python
from pathlib import Path


def tableau(titres, lignes, formats):
    """Tableau LaTeX (paquets booktabs et siunitx) ; un format par colonne."""
    corps = [
        " & ".join(
            f"\\num{{{valeur:{f}}}}" for valeur, f in zip(ligne, formats, strict=True)
        )
        for ligne in lignes
    ]
    return "\n".join(
        [
            rf"\begin{{tabular}}{{{'c' * len(titres)}}}",
            r"\toprule",
            " & ".join(titres) + r" \\",
            r"\midrule",
            *[ligne + r" \\" for ligne in corps],
            r"\bottomrule",
            r"\end{tabular}",
            "",
        ]
    )


titres = ["Amplitude (\\unit{\\degree})", "Période (\\unit{\\s})"]
texte = tableau(titres, [[10, 2.0102], [45, 2.0862], [90, 2.3678]], ["d", ".3f"])
Path("periodes.tex").write_text(texte, encoding="utf-8")
print(texte)
```

```text
\begin{tabular}{cc}
\toprule
Amplitude (\unit{\degree}) & Période (\unit{\s}) \\
\midrule
\num{10} & \num{2.010} \\
\num{45} & \num{2.086} \\
\num{90} & \num{2.368} \\
\bottomrule
\end{tabular}
```

Le document le lit par `\input{periodes}`, et charge dans son en-tête :

```latex
\usepackage{booktabs, siunitx}
\sisetup{locale = FR}
```

`siunitx` met alors la virgule décimale. On procède de même pour un résultat
cité dans le texte : le programme écrit `\newcommand{\periode}{\qty{2.010}{\s}}`
dans un fichier, que le document lit.

## Diapositives

Pour une diapositive de 12,8 cm de large, celle de beamer, une figure de 11 cm
avec des caractères de 9 points convient. Pour PowerPoint ou LibreOffice, on
enregistre en PNG avec `dpi=300`, ou en SVG.

## Bibliographie

1. J. Wright, [siunitx](https://ctan.org/pkg/siunitx), documentation du paquet.
2. S. Fear, [booktabs](https://ctan.org/pkg/booktabs), documentation du paquet,
   avec des conseils sur la composition d'un tableau.
3. [Matplotlib : rcParams](https://matplotlib.org/stable/users/explain/customizing.html),
   documentation officielle.
