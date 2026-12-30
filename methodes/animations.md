# Animations

On anime une simulation, puis on l'enregistre dans un fichier vidéo ou dans un
GIF.

## Principe

On trace une fois la figure, puis on **modifie** ses courbes à chaque image. Le
calcul se fait avant : l'animation ne fait qu'afficher.

```python
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation

# Calcul : deux ondes progressives et leur somme
x = np.linspace(0, 4, 400)
images, cadence, periode = 40, 20, 2.0  # nombre, images par seconde, s
t = np.arange(images) / cadence
aller = np.sin(2 * np.pi * (x - t[:, None] / periode))
retour = np.sin(2 * np.pi * (x + t[:, None] / periode))

# Tracé de la première image
fig, axe = plt.subplots(figsize=(6, 3.5), layout="constrained")
(courbe,) = axe.plot(x, aller[0] + retour[0], linewidth=2)
(trace_aller,) = axe.plot(x, aller[0], ":")
(trace_retour,) = axe.plot(x, retour[0], ":")
axe.set(xlabel="x (m)", ylabel="y (cm)", ylim=(-2.2, 2.2))
titre = axe.set_title("t = 0,00 s")


def dessiner(n):
    """Met la figure à jour pour l'image n."""
    courbe.set_ydata(aller[n] + retour[n])
    trace_aller.set_ydata(aller[n])
    trace_retour.set_ydata(retour[n])
    titre.set_text(f"t = {t[n]:.2f} s".replace(".", ","))


animation = FuncAnimation(fig, dessiner, frames=images, interval=1000 / cadence)
animation.save("onde.gif", writer="pillow", fps=cadence)
plt.show()
```

![Dernière image de l'animation d'une onde stationnaire](figures/animation_onde.png "Deux ondes progressives en pointillés, leur somme en trait plein")

Quatre points à respecter :

- **fixer les axes** par `xlim` et `ylim`, sinon l'échelle saute d'une image à
  l'autre ;
- **garder l'animation dans une variable** : `FuncAnimation(...)` seul est
  effacé aussitôt, et rien ne bouge ;
- **afficher le temps**, et dire si le film est au ralenti ;
- choisir un nombre d'images qui couvre une période entière, pour qu'un GIF
  boucle sans saut.

Une courbe se modifie par `set_ydata`, ou `set_data(x, y)` si les abscisses
changent ; un nuage de points par `set_offsets`, une carte par `set_array`.

## Enregistrer

| Format | Commande | Remarque |
| --- | --- | --- |
| GIF | `animation.save("onde.gif", writer="pillow", fps=20)` | rien à installer, fichier lourd |
| MP4 | `animation.save("onde.mp4", fps=20, dpi=200)` | demande le programme `ffmpeg` |

On vérifie ce que l'on a enregistré :

```python
from PIL import Image

with Image.open("onde.gif") as gif:
    print(gif.n_frames, "images de", gif.info["duration"], "ms")
```

```text
40 images de 50 ms
```

> [!WARNING]
> Un exposé en PDF n'affiche ni GIF ni vidéo. On y met trois ou quatre images
> successives, avec leurs dates. C'est souvent plus lisible que le film.

Pour des images déjà enregistrées, `ffmpeg` les assemble :

```bash
ffmpeg -framerate 20 -i vue_%04d.png -pix_fmt yuv420p film.mp4
```

## Bibliographie

1. [Matplotlib : animations](https://matplotlib.org/stable/users/explain/animations/animations.html),
   documentation officielle.
2. [FFmpeg](https://ffmpeg.org/ffmpeg.html), documentation officielle.
