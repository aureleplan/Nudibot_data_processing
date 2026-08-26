import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit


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


def modele_double_sinus(t_concat, A_f, A_b, freq, phi_f, phi_b, off_f, off_b):
    """Ajustement simultané avec une fréquence partagée."""
    n = len(t_concat) // 2
    t1 = t_concat[:n]
    t2 = t_concat[n:]

    y1 = A_f * np.sin(2 * np.pi * freq * t1 + phi_f) + off_f
    y2 = A_b * np.sin(2 * np.pi * freq * t2 + phi_b) + off_b
    return np.concatenate([y1, y2])


def analyser_et_fitter_angles(input_filepath):
    # 1. Lecture du fichier
    with open(input_filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()

    start_idx = 0
    for i, line in enumerate(lines):
        if line.startswith("t,x,y"):
            start_idx = i
            break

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

    df["x3"] = df["x3"].ffill()
    df["y3"] = df["y3"].ffill()
    df["x2"] = df["x2"].ffill()
    df["y2"] = df["y2"].ffill()
    df = df.dropna(subset=["t", "x1", "y1", "x4", "y4"]).copy()

    # 2. Calcul des angles
    alpha1_list, alpha2_list = [], []
    for _, row in df.iterrows():
        p1 = np.array([row["x1"], row["y1"]])
        p2 = np.array([row["x2"], row["y2"]])
        p3 = np.array([row["x3"], row["y3"]])
        p4 = np.array([row["x4"], row["y4"]])
        a1, a2 = compute_angles(p1, p2, p3, p4)
        alpha1_list.append(a1)
        alpha2_list.append(a2)

    t = df["t"].to_numpy()
    y_front = np.array(alpha1_list)
    y_back = np.array(alpha2_list)

    # 3. Recentrage temporel local (évite les dérives de phase à t=0)
    t0 = t[0]
    t_rel = t - t0
    dt = np.mean(np.diff(t_rel))

    # Estimation initiale de la fréquence par FFT
    fft_vals = np.abs(np.fft.rfft(y_front - np.mean(y_front)))
    fft_freqs = np.fft.rfftfreq(len(t_rel), d=dt)
    freq_init = (
        fft_freqs[1 + np.argmax(fft_vals[1:])] if len(fft_vals) > 1 else 1.0
    )

    p0 = [
        (np.max(y_front) - np.min(y_front)) / 2.0,
        (np.max(y_back) - np.min(y_back)) / 2.0,
        freq_init,
        0.0,
        0.0,
        np.mean(y_front),
        np.mean(y_back),
    ]

    bounds = (
        [0, 0, 0.1, -np.inf, -np.inf, -np.inf, -np.inf],
        [np.inf, np.inf, 20.0, np.inf, np.inf, np.inf, np.inf],
    )

    t_concat = np.concatenate([t_rel, t_rel])
    y_concat = np.concatenate([y_front, y_back])

    popt, _ = curve_fit(
        modele_double_sinus,
        t_concat,
        y_concat,
        p0=p0,
        bounds=bounds,
        maxfev=10000,
    )
    A_f, A_b, freq_commune, phi_f, phi_b, off_f, off_b = popt

    # 4. Retard de phase (Arrière par rapport à Avant)
    # phi_f et phi_b sont ramenés dans l'intervalle [0, 2pi[
    delta_phi_rad = (phi_f - phi_b) % (2 * np.pi)
    delta_phi_deg = np.degrees(delta_phi_rad)
    retard_temporel_s = delta_phi_rad / (2 * np.pi * freq_commune)

    print(f"--- RÉSULTATS DU FIT ---")
    print(f"Fréquence commune : {freq_commune:.3f} Hz (Période = {1/freq_commune:.3f} s)")
    print(f"Amplitude Avant   : {A_f:.2f}° (Offset = {off_f:.2f}°)")
    print(f"Amplitude Arrière : {A_b:.2f}° (Offset = {off_b:.2f}°)")
    print(f"\nRetard de l'angle arrière sur l'angle avant :")
    print(f"  -> Déphasage = {delta_phi_deg:.1f}°")
    print(f"  -> Retard temporel = {retard_temporel_s * 1000:.1f} ms ({retard_temporel_s:.3f} s)")

    # 5. Tracé
    t_plot_rel = np.linspace(t_rel.min(), t_rel.max(), 1000)
    t_plot = t_plot_rel + t0
    fit_front = A_f * np.sin(2 * np.pi * freq_commune * t_plot_rel + phi_f) + off_f
    fit_back = A_b * np.sin(2 * np.pi * freq_commune * t_plot_rel + phi_b) + off_b

    plt.figure(figsize=(11, 6))
    plt.plot(t, y_front, "o", color="tab:blue", alpha=0.35, markersize=3, label="Angle avant (mesure)")
    plt.plot(t, y_back, "s", color="tab:orange", alpha=0.35, markersize=3, label="Angle arrière (mesure)")

    plt.plot(t_plot, fit_front, color="tab:blue", linewidth=2, label=f"Fit avant (A={A_f:.1f}°)")
    plt.plot(t_plot, fit_back, color="tab:orange", linewidth=2, label=f"Fit arrière (A={A_b:.1f}°)")

    plt.title(f"Ajustement sinusoïdal (f = {freq_commune:.2f} Hz, Déphasage = {delta_phi_deg:.1f}° / {retard_temporel_s*1000:.0f} ms)")
    plt.xlabel("Temps (s)")
    plt.ylabel("Angle (°)")
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.show()


# Exécution
analyser_et_fitter_angles("Points/points_13267.txt")