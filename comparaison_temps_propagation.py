import matplotlib.pyplot as plt
import numpy as np

# ==========================================
# --- ENTRÉE MANUELLE DES DONNÉES ---
# ==========================================

# Liste des excès d'angle (en degrés)
exces_angle = [60, 90, 120, 150, 180]

# Liste des temps de propagation correspondants (en ms ou en s)
# (Exemple de valeurs à remplacer par tes mesures)
temps_propagation = [792, 815, 1021, 933, 1344]

# Unité choisie pour le temps ("ms" ou "s")
unite_temps = "ms"

# ==========================================
# --- TRACÉ DU GRAPHIQUE ---
# ==========================================

# Conversion en tableaux numpy et tri par excès d'angle croissant
exces_angle = np.array(exces_angle)
temps_propagation = np.array(temps_propagation)

indices_tri = np.argsort(exces_angle)
x = exces_angle[indices_tri]
y = temps_propagation[indices_tri]

plt.figure(figsize=(9, 5.5))

# Tracé de la courbe et des points
plt.plot(
    x,
    y,
    marker="o",
    markersize=7,
    linewidth=2,
    color="tab:blue",
    label="Temps de propagation mesuré",
)

# Graduations et étiquettes
plt.xticks(x, [f"{int(val)}°" for val in x])
plt.xlabel("Excès d'angle (°)")
plt.ylabel(f"Temps de propagation ({unite_temps})")
plt.title("Temps de propagation de l'onde en fonction de l'excès d'angle")

plt.grid(True, linestyle="--", alpha=0.6)
plt.legend()
plt.tight_layout()
plt.show()