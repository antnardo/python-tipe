"""Exécute les blocs Python des fiches, compare leurs sorties, refait les figures.

    python verifier.py                      compare les sorties à celles des fiches
    python verifier.py --ecrire             réécrit les sorties et les figures
    python verifier.py numpy.md             une seule fiche
    python verifier.py ../rayons/rayons.md  une seule documentation

Les documentations de module, dont le titre est « Module », sont vérifiées de la même
façon. On contrôle aussi qu'elles décrivent toutes les fonctions et tous les arguments,
avec un exemple pour chaque fonction.

Les blocs d'une fiche s'exécutent dans l'ordre, dans un même espace de noms. Un bloc
```text qui suit un bloc ```python en est la sortie ; une image en est la figure.

La comparaison est exacte, sauf pour ce qui dépend un peu de la machine : un ordre de
grandeur (« 4e-09 », à un facteur 4 près) et un compteur entre parenthèses (à 10 %).
Deux nombres inférieurs à 1e-12 sont tous les deux des erreurs d'arrondi : égaux.
"""

import ast
import contextlib
import io
import os
import re
import sys
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

DOSSIER = Path(__file__).resolve().parent
MORCEAU = re.compile(
    r"```python\n(?P<code>.*?)```|```text\n(?P<sortie>.*?)```"
    r"|!\[[^]]*\]\((?P<figure>figures/[\w.]+)",
    re.DOTALL,
)

APPROCHE = re.compile(r"\b\d(?:\.\d)?e[+-]\d+\b|(?<=\()\s*\d+(?=\))")


def identiques(attendue, obtenue):
    """Compare deux sorties, avec les tolérances de l'en-tête."""
    if APPROCHE.sub("#", attendue).split() != APPROCHE.sub("#", obtenue).split():
        return False
    paires = zip(APPROCHE.findall(attendue), APPROCHE.findall(obtenue), strict=True)
    for a, b in paires:
        if max(float(a), float(b)) < 1e-12:
            continue
        facteur = 4 if "e" in a else 1.1
        if not float(a) / facteur <= float(b) <= float(a) * facteur:
            return False
    return True


def est_documentation(fiche):
    return fiche.read_text(encoding="utf-8").startswith("# Module ")


def manques(fiche):
    """Ce qu'une documentation oublie : signature, argument, champ ou exemple."""
    texte = fiche.read_text(encoding="utf-8")
    code = "".join(re.findall(r"^```python\n(.*?)^```", texte, flags=re.M | re.S))
    sections = re.split(r"^### ", texte, flags=re.M)
    sections = {s.split("\n")[0].strip("` "): s for s in sections[1:]}
    module = ast.parse(fiche.with_suffix(".py").read_text(encoding="utf-8"))
    oublis = []
    for noeud in module.body:
        if isinstance(noeud, ast.FunctionDef):
            appel, noms = ast.unparse(noeud.args), [a.arg for a in noeud.args.args]
        elif isinstance(noeud, ast.ClassDef):
            noms = [n.target.id for n in noeud.body if isinstance(n, ast.AnnAssign)]
            noms += [n.name for n in noeud.body if isinstance(n, ast.FunctionDef)]
            appel = None
        else:
            continue
        texte = sections.get(noeud.name, "")
        if appel is not None:
            signature = f"{noeud.name}({appel})"
            if signature not in " ".join(texte.split()):
                oublis.append(signature)
            if not re.search(rf"\b{noeud.name}\b", code):
                oublis.append(f"{noeud.name} : aucun exemple")
        # Un argument est décrit par une ligne « - `nom` », ou « - `a`, `b` »
        decrits = " ".join(re.findall(r"^- (`.*)", texte, flags=re.M))
        oublis += [f"{noeud.name} : {n}" for n in noms if f"`{n}`" not in decrits]
    return oublis


def executer(fiche, ecrire):
    """Exécute une fiche ; renvoie le nombre de blocs et celui des différences."""
    texte, noms = fiche.read_text(encoding="utf-8"), {"__name__": "__main__"}
    sortie, blocs, differences, remplacements = "", 0, 0, []
    for morceau in MORCEAU.finditer(texte):
        if morceau["code"] is not None:
            plt.close("all")
            capture = io.StringIO()
            with contextlib.redirect_stdout(capture):
                exec(compile(morceau["code"], fiche.name, "exec"), noms)
            sortie, blocs = capture.getvalue(), blocs + 1
        elif morceau["sortie"] is not None:
            if not identiques(morceau["sortie"], sortie):
                differences += 1
                remplacements.append((morceau.span("sortie"), sortie.rstrip() + "\n"))
                if not ecrire:
                    print(f"{fiche.name}, sortie différente :\n{sortie}")
        elif ecrire:
            plt.savefig(fiche.parent / morceau["figure"], dpi=130)
    if ecrire:
        for (debut, fin), nouveau in reversed(remplacements):
            texte = texte[:debut] + nouveau + texte[fin:]
        fiche.write_text(texte, encoding="utf-8", newline="\n")
    return blocs, differences


if __name__ == "__main__":
    ecrire, total = "--ecrire" in sys.argv, 0
    plt.show = lambda *args, **options: None  # la figure reste ouverte
    choix = [nom for nom in sys.argv[1:] if nom.endswith(".md")]
    fiches = [(DOSSIER / nom).resolve() for nom in choix] or [
        *sorted(DOSSIER.glob("*.md")),
        *filter(est_documentation, sorted(DOSSIER.parent.glob("*/*.md"))),
    ]
    for fiche in fiches:
        if est_documentation(fiche):
            sys.path.insert(0, str(fiche.parent))
            for oubli in manques(fiche):
                print(f"{fiche.name}, non documenté : {oubli}")
                total += 1
        # Les fichiers que créent les exemples vont dans un dossier temporaire
        with tempfile.TemporaryDirectory() as dossier, plt.rc_context():
            os.chdir(dossier)
            blocs, differences = executer(fiche, ecrire)
            os.chdir(DOSSIER)
        print(f"{fiche.name:<32}{blocs:>3} blocs, {differences} différence(s)")
        total += 0 if ecrire else differences
    sys.exit(1 if total else 0)
