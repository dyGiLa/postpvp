"""
Mass current (Regan, Wiman, Sauls, Eq. 26) along 1D line cuts of a 3D dataset.

    j_i = Im[ K1 A*_{aj} d_i A_{aj} + K2 A*_{aj} d_j A_{ai} + K3 A*_{ai} d_j A_{aj} ]

(prefactor 4m/hbar dropped, K1 = K2 = K3 = 1)

Each csv file is a cut along one coordinate axis, so along the cut
only one derivative is available:  d_i A = n_i dA/d(arc_length),
with n = unit vector of that axis (the derivatives perpendicular to the cut are set to zero).

HOW TO CHOOSE DATA SETS:
    Comment out the entries you do not want in `CUTS`.
    The legend label and the line color are looked up by the axis key ("x", "y", "z"),
    so they always stay consistent with the csv file that is kept.
"""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ---------------- paths ----------------
DATA_ROOT = "/home/heidi/Documents/dyGiLa-project/dyGiLa-visualization-images/B-phase-Bubble"     # folder containing the csv files
SAVE_ROOT = "/home/heidi/Documents/dyGiLa-project/dyGiLa-visualization-images/B-phase-Bubble"      # folder for the plot
OUTNAME = "MassCurr_l-ParallelwNormal-27bar-0.4Tc.png"

# ---------------- data sets ----------------
K1 = K2 = K3 = 1.0

# file name -> (axis key, unit vector of the cut direction)
# Comment out the lines you do not want to plot.
CUTS = {
    # "Line-Data-x_axis-A_al_i-l_Vector-parallel-w-AB_Wall.csv":       ("x", (1.0, 0.0, 0.0)),
    # "Line-Data-y_axis-A_al_i-along-olive-tips.csv":                  ("y", (0.0, 1.0, 0.0)),
    "Line-Data-z_axis-A_al_i-l_Vector-perpendicular-w-AB_Wall.csv":  ("z", (0.0, 0.0, 1.0)),
}

# legend text and color for each cut, keyed by the axis key used in CUTS
PlotLabels = {
    "x": r'$\hat{\mathbf{l}} \perp \hat{\mathbf{n}} \,\, \mathrm{type(i)}$',
    "y": r'$\hat{\mathbf{l}} \perp \hat{\mathbf{n}} \,\, \mathrm{type(ii)}$',
    "z": r'$\hat{\mathbf{l}} \parallel \hat{\mathbf{n}}$'
}
colors = {
    "x": "tab:blue",
    "y": "tab:red",
    "z": "tab:green"
}

# line style of the current components J_x, J_y, J_z
LineStyle = ["-", "--", ":"]

# ---------------- plot style ----------------
axisFontSize = 18
LegendFontS = 9
LineWidth = 2.5
LegendNCoulumn = 1

ylim = (-2.0, 2.0)


def load_A(df):
    """A[n, alpha, i] = u_{alpha i} + i v_{alpha i}  (first index alpha, second index i)."""
    u = np.stack([df[f"u{a}{i}"].to_numpy() for a in (1, 2, 3) for i in (1, 2, 3)], axis=1)
    v = np.stack([df[f"v{a}{i}"].to_numpy() for a in (1, 2, 3) for i in (1, 2, 3)], axis=1)
    return (u + 1j * v).reshape(-1, 3, 3)


def mass_current(df, direction):
    if "vtkValidPointMask" in df:
        df = df[df["vtkValidPointMask"] == 1]
    df = df.sort_values("arc_length").reset_index(drop=True)

    s = df["arc_length"].to_numpy()
    A = load_A(df)
    n = np.asarray(direction, float)          # shape (3,), n_i

    dA = np.gradient(A, s, axis=0)            # dA/ds, shape (N, alpha, j)
    Ac = np.conj(A)

    t1 = np.einsum("naj,naj->n", Ac, dA)[:, None] * n   # A*_{aj} d_i A_{aj}
    t2 = np.einsum("naj,j,nai->ni", Ac, n, dA)          # A*_{aj} d_j A_{ai}
    t3 = np.einsum("nai,j,naj->ni", Ac, n, dA)          # A*_{ai} d_j A_{aj}

    return s, np.imag(K1 * t1 + K2 * t2 + K3 * t3)      # (N, 3): jx, jy, jz


def main():
    fig, ax = plt.subplots(figsize=(8, 5))

    # loops only over the entries that are NOT commented out in CUTS
    for fname, (axis, direction) in CUTS.items():
        df = pd.read_csv(os.path.join(DATA_ROOT, fname))
        s, j = mass_current(df, direction)
        for c, comp in enumerate("xyz"):
            ax.plot(s, j[:, c], color=colors[axis], ls=LineStyle[c], lw=LineWidth,
                    label=f"$J_{comp}$, {PlotLabels[axis]}")

    ax.set_xlabel(r'$r/\xi^{0}_{\mathrm{GL}}$', fontsize=axisFontSize)
    ax.set_ylabel(r"$J_i/4m/\hbar$", fontsize=axisFontSize)
    if ylim is not None:
        ax.set_ylim(ylim)

    ax.tick_params(labelsize=18)
    ax.grid(alpha=0.3)
    ax.legend(ncol=LegendNCoulumn, fontsize=LegendFontS, loc="upper left", framealpha=0.9)

    os.makedirs(SAVE_ROOT, exist_ok=True)
    outpath = os.path.join(SAVE_ROOT, OUTNAME)
    # bbox_inches="tight" crops extra white margins, so the plot fills the image
    fig.savefig(outpath, dpi=200, bbox_inches="tight")

    plt.show()
    print(f"saved {outpath}")


if __name__ == "__main__":
    main()
