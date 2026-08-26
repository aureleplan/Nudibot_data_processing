import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# --- CONFIGURATION ---
input_filepath = "Points/points_13217.txt"

# Scale conversion: meters per pixel
meters_per_pixel = 0.078 / 88.61188477

# Smoothing window size (number of frames for rolling average)
window_size = 10


def compute_midpoint_speed(filepath, scale_ratio=1.0, window=5):
    """Computes and plots the smoothed horizontal velocity of the midpoint [3-4].

    :param filepath: Path to the points text file
    :param scale_ratio: Factor to convert pixels into meters
    :param window: Size of the rolling mean window
    """
    # 1. Locate the header row starting with "t,x,y"
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()

    start_idx = 0
    for i, line in enumerate(lines):
        if line.startswith("t,x,y"):
            start_idx = i
            break

    # 2. Read the first 9 columns robustly
    col_names = ["t", "x4", "y4", "x1", "y1", "x2", "y2", "x3", "y3"]
    df = pd.read_csv(
        filepath,
        skiprows=start_idx + 1,
        header=None,
        usecols=range(len(col_names)),
        names=col_names,
        index_col=False,
    )

    # Convert columns to numeric values
    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Forward fill if static/untracked frames exist for points 3 and 4
    df["x3"] = df["x3"].ffill()
    df["x4"] = df["x4"].ffill()

    # Drop any rows missing time or coordinates
    df = df.dropna(subset=["t", "x3", "x4"]).copy()

    # 3. Compute X position in meters
    df["x_mid_m"] = ((df["x3"] + df["x4"]) / 2.0) * scale_ratio

    # 4. Apply sliding mean filter to position (center=True preserves phase alignment)
    df["x_mid_m_smooth"] = (
        df["x_mid_m"]
        .rolling(window=window, center=True, min_periods=1)
        .mean()
    )

    t = df["t"].to_numpy()
    x_mid_raw = df["x_mid_m"].to_numpy()
    x_mid_smooth = df["x_mid_m_smooth"].to_numpy()

    # 5. Compute horizontal speed (dx / dt) for raw and smoothed curves
    vx_raw = np.gradient(x_mid_raw, t)
    vx_smooth = np.gradient(x_mid_smooth, t)

    df["vx_mid_raw_m_s"] = vx_raw
    df["vx_mid_smooth_m_s"] = vx_smooth

    max_speed = np.max(np.abs(vx_smooth))
    print(f"Max smoothed speed: {max_speed:.2f} m/s")

    # 6. Plot midpoint speed against time
    plt.figure(figsize=(10, 5))
    plt.plot(
        t,
        vx_raw,
        label=r"$v_x$ midpoint (raw)",
        color="tab:blue",
        alpha=0.35,
        linestyle="--",
    )
    plt.plot(
        t,
        vx_smooth,
        label=f"$v_x$ midpoint (moving average, window={window})",
        color="tab:blue",
        linewidth=2.0,
    )

    plt.title("Horizontal Speed ($v_x$) of Midpoint vs Time")
    plt.xlabel("Time (s)")
    plt.ylabel("Speed along X (m/s)")
    plt.axhline(0, color="gray", linestyle=":", linewidth=1)
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.show()

    return df


# Execution
df_results = compute_midpoint_speed(
    input_filepath, scale_ratio=meters_per_pixel, window=window_size
)