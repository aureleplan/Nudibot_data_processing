import os
import numpy as np
import pandas as pd

# --- CONFIGURATION ---
dossier_points = "Points"  # Chemin du dossier contenant les fichiers .txt
fichier_sortie = "vitesses_moyennes.txt"

# Ratio de conversion pixels -> mètres (laisser 1.0 pour rester en pixels/s)
meters_per_pixel = 0.078 / 88.61188477


def traiter_fichier_vitesse(filepath, scale_ratio=1.0):
    """Calcule la vitesse moyenne du midpoint entre la 1ère et la dernière frame."""
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()

    start_idx = -1
    for i, line in enumerate(lines):
        if line.startswith("t,x,y"):
            start_idx = i
            break

    if start_idx == -1:
        return None

    # Extraction des 9 premières colonnes
    col_names = ["t", "x4", "y4", "x1", "y1", "x2", "y2", "x3", "y3"]
    df = pd.read_csv(
        filepath,
        skiprows=start_idx + 1,
        header=None,
        usecols=range(len(col_names)),
        names=col_names,
        index_col=False,
    )

    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Propagation des points statiques si nécessaire
    df["x3"] = df["x3"].ffill()
    df["y3"] = df["y3"].ffill()
    df["x4"] = df["x4"].ffill()
    df["y4"] = df["y4"].ffill()

    # Nettoyage des lignes sans données
    df = df.dropna(subset=["t", "x3", "y3", "x4", "y4"]).copy()

    if len(df) < 2:
        return None

    # Calcul des coordonnées (X, Y) du midpoint
    df["x_mid"] = ((df["x3"] + df["x4"]) / 2.0) * scale_ratio
    df["y_mid"] = ((df["y3"] + df["y4"]) / 2.0) * scale_ratio

    # Extraction du premier et dernier instant
    first_row = df.iloc[0]
    last_row = df.iloc[-1]

    t_init, t_final = first_row["t"], last_row["t"]
    dt = t_final - t_init

    if dt <= 0:
        return None

    # Distance euclidienne
    dx = last_row["x_mid"] - first_row["x_mid"]
    dy = last_row["y_mid"] - first_row["y_mid"]
    distance_euclidienne = np.sqrt(dx**2 + dy**2)

    vitesse_moyenne = distance_euclidienne / dt
    return vitesse_moyenne


# --- PARCOURS DU DOSSIER ---
resultats = []

fichiers = sorted(
    [
        f
        for f in os.listdir(dossier_points)
        if f.endswith(".txt") and os.path.isfile(os.path.join(dossier_points, f))
    ]
)

for nom_fichier in fichiers:
    chemin_complet = os.path.join(dossier_points, nom_fichier)
    vitesse = traiter_fichier_vitesse(chemin_complet, scale_ratio=meters_per_pixel)

    if vitesse is not None:
        resultats.append((nom_fichier, vitesse))
        print(f"{nom_fichier} : {vitesse:.4f} m/s")
    else:
        print(f"{nom_fichier} : Ignoré (données insuffisantes ou format invalide)")

# --- EXPORT VERS FICHIER TXT ---
with open(fichier_sortie, "w", encoding="utf-8") as f_out:
    f_out.write("fichier,vitesse_moyenne_m_s\n")
    for nom_fichier, vit in resultats:
        f_out.write(f"{nom_fichier},{vit:.6f}\n")

print(f"\nTraitement terminé. Résultats exportés dans '{fichier_sortie}'")