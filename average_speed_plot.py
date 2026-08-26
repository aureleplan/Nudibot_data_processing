import matplotlib.cm as cm
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# --- CONFIGURATION ---
fichier_csv = "vitesses_moyennes.txt"

# 1. Chargement et nettoyage des données avec valeurs doublées
df = pd.read_csv(fichier_csv)
df.columns = [col.strip() for col in df.columns]

df["vitesse_moyenne_m_s"] = pd.to_numeric(
    df["vitesse_moyenne_m_s"], errors="coerce"
)
df["exces_angle"] = pd.to_numeric(df["exces_angle"], errors="coerce") * 2
df["Période"] = pd.to_numeric(df["Période"], errors="coerce") * 2
df["angle_actionnement"] = pd.to_numeric(
    df["angle_actionnement"], errors="coerce"
)
df = df.dropna().copy()

# 2. Répartition équitable des excès d'angle (indices 0, 1, 2, ...)
valeurs_exces = sorted(df["exces_angle"].unique())
dict_indices_exces = {val: i for i, val in enumerate(valeurs_exces)}

# Décalage fin pour les angles d'actionnement autour de chaque indice
angles_action = sorted(df["angle_actionnement"].unique())
offsets = np.linspace(-0.25, 0.25, len(angles_action))
dict_offsets = {ang: offsets[i] for i, ang in enumerate(angles_action)}

df["x_pos"] = df.apply(
    lambda row: dict_indices_exces[row["exces_angle"]]
    + dict_offsets[row["angle_actionnement"]],
    axis=1,
)

# 3. Tracé
fig, ax = plt.subplots(figsize=(13, 7))

norm = mcolors.Normalize(vmin=df["Période"].min(), vmax=df["Période"].max())
cmap = cm.get_cmap("autumn_r")

scatter = ax.scatter(
    df["x_pos"],
    df["vitesse_moyenne_m_s"],
    c=df["Période"],
    cmap=cmap,
    norm=norm,
    s=90,
    edgecolor="black",
    linewidth=0.8,
    alpha=0.95,
    zorder=3,
)

# 4. Barre de couleur
cbar = plt.colorbar(scatter, ax=ax)
cbar.set_label("Période (ms)")

# 5. Graduations principales équidistantes (Excès d'angle)
indices_x = list(range(len(valeurs_exces)))
ax.set_xticks(indices_x)
ax.set_xticklabels(
    [f"Excès : {int(v)}°" for v in valeurs_exces],
    fontweight="bold",
)
ax.tick_params(axis="x", pad=26)
ax.set_xlim(-0.6, len(valeurs_exces) - 0.4)

# 6. Écriture des amplitudes d'actionnement sous chaque sous-colonne
groupes_existants = (
    df[["exces_angle", "angle_actionnement", "x_pos"]]
    .drop_duplicates()
    .sort_values("x_pos")
)

y_min, y_max = ax.get_ylim()
y_text_pos = y_min - (y_max - y_min) * 0.035

for _, row in groupes_existants.iterrows():
    ax.text(
        row["x_pos"],
        y_text_pos,
        f"{int(row['angle_actionnement'])}°",
        ha="center",
        va="top",
        fontsize=8,
        rotation=45,
        color="black",
    )

# 7. Mise en page
ax.set_ylabel("Vitesse moyenne (m/s)")
ax.set_title(
    "Vitesse moyenne en fonction de l'excès d'angle et de l'amplitude d'actionnement"
)
ax.grid(True, linestyle="--", alpha=0.5, zorder=0)

plt.tight_layout()
plt.show()