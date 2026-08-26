import io
import matplotlib.pyplot as plt
import pandas as pd

# Données (ou chemin vers ton fichier .csv / .txt)
data = """exces_angle,angle_repos,angle_limite,angle_optimal
0,10,84,90
60,25,42,55
90,40,62,80
120,45,68,90
150,50,68,90
180,65,75,90"""

# 1. Chargement des données
df = pd.read_csv(io.StringIO(data))  # Remplace par pd.read_csv("fichier.csv") si fichier externe
df.columns = [col.strip() for col in df.columns]

# 2. Tracé des courbes
plt.figure(figsize=(9, 6))

plt.plot(
    df["exces_angle"],
    df["angle_repos"],
    marker="o",
    linewidth=2,
    color="tab:blue",
    label="Au repos",
)
plt.plot(
    df["exces_angle"],
    df["angle_limite"],
    marker="s",
    linewidth=2,
    color="tab:orange",
    label="Limite",
)
plt.plot(
    df["exces_angle"],
    df["angle_optimal"],
    marker="^",
    linewidth=2,
    color="tab:green",
    label="Optimal",
)

# 3. Configuration des axes et du graphique
plt.xticks(df["exces_angle"], [f"{int(v)}°" for v in df["exces_angle"]])
plt.xlabel("Excès d'angle (°)")
plt.ylabel("Valeur de l'angle (°)")
plt.title("Valeur des angles en fonction de l'excès d'angle")
plt.grid(True, linestyle="--", alpha=0.6)
plt.legend()

plt.tight_layout()
plt.show()