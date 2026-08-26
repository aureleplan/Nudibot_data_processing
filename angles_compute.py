import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def compute_angles(p1, p2, p3, p4):
    v12 = p2 - p1
    v23 = p3 - p2
    v34 = p4 - p3

    theta_12 = np.arctan2(v12[1], v12[0])
    theta_23 = np.arctan2(v23[1], v23[0])
    theta_34 = np.arctan2(v34[1], v34[0])

    alpha_1_rad = theta_34 - theta_23
    alpha_2_rad = theta_23 - theta_12

    alpha_1_rad = (alpha_1_rad + np.pi) % (2 * np.pi) - np.pi
    alpha_2_rad = (alpha_2_rad + np.pi) % (2 * np.pi) - np.pi

    return np.degrees(alpha_1_rad), np.degrees(alpha_2_rad)


def process_points_file(input_filepath, output_filepath):
    with open(input_filepath, "r") as f:
        lines = f.readlines()

    start_idx = 0
    for i, line in enumerate(lines):
        if line.startswith("t,x,y"):
            start_idx = i
            break

    # usecols force l'extraction stricte des 9 premières colonnes, ignorant la virgule finale
    col_names = ["t", "x4", "y4", "x1", "y1", "x2", "y2", "x3", "y3"]
    df = pd.read_csv(
        input_filepath,
        skiprows=start_idx + 1,
        header=None,
        usecols=range(len(col_names)),
        names=col_names,
        index_col=False,
    )

    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Propagation constante des points 3 et 2
    df["x3"] = df["x3"].ffill()
    df["y3"] = df["y3"].ffill()
    df["x2"] = df["x2"].ffill()
    df["y2"] = df["y2"].ffill()

    df = df.dropna(subset=["t", "x1", "y1", "x4", "y4"]).copy()

    alpha1_list = []
    alpha2_list = []

    for _, row in df.iterrows():
        p1 = np.array([row["x1"], row["y1"]])
        p2 = np.array([row["x2"], row["y2"]])
        p3 = np.array([row["x3"], row["y3"]])
        p4 = np.array([row["x4"], row["y4"]])

        a1, a2 = compute_angles(p1, p2, p3, p4)
        alpha1_list.append(a1)
        alpha2_list.append(a2)

    res_df = pd.DataFrame(
        {"t": df["t"], "front_angle": alpha1_list, "back_angle": alpha2_list}
    )

    with open(output_filepath, "w") as f:
        f.write("t,front_angle,back_angle\n")
        for _, row in res_df.iterrows():
            f.write(
                f"{row['t']:.6f},{row['front_angle']:.6f},{row['back_angle']:.6f}\n"
            )

    print(f"Calcul terminé ! Fichier enregistré sous : {output_filepath}")

    plt.figure(figsize=(10, 5))
    plt.plot(
        res_df["t"],
        res_df["front_angle"],
        label="Front angle",
        color="tab:blue",
        linewidth=1.5,
    )
    plt.plot(
        res_df["t"],
        res_df["back_angle"],
        label="Back angle",
        color="tab:orange",
        linewidth=1.5,
    )

    plt.title("Évolution des angles en fonction du temps")
    plt.xlabel("Temps (s)")
    plt.ylabel("Angle (°)")
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.show()


# Exécution
process_points_file("Points/points_13204.txt", "angles_13204.txt")