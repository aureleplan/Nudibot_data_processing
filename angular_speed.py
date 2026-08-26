import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# --- CONFIGURATION ---
fichier_entree = "Angles/angles_13235.txt"  #[cite: 11]
fenetre_lissage = 15  # Nombre de points pour la moyenne glissante (ajustable)

# 1. Lecture des données
df = pd.read_csv(fichier_entree)  #[cite: 11]
df.columns = [col.strip() for col in df.columns]  #[cite: 11]

# 2. Filtrage moyenneur appliqué sur les angles (avant dérivation)
# center=True évite d'introduire un déphasage temporel
df["front_angle_smooth"] = (
    df["front_angle"]  #[cite: 11]
    .rolling(window=fenetre_lissage, center=True, min_periods=1)
    .mean()
)
df["back_angle_smooth"] = (
    df["back_angle"]  #[cite: 11]
    .rolling(window=fenetre_lissage, center=True, min_periods=1)
    .mean()
)

t = df["t"].to_numpy()  #[cite: 11]

# 3. Calcul des vitesses angulaires (d(angle)/dt) en °/s
omega_front_raw = np.gradient(df["front_angle"].to_numpy(), t)  #[cite: 11]
omega_back_raw = np.gradient(df["back_angle"].to_numpy(), t)  #[cite: 11]

omega_front_smooth = np.gradient(df["front_angle_smooth"].to_numpy(), t)
omega_back_smooth = np.gradient(df["back_angle_smooth"].to_numpy(), t)

# 4. Tracé des vitesses angulaires brutes et lissées
plt.figure(figsize=(10, 5))  #[cite: 11]

# Courbes brutes (en pointillés discrets)
plt.plot(
    t,
    omega_front_raw,
    color="tab:blue",
    linestyle="--",
    alpha=0.3,
    label=r"$\omega_1$ (brut)",
)
plt.plot(
    t,
    omega_back_raw,
    color="tab:orange",
    linestyle="--",
    alpha=0.3,
    label=r"$\omega_2$ (brut)",
)

# Courbes lissées
plt.plot(
    t,
    omega_front_smooth,
    label=rf"$\omega_1$ avant lissé (fenêtre = {fenetre_lissage})",
    color="tab:blue",
    linewidth=1.8,
)
plt.plot(
    t,
    omega_back_smooth,
    label=rf"$\omega_2$ arrière lissé (fenêtre = {fenetre_lissage})",
    color="tab:orange",
    linewidth=1.8,
)

plt.title("Vitesse angulaire en fonction du temps (avec filtrage moyenneur)")
plt.xlabel("Temps (s)")  #[cite: 11]
plt.ylabel("Vitesse angulaire (°/s)")  #[cite: 11]
plt.axhline(0, color="gray", linestyle=":", linewidth=1)  #[cite: 11]
plt.grid(True, linestyle="--", alpha=0.6)  #[cite: 11]
plt.legend()  #[cite: 11]
plt.tight_layout()  #[cite: 11]
plt.show()  #[cite: 11]