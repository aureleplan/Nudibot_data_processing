# Nudibot data processing

Scripts Python d'analyse de videos et de donnees de suivi de points pour les experimentations du Nudibot. Le depot contient des exports Kinovea, des calculs d'angles et de vitesses, ainsi que des scripts de visualisation.

## Architecture

```text
.
├── Raw_points/   Points extraits de du tracking Kinovea (.txt)
├── Points/       Exports de points Kinovea (.txt)
├── Angles/       Angles calcules au format CSV (.txt)
├── Videos/       Videos avec tracking/trace (output de point_processing.py) (.mp4)
├── figures/      Figures et chronophotographies generees (.png/.jpg)
├── *.py          Scripts autonomes d'analyse
└── vitesses_moyennes.txt
```

Les scripts utilisent des chemins relatifs et doivent etre lances depuis la racine du depot. Il n'y a pas de CLI commune, de fichier de configuration, de test automatise, de `requirements.txt` ou de `pyproject.toml` : les fichiers et parametres sont principalement modifies directement dans chaque script.

## Installation

Un environnement virtuel `.venv/` est present dans le depot. Depuis la racine :

```bash
source .venv/bin/activate
python -m pip install numpy pandas matplotlib scipy opencv-python
```

Dependances par famille :

- `numpy`, `pandas`, `matplotlib` : calculs et graphiques ;
- `scipy` : ajustement sinusoidal dans `angles_dephasage.py` ;
- `opencv-python` : lecture/ecriture des videos et chronophotographies.

Pour utiliser un autre environnement, installer les memes paquets avec `python -m pip`.


## Description des programmes

### Preparation et videos

| Programme | Role | Entrees / sorties |
|---|---|---|
| `conversion_format_kinovea.py` | Convertit un export Kinovea organise en blocs `# nom_du_point` vers le format `#multi:` aligne sur le temps. | Entree par defaut `raw_points/points_13185.txt`, sortie par defaut `Points/points_13185`. |
| `point_processing.py` | Superpose quatre points, leurs liaisons et eventuellement leurs trajectoires sur une video. Convertit les coordonnees reelles en pixels et propage la derniere valeur connue. | `GH013217.MP4` + `Points/points_13217.txt` -> `Videos/GH013217_tracking.mp4`. |
| `chronophotographie.py` | Superpose des positions successives extraites d'une video, entre `t_start` et `t_end` s avec un pas `T`. | `GH013217_tracking_trace.mp4` -> `chronophotographie_13217_4.jpg`. |

### Angles et vitesses

| Programme | Role | Entrees / sorties |
|---|---|---|
| `angles_compute.py` | Calcule `front_angle` et `back_angle` a partir de quatre points, normalise les angles dans `[-180, 180]` et trace leur evolution. | `Points/points_13204.txt` -> `Angles/angles_13204.txt` + figure affichee. |
| `angles_dephasage.py` | Recalcule les deux angles, ajuste deux sinus de frequence commune et estime amplitudes, offsets, dephasage et retard temporel. | `Points/points_13267.txt`; resultats imprimes et figure affichee. |
| `angular_speed.py` | Derive les angles pour obtenir les vitesses angulaires brutes et lissees. | `Angles/angles_13235.txt`; figure affichee, en deg/s. |
| `speed_compute.py` | Calcule la vitesse horizontale du point entre les 2 pivots, avec conversion pixel/metre et lissage. | `Points/points_13217.txt`; vitesse maximale imprimee et figure affichee. |
| `average_speed_compute.py` | Parcourt tous les `.txt` de `Points/`, calcule le deplacement du milieu entre la premiere et la derniere mesure, puis la vitesse moyenne. | Ecrit `vitesses_moyennes.txt` avec seulement `fichier,vitesse_moyenne_m_s`. |

### Comparaisons et graphiques

| Programme | Role | Entrees / sorties |
|---|---|---|
| `average_speed_plot.py` | Trace les vitesses moyennes selon l'exces d'angle, la periode et l'angle d'actionnement. | Lit `vitesses_moyennes.txt` et affiche une figure. Attend les cinq colonnes presentes dans le fichier actuel. |
| `comparaison_angles.py` | Trace les angles au repos, limites et optimaux selon l'exces d'angle. | Donnees d'exemple directement dans le script; aucune entree fichier. |
| `comparaison_temps_propagation.py` | Trace le temps de propagation en fonction de l'exces d'angle. | Donnees saisies manuellement dans le script; aucune sortie fichier. |
| `hysteresis.py` | Trace `back_angle` en fonction de `front_angle`, en mode statique ou animation temps reel. | `angles_13235.txt`; figure affichee. |

Les figures deja presentes dans `figures/` sont des resultats exportes precedemment. La plupart des scripts de calcul affichent une figure avec `plt.show()` mais ne l'enregistrent pas automatiquement.

## Utilisation

Depuis la racine du depot :

```bash
source .venv/bin/activate
python conversion_format_kinovea.py
python angles_compute.py
python angular_speed.py
python speed_compute.py
python average_speed_plot.py
python angles_dephasage.py
python comparaison_angles.py
python comparaison_temps_propagation.py
python hysteresis.py
```