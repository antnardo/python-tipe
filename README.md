# Python en physique, par l'exemple et pour les TIPE

[![CI](https://github.com/antnardo/python-tipe/actions/workflows/ci.yml/badge.svg)](https://github.com/antnardo/python-tipe/actions/workflows/ci.yml)

Des calculs courts, expliqués et vérifiés, à adapter à son sujet, et des fiches
sur les outils. Chaque dossier se télécharge d'un bloc.

## Choisir un dossier

| Besoin | Dossier | Exemples | Documentation |
| --- | --- | --- | --- |
| Mouvement d'un objet, oscillateur, toute équation différentielle | [trajectoire](trajectoire) | [ballon avec effet Magnus](trajectoire/ballon.md), [pendule](trajectoire/pendule.md), [référentiel tournant](trajectoire/manege.md) | [`trajectoire.py`](trajectoire/trajectoire.md) |
| Ajustement d'un modèle à des mesures, incertitudes | [mesures](mesures) | [décharge d'un condensateur](mesures/decharge.md), [vitesse limite simulée puis mesurée](mesures/vitesse_limite.md) | [`mesures.py`](mesures/mesures.md) |
| Chaleur ou matière qui diffuse, à une ou deux dimensions | [diffusion](diffusion) | [barre chauffée](diffusion/barre.md), [température du sol](diffusion/onde_thermique.md) | [`diffusion.py`](diffusion/diffusion.md), [`diffusion2d.py`](diffusion/diffusion2d.md) |
| Potentiel et champ entre des conducteurs, température permanente | [laplace](laplace) | [condensateur plan](laplace/condensateur.md), [effet de pointe](laplace/paratonnerre.md) | [`laplace.py`](laplace/laplace.md) |
| Planètes, satellites, sondes | [systeme_solaire](systeme_solaire) | [les huit planètes](systeme_solaire/planetes.md), [une sonde vers Mars](systeme_solaire/sonde_mars.md) | [`systeme_solaire.py`](systeme_solaire/systeme_solaire.md) |
| Lentilles, miroirs, milieux d'indice variable, image vue par l'œil | [rayons](rayons) | [aberration sphérique](rayons/lentille.md), [mirage](rayons/mirage.md), [boule de verre](rayons/boule.md) | [`rayons.py`](rayons/rayons.md), [`rayons3d.py`](rayons/rayons3d.md) |
| Corde vibrante, paquet d'ondes, dispersion | [ondes](ondes) | [corde pincée](ondes/corde_pincee.md), [paquet de vagues](ondes/vagues.md) | [`ondes.py`](ondes/ondes.md) |
| Champ de charges ou de courants donnés, lignes de champ | [champs](champs) | [doublet de charges](champs/doublet.md), [bobines de Helmholtz](champs/helmholtz.md) | [`champs.py`](champs/champs.md) |
| Gaz, agitation thermique, hasard | [gaz](gaz) | [distribution de Maxwell](gaz/maxwell.md), [marche aléatoire](gaz/marche.md) | [`gaz.py`](gaz/gaz.md) |

Chaque exemple est un billet : le modèle, le code, les preuves, les limites. La
documentation décrit toutes les fonctions du module et leurs arguments, avec un
exemple pour chacune, et donne le résultat des vérifications.

## Fiches de méthode

Le dossier `methodes` contient des fiches courtes sur les outils, avec des
exemples à copier. Elles se lisent dans n'importe quel ordre.

| Besoin | Fiche |
| --- | --- |
| Structurer et vérifier son code, chercher une erreur | [ecrire_un_programme.md](methodes/ecrire_un_programme.md) |
| Tableaux, calcul sans boucle | [numpy.md](methodes/numpy.md) |
| Courbes, cartes, histogrammes, surfaces | [graphiques.md](methodes/graphiques.md) |
| Résoudre une équation différentielle avec `solve_ivp` | [equations_differentielles.md](methodes/equations_differentielles.md) |
| Spectre, filtrage, dérivée d'un signal bruité | [signaux.md](methodes/signaux.md) |
| Lois de probabilité, tirages au hasard | [statistiques.md](methodes/statistiques.md) |
| Lire et écrire des données, chemins, encodage | [fichiers.md](methodes/fichiers.md) |
| Mesurer sur une photo ou une vidéo | [images_videos.md](methodes/images_videos.md) |
| Diagramme de Bode, carte Arduino, caméra thermique | [instruments.md](methodes/instruments.md) |
| Animer une simulation | [animations.md](methodes/animations.md) |
| Figures et tableaux pour un document LaTeX | [latex.md](methodes/latex.md) |
| Durée d'un calcul, sauvegarde, journal | [calculs_longs.md](methodes/calculs_longs.md) |
| Calcul symbolique, fluides réels, bases de données, cartes | [autres_outils.md](methodes/autres_outils.md) |

Le programme `verifier.py` exécute tous les exemples des fiches et des
documentations, et compare leurs résultats à ceux qui sont écrits.

## Contenu d'un dossier

Les autres dossiers sont faits de la même façon. Dans `trajectoire`, par
exemple :

- `trajectoire.py` : les fonctions, sans tracé.
- `trajectoire.md` : leur documentation.
- `trajectoire_preuves.py` : les vérifications, sur des cas à solution connue.
- `ballon.py`, `pendule.py` : les exemples, à copier pour commencer.
- `ballon.md`, `pendule.md` : l'explication de chaque exemple.
- `figures/` : les figures que tracent les exemples.

Deux dossiers ont un second fichier de fonctions, avec sa documentation : `diffusion2d.py` dans
`diffusion`, `rayons3d.py` dans `rayons`. Le dossier `mesures` contient aussi trois
fichiers de données : deux simulées par `fabriquer_donnees.py`, et de vraies mesures,
`bille.csv`.

## Installation

Le bouton « Code », puis « Download ZIP », donne tout le dépôt. Avec git :

```bash
git clone https://github.com/antnardo/python-tipe
```

Il faut Python 3.11 ou plus récent, avec trois bibliothèques :

```bash
pip install numpy scipy matplotlib
```

Les fiches d'images, d'instruments et d'autres outils demandent des modules de
plus : `opencv-python`, `pyserial`, `sympy`, `CoolProp`, `numba`, `cartopy`.

On lance un exemple depuis son dossier : `python ballon.py`.

## Mode d'emploi

1. Lancer les preuves, puis l'exemple le plus proche de son sujet.
2. Copier cet exemple sous un autre nom, et changer ses paramètres.
3. Ajouter ses propres forces ou équations.
4. Refaire une vérification sur **son** problème : un cas à solution connue, une
   grandeur conservée, un calcul plus précis.

## Bibliographie

Ce qui se cite dans un TIPE, ce sont les articles et les ouvrages donnés à la
fin de chaque billet : le modèle, l'algorithme, les données. Il faut les avoir
ouverts.

## Licence

[MIT](LICENSE).
