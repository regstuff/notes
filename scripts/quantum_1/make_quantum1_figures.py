#!/usr/bin/env python3
"""Draw the eight figures (Figures 1 to 8) for 'Quantum Theory 1 - Quantum Physics'.

The figures illustrate `quantum_1_quantum_physics.md`: stereographic projection of
the Bloch sphere from its South pole, unambiguous state discrimination with a
three-outcome POVM, phase versus group velocity of a dispersing free matter-wave
packet, the ground state and fifth eigenstate of a particle in a linear potential
above a hard wall, a quantum bouncing-ball wave packet, energy-eigenstate overlap
integrals and the momentum-kicked Acid Test, and energy quantization by boundary
divergence in the linear potential.

Style (palette, DejaVu Sans with Computer Modern mathtext, 220 dpi, width <= 11 in,
text >= 9 pt) matches `scripts/maths_1/make_maths1_geometry_figures.py`.
No figure numbers are drawn inside the PNGs.

Every number quoted in a label or caption is computed here and printed to stdout.

Usage:
    /home/ubuntu/.claude/skills/lecture-notes/.venv/bin/python -I \
        scripts/quantum_1/make_quantum1_figures.py <output_dir>
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, FancyArrowPatch
import mpmath as mp
import numpy as np

# ---------------------------------------------------------------------------
# Palette and typography (matched to make_maths1_geometry_figures.py)
# ---------------------------------------------------------------------------
NAVY = "#1e3a8a"
BLUE = "#2563eb"
BLUE_MID = "#93c5fd"
BLUE_LIGHT = "#dbeafe"
BLUE_PALE = "#eff6ff"
TEAL = "#0f766e"
TEAL_LIGHT = "#ccfbf1"
AMBER = "#d97706"
AMBER_LIGHT = "#fef3c7"
RED = "#dc2626"
RED_MID = "#fecaca"
RED_LIGHT = "#fee2e2"
SLATE = "#64748b"
GREY_LINE = "#cbd5e1"
GREY_WALL = "#f1f5f9"
GREY_BG = "#f8fafc"
TEXT = "#0f172a"

DPI = 220
MAX_WIDTH_IN = 11.0

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "font.family": "DejaVu Sans",
    "font.size": 10.0,
    "axes.titlesize": 10.5,
    "axes.labelsize": 10.0,
    "xtick.labelsize": 9.5,
    "ytick.labelsize": 9.5,
    "mathtext.fontset": "cm",
    "axes.edgecolor": GREY_LINE,
    "axes.labelcolor": TEXT,
    "xtick.color": TEXT,
    "ytick.color": TEXT,
    "text.color": TEXT,
    "svg.hashsalt": "quantum1",
})

PNG_META = {"Software": None}

HOUSE_CMAP = LinearSegmentedColormap.from_list(
    "house_blues",
    ["#ffffff", BLUE_PALE, BLUE_LIGHT, BLUE_MID, BLUE, NAVY],
    N=256,
)


def save_fig(fig: plt.Figure, out_dir: Path, filename: str) -> Path:
    """Save at 220 dpi with a tight box; enforce text >= 9 pt and width <= 11 in."""
    for txt_obj in fig.findobj(matplotlib.text.Text):
        if txt_obj.get_visible() and txt_obj.get_text().strip():
            fs = float(txt_obj.get_fontsize())
            if fs < 9.0 - 1e-6:
                raise AssertionError(
                    f"{filename}: text {txt_obj.get_text()!r} has fontsize {fs:.2f} pt < 9.0 pt"
                )
            if "\u2014" in txt_obj.get_text():
                raise AssertionError(f"{filename}: em dash in text {txt_obj.get_text()!r}")
    out_path = out_dir / filename
    fig.savefig(
        out_path,
        dpi=DPI,
        bbox_inches="tight",
        pad_inches=0.10,
        facecolor="white",
        metadata=PNG_META,
    )
    plt.close(fig)
    with out_path.open("rb") as fh:
        head = fh.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise AssertionError(f"Invalid PNG header in {out_path}")
    w_px = int.from_bytes(head[16:20], "big")
    h_px = int.from_bytes(head[20:24], "big")
    if w_px / DPI > MAX_WIDTH_IN + 1e-6:
        raise AssertionError(f"{filename} width {w_px / DPI:.2f} in exceeds {MAX_WIDTH_IN} in")
    print(f"  [saved] {out_path.name} ({w_px}x{h_px} px = {w_px / DPI:.2f}x{h_px / DPI:.2f} in)")
    return out_path


def arrow(
    ax: plt.Axes,
    p0: tuple[float, float],
    p1: tuple[float, float],
    color: str = NAVY,
    lw: float = 1.8,
    ms: float = 13.0,
    z: int = 6,
    ls: str = "-",
    style: str = "-|>",
    shrink: float = 0.0,
) -> FancyArrowPatch:
    """Draw a straight 2D arrow from p0 to p1 in data coordinates."""
    a = FancyArrowPatch(
        tuple(p0),
        tuple(p1),
        arrowstyle=style,
        mutation_scale=ms,
        color=color,
        lw=lw,
        zorder=z,
        linestyle=ls,
        shrinkA=shrink,
        shrinkB=shrink,
    )
    ax.add_patch(a)
    return a


def clean_axes(ax: plt.Axes) -> None:
    """Hide ticks and spines for pure geometric diagrams."""
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


def label_box(
    ax: plt.Axes,
    x: float,
    y: float,
    s: str,
    color: str = TEXT,
    fc: str = "white",
    ec: str = GREY_LINE,
    fs: float = 9.5,
    ha: str = "center",
    va: str = "center",
    z: int = 8,
) -> matplotlib.text.Text:
    """Draw a rounded text callout box."""
    return ax.text(
        x,
        y,
        s,
        color=color,
        fontsize=fs,
        ha=ha,
        va=va,
        zorder=z,
        bbox=dict(boxstyle="round,pad=0.25", fc=fc, ec=ec, lw=0.8),
    )


def style_plot_axes(ax: plt.Axes) -> None:
    """Apply clean top/right spine removal and subtle tick styling."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(SLATE)
    ax.spines["bottom"].set_color(SLATE)
    ax.spines["left"].set_linewidth(0.9)
    ax.spines["bottom"].set_linewidth(0.9)
    ax.tick_params(colors=TEXT, labelsize=9.5)


# ---------------------------------------------------------------------------
# Shared Airy infrastructure (exact mpmath zeros + 5th-order ODE Taylor table)
# ---------------------------------------------------------------------------
class AiryBasis:
    """Precomputed exact Airy zeros, normalisations, and fast 5th-order evaluator."""

    def __init__(self, n_states: int = 95, u_max: float = 46.0, h_u: float = 0.02) -> None:
        mp.mp.dps = 30
        self.n_states = n_states
        self.zeros = np.empty(n_states, dtype=float)
        self.ai_primes = np.empty(n_states, dtype=float)
        self.norms = np.empty(n_states, dtype=float)
        for n in range(1, n_states + 1):
            zn = mp.airyaizero(n)
            aip = mp.airyai(zn, derivative=1)
            self.zeros[n - 1] = float(zn)
            self.ai_primes[n - 1] = float(aip)
            self.norms[n - 1] = 1.0 / abs(float(aip))

        # Cross-check exact antiderivative int_{a_n}^inf Ai(u)^2 du = Ai'(a_n)^2
        for n_chk in (1, 2, 5):
            zn = mp.airyaizero(n_chk)
            aip = mp.airyai(zn, derivative=1)
            q_val = mp.quad(lambda u: mp.airyai(u) ** 2, [zn, mp.inf])
            if abs(float(q_val - aip ** 2)) > 1e-12:
                raise AssertionError(f"Airy normalisation check failed for n={n_chk}")

        self.ai0 = float(mp.airyai(0))
        self.aip0 = float(mp.airyai(0, derivative=1))
        self.deriv_zeros = np.array(
            [float(mp.airyaizero(k, derivative=1)) for k in range(1, 10)],
            dtype=float,
        )

        # Build fast 5th-order Taylor table using Ai''(u) = u Ai(u)
        mp.mp.dps = 18
        u_min = math.floor((self.zeros[-1] - 4.0) / h_u) * h_u
        u_top = math.ceil((u_max + 1.0) / h_u) * h_u
        self.h_u = h_u
        self.u_nodes = np.arange(u_min, u_top + 0.5 * h_u, h_u)
        self.ai_nodes = np.array([float(mp.airyai(float(u))) for u in self.u_nodes])
        self.aip_nodes = np.array(
            [float(mp.airyai(float(u), derivative=1)) for u in self.u_nodes]
        )

        # Verify table accuracy against direct mpmath
        u_test = np.linspace(u_min + 0.2, u_top - 0.2, 60)
        exact_test = np.array([float(mp.airyai(float(u))) for u in u_test])
        err = float(np.max(np.abs(self.ai(u_test) - exact_test)))
        if err > 1e-10:
            raise AssertionError(f"Airy Taylor evaluator error {err:.3e} exceeds 1e-10")

    def ai(self, u_arr: np.ndarray | float) -> np.ndarray:
        """Evaluate Ai(u) accurately on a numpy array via 5th-order Airy Taylor series."""
        u = np.asarray(u_arr, dtype=float)
        idx = np.clip(
            np.round((u - self.u_nodes[0]) / self.h_u).astype(int),
            0,
            len(self.u_nodes) - 1,
        )
        u0 = self.u_nodes[idx]
        du = u - u0
        f0 = self.ai_nodes[idx]
        f1 = self.aip_nodes[idx]
        f2 = u0 * f0
        f3 = f0 + u0 * f1
        f4 = 2.0 * f1 + (u0 ** 2) * f0
        f5 = 4.0 * u0 * f0 + (2.0 + u0 ** 2) * f1
        return f0 + du * (
            f1 + du * (f2 / 2.0 + du * (f3 / 6.0 + du * (f4 / 24.0 + du * f5 / 120.0)))
        )

    def psi_n(self, n: int, x_over_L: np.ndarray) -> np.ndarray:
        """Evaluate sqrt(L) * psi_n(x) for x >= 0 (0 for x < 0)."""
        x = np.asarray(x_over_L, dtype=float)
        out = np.zeros_like(x)
        mask = x >= 0.0
        out[mask] = self.norms[n - 1] * self.ai(x[mask] + self.zeros[n - 1])
        return out


def simpson_weights(x_grid: np.ndarray) -> np.ndarray:
    """Composite Simpson quadrature weights on a uniform grid with odd length."""
    n = len(x_grid)
    if n % 2 == 0:
        raise ValueError("Composite Simpson rule requires an odd number of grid points")
    dx = float(x_grid[1] - x_grid[0])
    w = np.ones(n, dtype=float)
    w[1:-1:2] = 4.0
    w[2:-2:2] = 2.0
    return w * (dx / 3.0)


# ---------------------------------------------------------------------------
# Figure 1: Bloch-sphere stereographic projection (meridian slice)
# ---------------------------------------------------------------------------
def make_fig1_bloch_stereographic(out_dir: Path) -> None:
    print("\n=== Figure 1: Bloch-sphere stereographic projection ===")
    theta_deg = 60.0
    theta = math.radians(theta_deg)
    half_deg = 0.5 * theta_deg
    px = math.sin(theta)
    pz = math.cos(theta)
    z_proj = math.tan(0.5 * theta)
    print(f"  theta = {theta_deg:.1f} deg, theta/2 = {half_deg:.1f} deg")
    print(f"  State on unit meridian: (sin theta, cos theta) = ({px:.6f}, {pz:.6f})")
    print(f"  Stereographic radius |z| = tan(theta/2) = {z_proj:.6f}")
    print("  Cardinal mappings: |0> -> 0, |+x> -> +1, |-x> -> -1, |1> -> infinity")

    fig, ax = plt.subplots(figsize=(6.7, 5.4))
    ax.set_aspect("equal")
    clean_axes(ax)
    ax.set_xlim(-1.78, 2.26)
    ax.set_ylim(-1.38, 1.38)

    # Shaded interior of Bloch meridian disc
    disc = Circle((0.0, 0.0), 1.0, fc=BLUE_PALE, ec=NAVY, lw=1.8, alpha=0.45, zorder=1)
    ax.add_patch(disc)
    ring = Circle((0.0, 0.0), 1.0, fc="none", ec=NAVY, lw=1.9, zorder=3)
    ax.add_patch(ring)

    # Vertical Z axis and horizontal equatorial projection line Z = 0
    ax.plot([0.0, 0.0], [-1.18, 1.22], color=GREY_LINE, lw=1.2, ls="--", zorder=2)
    arrow(ax, (-1.52, 0.0), (1.92, 0.0), color=TEAL, lw=1.9, ms=13, z=4)
    ax.text(
        1.20,
        0.13,
        "Equatorial\n$z$-plane ($Z = 0$)",
        color=TEAL,
        fontsize=9.5,
        ha="left",
        va="bottom",
    )

    # Radius from origin to state P
    ax.plot([0.0, px], [0.0, pz], color=NAVY, lw=1.4, ls="--", zorder=4)

    # Projection ray from South pole (0, -1) through P = (px, pz)
    t_ext = 1.16
    ray_end = (t_ext * px, -1.0 + t_ext * (1.0 + pz))
    arrow(ax, (0.0, -1.0), ray_end, color=AMBER, lw=2.1, ms=13, z=5)

    # Angle arcs: central angle theta at (0, 0) and inscribed angle theta/2 at (0, -1)
    arc_theta = Arc(
        (0.0, 0.0), 0.56, 0.56, angle=0.0,
        theta1=90.0 - theta_deg, theta2=90.0,
        color=NAVY, lw=1.5, zorder=5,
    )
    ax.add_patch(arc_theta)
    ax.text(0.16, 0.34, r"$\theta = 60^\circ$", color=NAVY, fontsize=9.5, ha="left", va="bottom")

    arc_half = Arc(
        (0.0, -1.0), 0.78, 0.78, angle=0.0,
        theta1=90.0 - half_deg, theta2=90.0,
        color=AMBER, lw=1.6, zorder=5,
    )
    ax.add_patch(arc_half)
    ax.text(
        -0.06,
        -0.55,
        r"$\theta/2 = 30^\circ$",
        color=AMBER,
        fontsize=9.5,
        ha="right",
        va="center",
    )
    ax.plot([-0.04, 0.09], [-0.55, -0.62], color=AMBER, lw=0.9, zorder=5)

    # Key points
    ax.scatter([0.0], [1.0], s=46, color=NAVY, zorder=7)
    ax.text(-0.08, 1.07, r"$\vert{}0\rangle$ (North pole)", color=NAVY, fontsize=10.0, ha="right", va="bottom")

    ax.scatter([0.0], [-1.0], s=52, facecolor="white", edgecolor=AMBER, lw=2.1, zorder=8)
    ax.text(0.0, -1.16, r"$\vert{}1\rangle$ (South pole, $z \to \infty$)", color=TEXT, fontsize=9.5, ha="center", va="top")

    # Origin |0> -> 0 and equator points |+-x> -> +-1
    ax.scatter([0.0], [0.0], s=36, color=TEAL, zorder=7)
    ax.text(-0.07, -0.08, r"$\vert{}0\rangle \mapsto 0$", color=TEAL, fontsize=9.5, ha="right", va="top")

    ax.scatter([-1.0, 1.0], [0.0, 0.0], s=42, color=NAVY, zorder=7)
    ax.text(-1.03, 0.09, r"$\vert{}-x\rangle \mapsto -1$", color=NAVY, fontsize=9.5, ha="right", va="bottom")
    ax.text(1.06, -0.09, r"$\vert{}+x\rangle \mapsto +1$", color=NAVY, fontsize=9.5, ha="left", va="top")

    # State P on sphere and stereographic image z on equator
    ax.scatter([px], [pz], s=50, color=NAVY, zorder=8)
    ax.text(px + 0.10, pz + 0.03, r"State $(\theta = 60^\circ)$", color=NAVY, fontsize=9.5, ha="left", va="bottom")

    ax.scatter([z_proj], [0.0], s=52, color=RED, zorder=8)
    label_box(
        ax,
        0.92,
        -0.60,
        rf"$\vert{{}}z\vert{{}} = \tan(\theta/2) \approx {z_proj:.2f}$",
        color=RED,
        fc="white",
        ec=RED_MID,
        fs=9.5,
        ha="left",
    )
    arrow(ax, (1.02, -0.47), (z_proj + 0.04, -0.04), color=RED, lw=1.1, ms=9, z=6)

    save_fig(fig, out_dir, "quantum1_bloch_stereographic.png")


# ---------------------------------------------------------------------------
# Figure 2: POVM unambiguous state discrimination
# ---------------------------------------------------------------------------
def make_fig2_povm_discrimination(out_dir: Path) -> None:
    print("\n=== Figure 2: POVM unambiguous state discrimination ===")
    c_max = math.sqrt(2.0) / (1.0 + math.sqrt(2.0))
    p_max = 0.5 * c_max
    p_proj = 0.25

    k0 = np.array([[1.0], [0.0]])
    k1 = np.array([[0.0], [1.0]])
    kp = np.array([[1.0], [1.0]]) / math.sqrt(2.0)
    km = np.array([[1.0], [-1.0]]) / math.sqrt(2.0)

    E1 = c_max * (k0 @ k0.T)
    E2 = c_max * (km @ km.T)
    E3 = np.eye(2) - E1 - E2
    if abs(float((k1.T @ E1 @ k1).item())) > 1e-14 or abs(float((kp.T @ E2 @ kp).item())) > 1e-14:
        raise AssertionError("POVM zero-error orthogonality check failed")
    if abs(float((kp.T @ E1 @ kp).item()) - p_max) > 1e-14 or abs(float((k1.T @ E2 @ k1).item()) - p_max) > 1e-14:
        raise AssertionError("POVM unambiguous probability check failed")
    eigvals, eigvecs = np.linalg.eigh(E3)
    v3 = eigvecs[:, 1]
    if v3[1] < 0:
        v3 = -v3
    ang_e3 = math.degrees(math.atan2(float(v3[1]), float(v3[0])))

    print(f"  c_max = sqrt(2)/(1 + sqrt(2)) = {c_max:.6f}")
    print(f"  Unambiguous success rate P(c_max) = c_max / 2 = {p_max:.6f} ({100*p_max:.2f}%)")
    print(f"  Projective success rate = {p_proj:.6f} ({100*p_proj:.2f}%)")
    print(f"  E_3 eigenvalues at c_max: min = {eigvals[0]:.3e}, max = {eigvals[1]:.6f}")
    print(f"  E_3 rank-1 axis angle in (|0>, |1>) plane = {ang_e3:.2f} deg")

    fig, (ax_a, ax_b) = plt.subplots(
        1, 2, figsize=(10.2, 4.3), gridspec_kw={"width_ratios": [1.08, 1.12], "wspace": 0.34}
    )

    # Panel (a): Real 2D ket-plane geometry
    ax_a.set_aspect("equal")
    clean_axes(ax_a)
    ax_a.set_xlim(-0.38, 1.82)
    ax_a.set_ylim(-0.94, 1.28)
    ax_a.set_title("(a) Real ket-plane geometry", fontsize=10.5, pad=6, color=TEXT)

    th_arc = np.linspace(math.radians(-62.0), math.radians(105.0), 200)
    ax_a.plot(np.cos(th_arc), np.sin(th_arc), color=GREY_LINE, lw=1.2, ls="--", zorder=1)
    ax_a.plot([-0.24, 1.16], [0.0, 0.0], color=GREY_LINE, lw=0.9, zorder=1)
    ax_a.plot([0.0, 0.0], [-0.82, 1.14], color=GREY_LINE, lw=0.9, zorder=1)

    # Small right-angle markers at origin: |0> perp |1> and |-> perp |+>
    sq = 0.085
    ax_a.plot([sq, sq, 0.0], [0.0, sq, sq], color=TEAL, lw=1.1, zorder=3)
    u_p = np.array([1.0, 1.0]) / math.sqrt(2.0)
    u_m = np.array([1.0, -1.0]) / math.sqrt(2.0)
    p_ra = np.vstack([sq * u_p, sq * (u_p + u_m), sq * u_m])
    ax_a.plot(p_ra[:, 0], p_ra[:, 1], color=BLUE, lw=1.1, zorder=3)

    # Input states |1> (90 deg) and |+> (45 deg)
    arrow(ax_a, (0.0, 0.0), (0.0, 1.0), color=NAVY, lw=2.3, ms=14, z=6)
    ax_a.text(-0.05, 1.05, r"Input $\vert{}1\rangle$", color=NAVY, fontsize=10.0, ha="right", va="bottom")

    arrow(ax_a, (0.0, 0.0), tuple(u_p), color=NAVY, lw=2.3, ms=14, z=6)
    ax_a.text(0.75, 0.72, r"Input $\vert{}+\rangle$", color=NAVY, fontsize=10.0, ha="left", va="bottom")

    # POVM measurement directions: |0> (0 deg), |-> (-45 deg), and E_3 bisector (67.5 deg)
    arrow(ax_a, (0.0, 0.0), (1.0, 0.0), color=TEAL, lw=2.0, ms=13, z=5)
    ax_a.text(
        1.04,
        0.02,
        "$E_1 = c\\vert{}0\\rangle\\langle 0\\vert{}$\n($\\perp\\vert{}1\\rangle$: certifies $\\vert{}+\\rangle$)",
        color=TEAL,
        fontsize=9.2,
        ha="left",
        va="center",
    )

    arrow(ax_a, (0.0, 0.0), tuple(u_m), color=BLUE, lw=2.0, ms=13, z=5)
    ax_a.text(
        0.74,
        -0.72,
        "$E_2 = c\\vert{}-\\rangle\\langle -\\vert{}$\n($\\perp\\vert{}+\\rangle$: certifies $\\vert{}1\\rangle$)",
        color=BLUE,
        fontsize=9.2,
        ha="left",
        va="top",
    )

    arrow(ax_a, (0.0, 0.0), tuple(v3), color=AMBER, lw=1.9, ms=12, ls="--", z=5)
    ax_a.text(
        float(v3[0]) + 0.05,
        float(v3[1]) + 0.06,
        r"$E_3$ axis ($67.5^\circ$)",
        color=AMBER,
        fontsize=9.5,
        ha="left",
        va="bottom",
    )

    # Panel (b): P(c) and lambda_min(E_3)(c) vs c in [0, 0.7]
    style_plot_axes(ax_b)
    ax_b.set_title(r"(b) Positivity ceiling on weight $c$", fontsize=10.5, pad=6, color=TEXT)
    c_valid = np.linspace(0.0, c_max, 300)
    c_over = np.linspace(c_max, 0.70, 120)

    lam_min = lambda c_arr: 1.0 - c_arr * (1.0 + 1.0 / math.sqrt(2.0))
    prob_c = lambda c_arr: 0.5 * c_arr

    ax_b.axvspan(c_max, 0.70, color=RED_LIGHT, alpha=0.45, zorder=1)
    ax_b.axhline(0.0, color=SLATE, lw=0.9, zorder=2)
    ax_b.axhline(p_proj, color=NAVY, lw=1.2, ls=":", zorder=2)
    ax_b.text(0.02, p_proj + 0.025, r"Projective limit $0.25$", color=NAVY, fontsize=9.2, ha="left", va="bottom")

    ax_b.plot(c_valid, lam_min(c_valid), color=AMBER, lw=2.2, zorder=4, label=r"$\lambda_{\min}(E_3) = 1 - c(1 + 1/\sqrt{2})$")
    ax_b.plot(c_over, lam_min(c_over), color=AMBER, lw=1.5, ls="--", zorder=3)

    ax_b.plot(c_valid, prob_c(c_valid), color=TEAL, lw=2.3, zorder=5, label=r"Unambiguous rate $P(c) = c/2$")
    ax_b.plot(c_over, prob_c(c_over), color=TEAL, lw=1.4, ls="--", alpha=0.6, zorder=3)

    ax_b.plot([c_max, c_max], [0.0, p_max], color=SLATE, lw=1.2, ls="--", zorder=4)
    ax_b.scatter([c_max], [0.0], s=42, color=AMBER, zorder=6)
    ax_b.scatter([c_max], [p_max], s=46, color=TEAL, zorder=6)

    ax_b.text(c_max - 0.015, -0.06, rf"$c_{{\max}} \approx {c_max:.3f}$", color=AMBER, fontsize=9.5, ha="right", va="top")
    label_box(
        ax_b,
        0.43,
        0.43,
        rf"$P(c_{{\max}}) \approx {p_max:.3f}$",
        color=TEAL,
        fc="white",
        ec=TEAL,
        fs=9.5,
    )
    arrow(ax_b, (0.505, 0.39), (c_max - 0.01, p_max + 0.015), color=TEAL, lw=1.2, ms=10, z=5)

    ax_b.text(0.643, 0.77, "Unphysical\n($\\lambda_{\\min} < 0$)", color=RED, fontsize=9.0, ha="center", va="center")

    ax_b.set_xlim(0.0, 0.70)
    ax_b.set_ylim(-0.22, 1.05)
    ax_b.set_xlabel(r"POVM weight $c$")
    ax_b.set_ylabel("Probability / eigenvalue")
    ax_b.legend(loc="upper left", frameon=True, facecolor="white", edgecolor=GREY_LINE, fontsize=9.0)

    save_fig(fig, out_dir, "quantum1_povm_discrimination.png")


# ---------------------------------------------------------------------------
# Figure 3: Phase velocity vs group velocity in a dispersing matter wave
# ---------------------------------------------------------------------------
def make_fig3_phase_group_velocity(out_dir: Path) -> None:
    print("\n=== Figure 3: Phase velocity vs group velocity ===")
    s0 = 2.0
    k0 = 5.0
    vg = k0
    vp = 0.5 * k0
    times = [0.0, 0.8, 1.6]
    xs_full = np.linspace(-20.0, 28.0, 48001)
    plot_mask = (xs_full >= -5.4) & (xs_full <= 14.4)
    xs = xs_full[plot_mask]

    print(f"  Dispersion parabola tangent x-intercept = 0.500 k_0 => v_g / v_p = {vg / vp:.3f}")
    print(f"  Gaussian packet parameters: sigma_0 = {s0:.2f} ell, k_0 = {k0:.2f} / ell, v_g = {vg:.2f}, v_p = {vp:.2f}")

    snapshots = []
    for t in times:
        d = s0 + 1j * t / (2.0 * s0)
        psi_full = ((2.0 * math.pi) ** (-0.25)) * (d ** (-0.5)) * np.exp(
            -((xs_full - k0 * t) ** 2) / (4.0 * s0 * d) + 1j * k0 * (xs_full - 0.5 * k0 * t)
        )
        norm_val = float(np.trapezoid(np.abs(psi_full) ** 2, xs_full))
        if abs(norm_val - 1.0) > 1e-10:
            raise AssertionError(f"Free packet norm {norm_val} drifted at t={t}")
        psi = psi_full[plot_mask]
        re_psi = np.real(psi)
        env = np.abs(psi)
        idx_center = int(round((vp * t - xs[0]) / (xs[1] - xs[0])))
        win = slice(max(0, idx_center - 400), min(len(xs), idx_center + 400))
        rel_idx = int(np.argmax(re_psi[win]))
        x_crest = float(xs[win][rel_idx])
        y_crest = float(re_psi[win][rel_idx])
        sigma_t = s0 * math.sqrt(1.0 + (t / (2.0 * s0 ** 2)) ** 2)
        print(
            f"  t = {t:.1f}: envelope x_g = {vg * t:.3f}, v_p*t = {vp * t:.3f}, "
            f"tracked Re(Psi) crest = {x_crest:.3f} (amp/peak = {y_crest / float(np.max(env)):.3f}), "
            f"sigma(t) = {sigma_t:.3f}"
        )
        snapshots.append((t, re_psi, env, vg * t, x_crest, y_crest))

    fig, (ax_a, ax_b) = plt.subplots(
        1, 2, figsize=(10.2, 4.6), gridspec_kw={"width_ratios": [0.92, 1.38], "wspace": 0.22}
    )

    # Panel (a): Quadratic dispersion curve
    style_plot_axes(ax_a)
    ax_a.set_title(r"(a) Dispersion $\omega(k) = \hbar k^2 / (2m)$", fontsize=10.5, pad=6)
    kk = np.linspace(0.0, 1.40, 300)
    ax_a.plot(kk, kk ** 2, color=NAVY, lw=2.3, zorder=4, label=r"Matter wave: $\omega \propto k^2$")

    k_sec = np.linspace(0.0, 1.32, 50)
    ax_a.plot(k_sec, k_sec, color=AMBER, lw=1.7, ls="--", zorder=5)
    k_tan = np.linspace(0.50, 1.40, 50)
    ax_a.plot(k_tan, 2.0 * k_tan - 1.0, color=TEAL, lw=2.0, zorder=5)

    ax_a.plot([1.0, 1.0], [0.0, 1.0], color=GREY_LINE, lw=1.0, ls="--", zorder=2)
    ax_a.scatter([1.0], [1.0], s=48, color=NAVY, zorder=7)
    ax_a.scatter([0.5], [0.0], s=42, color=TEAL, zorder=7)

    ax_a.text(0.47, 0.56, "Secant slope\n$v_p = \\omega_0 / k_0$", color=AMBER, fontsize=9.3, ha="right", va="bottom")
    ax_a.text(1.06, 0.86, "Tangent slope\n$v_g = d\\omega/dk = 2v_p$", color=TEAL, fontsize=9.3, ha="left", va="top")

    ax_a.set_xlim(0.0, 1.42)
    ax_a.set_ylim(0.0, 2.02)
    ax_a.set_xticks([0.0, 0.5, 1.0])
    ax_a.set_xticklabels([r"$0$", r"$k_0/2$", r"$k_0$"])
    ax_a.set_yticks([0.0, 1.0, 2.0])
    ax_a.set_yticklabels([r"$0$", r"$\omega_0$", r"$2\omega_0$"])
    ax_a.set_xlabel(r"Wavenumber $k$")
    ax_a.set_ylabel(r"Angular frequency $\omega(k)$")
    ax_a.legend(loc="upper left", frameon=True, facecolor="white", edgecolor=GREY_LINE, fontsize=9.0)

    # Panel (b): Three vertically stacked snapshots (top to bottom: t = 0, 0.8, 1.6)
    style_plot_axes(ax_b)
    ax_b.spines["left"].set_visible(False)
    ax_b.set_yticks([])
    ax_b.set_title(r"(b) Envelope ($v_g$) outruns individual phase crests ($v_p = v_g/2$)", fontsize=10.5, pad=6)

    y_bases = [2.40, 1.20, 0.00]
    amp_scale = 0.72

    xg_pts = []
    xp_pts = []
    for (t, re_psi, env, xg_t, xc_t, yc_t), yb in zip(snapshots, y_bases):
        ax_b.axhline(yb, color=GREY_LINE, lw=0.9, zorder=1)
        ax_b.fill_between(xs, yb - amp_scale * env, yb + amp_scale * env, color=BLUE_PALE, zorder=2)
        ax_b.plot(xs, yb + amp_scale * env, color=NAVY, lw=1.15, zorder=3)
        ax_b.plot(xs, yb - amp_scale * env, color=NAVY, lw=1.15, zorder=3)
        ax_b.plot(xs, yb + amp_scale * re_psi, color=BLUE, lw=1.45, zorder=4)

        env_pk = float(np.max(env))
        xg_pts.append((xg_t, yb + amp_scale * env_pk))
        xp_pts.append((xc_t, yb + amp_scale * yc_t))

        ax_b.scatter([xg_t], [yb + amp_scale * env_pk], s=36, color=TEAL, zorder=7)
        ax_b.scatter([xc_t], [yb + amp_scale * yc_t], s=40, color=RED, zorder=8)

        t_lbl = r"$t = 0$" if t == 0.0 else rf"$t = {t:.1f}\,\tau_0$"
        ax_b.text(-5.0, yb + 0.34, t_lbl, color=TEXT, fontsize=9.5, ha="left", va="bottom")

    ax_b.plot([p[0] for p in xg_pts], [p[1] for p in xg_pts], color=TEAL, lw=1.6, ls="--", zorder=6)
    ax_b.plot([p[0] for p in xp_pts], [p[1] for p in xp_pts], color=AMBER, lw=1.7, ls="--", zorder=6)

    ax_b.text(8.35, y_bases[2] + 0.44, "Envelope peak\n($x = v_g t = 8.0\\,\\ell$)", color=TEAL, fontsize=9.2, ha="left", va="bottom")
    ax_b.text(3.75, y_bases[2] - 0.50, "Tracked crest ($x \\approx 4.0\\,\\ell$, $v_p = v_g/2$)", color=RED, fontsize=9.2, ha="center", va="top")

    ax_b.set_xlim(-5.2, 14.2)
    ax_b.set_ylim(-0.78, 3.12)
    ax_b.set_xlabel(r"Position $x / \ell$ ($\tau_0 = m\ell^2 / \hbar$)")

    save_fig(fig, out_dir, "quantum1_phase_group_velocity.png")


# ---------------------------------------------------------------------------
# Figure 4 (Fig A): Airy ground state psi_1 (0 interior nodes)
# ---------------------------------------------------------------------------
def make_fig4_airy_ground_state(out_dir: Path, basis: AiryBasis) -> None:
    print("\n=== Figure 4 (Fig A): Airy ground state psi_1 ===")
    a1 = basis.zeros[0]
    x1 = abs(a1)
    n1 = basis.norms[0]
    x_peak = basis.deriv_zeros[0] - a1
    psi_peak = float(n1 * basis.ai(np.array([basis.deriv_zeros[0]]))[0])
    rho_peak = psi_peak ** 2
    psi_tp = n1 * basis.ai0
    p_tunnel = (basis.aip0 / basis.ai_primes[0]) ** 2

    print(f"  a_1 = {a1:.6f}, turning point x_1 / L = {x1:.6f}, E_1 / (gL) = {x1:.6f}")
    print(f"  N_1 * sqrt(L) = {n1:.6f}, peak at x / L = {x_peak:.6f} (L|psi_1|^2 = {rho_peak:.6f})")
    print(f"  At turning point x_1: sqrt(L)*psi_1(x_1) = {psi_tp:.6f}, L|psi_1(x_1)|^2 = {psi_tp**2:.6f}")
    print(f"  Tunneling fraction P(x > x_1) = {p_tunnel:.6f} ({100*p_tunnel:.2f}%)")

    x_neg = np.linspace(-3.5, 0.0, 450)
    x_pos = np.linspace(0.0, 6.2, 850)
    psi_neg_disc = n1 * basis.ai(x_neg + a1)
    psi_pos = n1 * basis.ai(x_pos + a1)
    rho_pos = psi_pos ** 2

    fig, (ax_top, ax_bot) = plt.subplots(
        2, 1, figsize=(8.4, 5.6), sharex=True, gridspec_kw={"height_ratios": [1.35, 1.0], "hspace": 0.12}
    )

    # Panel (a): Potential, E_1 baseline, discarded x < 0 Airy tail, and psi_1(x)
    style_plot_axes(ax_top)
    s1 = 2.05
    ax_top.axvspan(-3.5, 0.0, color=GREY_WALL, zorder=1)
    ax_top.axvline(0.0, color=SLATE, lw=2.0, zorder=4)
    ax_top.axvline(x1, color=RED, lw=1.2, ls=":", zorder=3)

    # Linear potential V(x) = g x
    ax_top.plot(x_pos, x_pos, color=SLATE, lw=1.8, zorder=3)
    ax_top.text(1.42, 1.16, r"$V(x) = gx$", color=SLATE, fontsize=10.0, ha="left", va="top")

    # Energy baseline E_1
    ax_top.plot([-3.5, 0.0], [x1, x1], color=AMBER, lw=1.0, ls=":", alpha=0.65, zorder=2)
    ax_top.plot([0.0, 6.2], [x1, x1], color=AMBER, lw=1.5, ls="--", zorder=3)
    ax_top.text(6.08, x1 - 0.18, rf"$E_1 = \vert{{}}a_1\vert{{}}gL \approx {x1:.2f}\,gL$", color=AMBER, fontsize=9.5, ha="right", va="top")

    # Discarded x < 0 continuation and physical psi_1(x)
    ax_top.plot(x_neg, x1 + s1 * psi_neg_disc, color=BLUE_MID, lw=1.6, ls="--", zorder=4)
    ax_top.plot([-3.5, 0.0], [x1, x1], color=NAVY, lw=2.3, zorder=5)
    ax_top.plot(x_pos, x1 + s1 * psi_pos, color=NAVY, lw=2.4, zorder=6)

    # Markers at 1st zero on wall, turning point on V(x), and inflection point on psi_1
    ax_top.scatter([0.0], [x1], s=42, facecolor="white", edgecolor=NAVY, lw=1.8, zorder=7)
    ax_top.scatter([x1], [x1], s=44, color=RED, zorder=7)
    ax_top.scatter([x1], [x1 + s1 * psi_tp], s=40, facecolor="white", edgecolor=RED, lw=1.8, zorder=7)

    ax_top.text(-1.75, 5.15, "Hard wall\n($V = \\infty,\\; x < 0$)", color=SLATE, fontsize=9.5, ha="center", va="top")
    ax_top.text(-1.75, 0.55, "Discarded $x < 0$ part\nof $\\mathrm{Ai}(x/L + a_1)$", color=BLUE, fontsize=9.2, ha="center", va="center")
    ax_top.text(1.18, x1 + s1 * psi_peak + 0.22, r"$\psi_1(x)$ (0 interior nodes)", color=NAVY, fontsize=9.8, ha="center", va="bottom")
    ax_top.text(
        2.40,
        4.55,
        rf"Inflection ($x_1 \approx {x1:.2f}\,L$)",
        color=RED,
        fontsize=9.3,
        ha="left",
        va="bottom",
        bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none"),
    )
    arrow(ax_top, (2.56, 4.46), (x1 + 0.05, x1 + s1 * psi_tp + 0.12), color=RED, lw=1.1, ms=9, z=7)

    ax_top.text(1.17, 5.72, "Allowed ($E_1 > gx$)", color=TEAL, fontsize=9.2, ha="center", va="top")
    ax_top.text(3.75, 5.72, "Forbidden ($E_1 < gx$)", color=AMBER, fontsize=9.2, ha="center", va="top")

    ax_top.set_ylim(-0.35, 5.95)
    ax_top.set_ylabel(r"Energy $E / (gL)$")
    ax_top.text(-3.32, 5.70, "(a)", fontsize=10.5, fontweight="bold", color=TEXT, ha="left", va="top")

    # Panel (b): Quantitative probability density L |psi_1(x)|^2
    style_plot_axes(ax_bot)
    ax_bot.axvspan(-3.5, 0.0, color=GREY_WALL, zorder=1)
    ax_bot.axvline(0.0, color=SLATE, lw=2.0, zorder=4)
    ax_bot.axvline(x1, color=RED, lw=1.2, ls=":", zorder=3)
    ax_bot.axhline(0.0, color=GREY_LINE, lw=0.9, zorder=2)

    m_allow = x_pos <= x1
    m_forbid = x_pos >= x1
    ax_bot.fill_between(x_pos[m_allow], 0.0, rho_pos[m_allow], color=TEAL_LIGHT, zorder=2)
    ax_bot.fill_between(x_pos[m_forbid], 0.0, rho_pos[m_forbid], color=AMBER_LIGHT, zorder=2)
    ax_bot.plot([-3.5, 0.0], [0.0, 0.0], color=TEAL, lw=2.2, zorder=5)
    ax_bot.plot(x_pos, rho_pos, color=TEAL, lw=2.3, zorder=5)

    ax_bot.scatter([x_peak], [rho_peak], s=40, color=TEAL, zorder=6)
    ax_bot.text(1.16, rho_peak + 0.025, rf"Peak at $x \approx {x_peak:.2f}\,L$ ({rho_peak:.2f})", color=TEAL, fontsize=9.3, ha="center", va="bottom")
    ax_bot.text(3.15, 0.19, rf"Tunneling tail: ${100*p_tunnel:.1f}\%$", color=AMBER, fontsize=9.5, ha="left", va="center")
    arrow(ax_bot, (3.10, 0.175), (2.68, 0.095), color=AMBER, lw=1.1, ms=9, z=6)

    ax_bot.set_xlim(-3.5, 6.2)
    ax_bot.set_ylim(-0.03, 0.70)
    ax_bot.set_xlabel(r"Position $x / L$")
    ax_bot.set_ylabel(r"Density $L\vert{}\psi_1(x)\vert{}^2$")
    ax_bot.text(-3.32, 0.635, "(b)", fontsize=10.5, fontweight="bold", color=TEXT, ha="left", va="top")

    save_fig(fig, out_dir, "quantum1_airy_ground_state.png")


# ---------------------------------------------------------------------------
# Figure 5 (Prop 2): Quantum bouncing ball spacetime evolution
# ---------------------------------------------------------------------------
def make_fig5_bouncing_ball(out_dir: Path, basis: AiryBasis) -> None:
    print("\n=== Figure 5 (Prop 2): Quantum bouncing ball ===")
    h0 = 10.0
    sigma = 1.0
    x_max = 35.0
    nx = 7001
    xg = np.linspace(0.0, x_max, nx)
    ws = simpson_weights(xg)

    psi0 = np.exp(-((xg - h0) ** 2) / (4.0 * sigma ** 2))
    psi0 /= math.sqrt(float(np.sum(ws * (psi0 ** 2))))

    n_use = 60
    n_chk = 80
    psi_mat = np.array([basis.psi_n(n, xg) for n in range(1, n_chk + 1)])
    cn = np.sum(ws * psi_mat * psi0[None, :], axis=1)
    prob_sum_60 = float(np.sum(np.abs(cn[:n_use]) ** 2))
    if abs(1.0 - prob_sum_60) > 1e-10:
        raise AssertionError(f"Incomplete basis at N=60: sum={prob_sum_60}")

    tau_fall = math.sqrt(h0)
    t_period = 2.0 * tau_fall
    print(f"  Gaussian h = {h0:.2f} L, sigma = {sigma:.2f} L; sum_{'{n<=60}'} |c_n|^2 = {prob_sum_60:.10f}")
    print(f"  Classical fall time tau_fall = sqrt(10) = {tau_fall:.6f}, period = {t_period:.6f}")

    # Evaluate spacetime map on x in [0, 14.5], tau in [0, 13.0]
    mask_plot = xg <= 14.6
    x_plot = xg[mask_plot]
    psi_mat_60 = psi_mat[:n_use]
    energies = np.abs(basis.zeros[:n_use])

    taus = np.linspace(0.0, 13.0, 261)
    phases = np.exp(-1j * energies[:, None] * taus[None, :])
    weights = cn[:n_use, None] * phases
    psi_xt_full = psi_mat_60.T @ weights
    rho_full = np.abs(psi_xt_full) ** 2
    rho_plot = rho_full[mask_plot, :]

    # Unitarity and truncation check against N = 80 at bounce tau_fall
    psi_impact_80 = psi_mat.T @ (cn * np.exp(-1j * np.abs(basis.zeros[:n_chk]) * tau_fall))
    psi_impact_60 = psi_mat_60.T @ (cn[:n_use] * np.exp(-1j * energies * tau_fall))
    trunc_diff = float(np.max(np.abs(np.abs(psi_impact_80) ** 2 - np.abs(psi_impact_60) ** 2)))
    norms_t = ws @ rho_full
    max_norm_err = float(np.max(np.abs(norms_t - 1.0)))
    print(f"  Max norm drift over tau in [0, 13]: {max_norm_err:.3e}; trunc diff (60 vs 80) = {trunc_diff:.3e}")

    x_mean_t = (ws * xg) @ rho_full
    t_mod = np.mod(taus, t_period)
    x_cl_t = np.where(
        t_mod <= tau_fall,
        h0 - t_mod ** 2,
        2.0 * tau_fall * (t_mod - tau_fall) - (t_mod - tau_fall) ** 2,
    )

    snap_taus = [0.0, tau_fall, 2.0 * tau_fall]
    snap_data = []
    for st in snap_taus:
        ph_s = np.exp(-1j * energies * st)
        rho_s_full = np.abs(psi_mat_60.T @ (cn[:n_use] * ph_s)) ** 2
        xm_s = float(np.sum(ws * xg * rho_s_full))
        rho_s = rho_s_full[mask_plot]
        pk_idx = int(np.argmax(rho_s))
        print(
            f"  Snapshot tau = {st:.3f}: <x>/L = {xm_s:.3f}, "
            f"max L|Psi|^2 = {float(rho_s[pk_idx]):.3f} at x/L = {float(x_plot[pk_idx]):.2f}"
        )
        snap_data.append((st, rho_s, xm_s))

    fig = plt.figure(figsize=(10.6, 4.6))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.42, 1.0], wspace=0.33)

    # Panel (a): Spacetime density map
    ax_a = fig.add_subplot(gs[0, 0])
    style_plot_axes(ax_a)
    ax_a.set_title(r"(a) Spacetime probability density $L\vert{}\Psi(x, t)\vert{}^2$", fontsize=10.5, pad=6)

    im = ax_a.pcolormesh(
        taus,
        x_plot,
        rho_plot,
        cmap=HOUSE_CMAP,
        vmin=0.0,
        vmax=0.50,
        shading="gouraud",
        rasterized=True,
    )
    cbar = fig.colorbar(im, ax=ax_a, pad=0.02, fraction=0.042)
    cbar.ax.tick_params(labelsize=9.0)

    ax_a.plot(taus, x_cl_t, color=AMBER, lw=2.0, ls="--", zorder=5, label=r"Classical $x_{\mathrm{cl}}(t)$")
    ax_a.plot(taus, x_mean_t, color=RED, lw=2.0, zorder=6, label=r"Quantum $\langle x(t)\rangle$")

    for st in snap_taus[1:]:
        ax_a.axvline(st, color=SLATE, lw=0.9, ls=":", alpha=0.8, zorder=4)

    ax_a.set_xlim(0.0, 13.0)
    ax_a.set_ylim(0.0, 14.5)
    ax_a.set_xlabel(r"Time $t / t_0$ ($t_0 = \hbar / gL$)")
    ax_a.set_ylabel(r"Height $x / L$")
    ax_a.legend(loc="upper right", frameon=True, facecolor="white", edgecolor=GREY_LINE, fontsize=9.0)

    # Panel (b): Three spatial snapshots on clean shared-x sub-rows
    gs_b = gs[0, 1].subgridspec(3, 1, hspace=0.22)
    snap_specs = [
        (r"$t = 0$ (released at $10\,L$)", 0.45, "left"),
        (rf"$t = {tau_fall:.2f}\,t_0$ (wall bounce)", 14.15, "right"),
        (rf"$t = {2.0*tau_fall:.2f}\,t_0$ (first apex)", 0.45, "left"),
    ]
    snap_colors = [(BLUE, BLUE_LIGHT), (NAVY, BLUE_LIGHT), (TEAL, TEAL_LIGHT)]

    for idx, ((st, rho_s, xm_s), (s_lbl, lbl_x, lbl_ha), (col_line, col_fill)) in enumerate(
        zip(snap_data, snap_specs, snap_colors)
    ):
        ax_s = fig.add_subplot(gs_b[idx, 0])
        style_plot_axes(ax_s)
        if idx == 0:
            ax_s.set_title(r"(b) Spatial snapshots $L\vert{}\Psi(x, t)\vert{}^2$", fontsize=10.5, pad=6)
        ax_s.fill_between(x_plot, 0.0, rho_s, color=col_fill, zorder=2)
        ax_s.plot(x_plot, rho_s, color=col_line, lw=1.8, zorder=4)
        ax_s.axvline(xm_s, color=RED, lw=1.3, ls="--", zorder=5)
        ax_s.text(lbl_x, 0.46, s_lbl, color=TEXT, fontsize=9.2, ha=lbl_ha, va="top")
        ax_s.set_xlim(0.0, 14.5)
        ax_s.set_ylim(0.0, 0.54)
        ax_s.set_yticks([0.0, 0.25, 0.50])
        if idx < 2:
            ax_s.tick_params(labelbottom=False)
        else:
            ax_s.set_xlabel(r"Height $x / L$")
        if idx == 1:
            ax_s.set_ylabel(r"$L\vert{}\Psi\vert{}^2$")

    save_fig(fig, out_dir, "quantum1_bouncing_ball.png")


# ---------------------------------------------------------------------------
# Figure 6 (Fig B): Airy fifth state psi_5 + classical density comparison
# ---------------------------------------------------------------------------
def make_fig6_airy_fifth_state(out_dir: Path, basis: AiryBasis) -> None:
    print("\n=== Figure 6 (Fig B): Airy fifth eigenstate psi_5 ===")
    a5 = basis.zeros[4]
    x5 = abs(a5)
    n5 = basis.norms[4]
    p_tunnel = (basis.aip0 / basis.ai_primes[4]) ** 2
    psi_tp = n5 * basis.ai0

    int_nodes = [basis.zeros[k] - a5 for k in (3, 2, 1, 0)]
    hump_xs = [basis.deriv_zeros[k] - a5 for k in (4, 3, 2, 1, 0)]
    hump_psis = [float(n5 * basis.ai(np.array([hx + a5]))[0]) for hx in hump_xs]

    print(f"  a_5 = {a5:.6f}, turning point x_5 / L = {x5:.6f}, E_5 / (gL) = {x5:.6f}")
    print(f"  N_5 * sqrt(L) = {n5:.6f}, tunneling fraction P(x > x_5) = {p_tunnel:.6f} ({100*p_tunnel:.2f}%)")
    print(f"  Interior nodes x / L: {[round(float(v), 4) for v in int_nodes]}")
    print(f"  5th hump peak at x / L = {hump_xs[-1]:.4f}, L|psi_5|^2 = {hump_psis[-1]**2:.4f}")

    # Lobe-by-lobe average of L|psi_5|^2 vs normalised classical density L P_cl(x)
    mp.mp.dps = 25
    lobe_edges = [0.0] + int_nodes + [x5]
    print("  Lobe-average comparison (quantum average of L|psi_5|^2 vs L*P_cl at lobe centre):")
    for k in range(5):
        xl, xr = lobe_edges[k], lobe_edges[k + 1]
        u1, u2 = xl + a5, xr + a5
        i1 = u1 * float(mp.airyai(u1)) ** 2 - float(mp.airyai(u1, derivative=1)) ** 2
        i2 = u2 * float(mp.airyai(u2)) ** 2 - float(mp.airyai(u2, derivative=1)) ** 2
        q_avg = (n5 ** 2) * (i2 - i1) / (xr - xl)
        x_mid = 0.5 * (xl + xr)
        pcl_mid = 1.0 / (2.0 * math.sqrt(x5 * (x5 - x_mid)))
        rel_diff = 100.0 * (q_avg - pcl_mid) / pcl_mid
        print(
            f"    Lobe {k+1} [{xl:.3f}, {xr:.3f}] (centre {x_mid:.3f} L): "
            f"<L|psi_5|^2> = {q_avg:.5f}, L*P_cl(centre) = {pcl_mid:.5f} (diff {rel_diff:+.2f}%)"
        )

    x_neg = np.linspace(-3.5, 0.0, 450)
    x_pos = np.linspace(0.0, 11.8, 1400)
    psi_neg_disc = n5 * basis.ai(x_neg + a5)
    psi_pos = n5 * basis.ai(x_pos + a5)
    rho_pos = psi_pos ** 2

    fig, (ax_top, ax_bot) = plt.subplots(
        2, 1, figsize=(9.2, 5.8), sharex=True, gridspec_kw={"height_ratios": [1.35, 1.0], "hspace": 0.12}
    )

    # Panel (a): Potential, E_5 baseline, discarded x < 0 Airy curve, and psi_5(x)
    style_plot_axes(ax_top)
    s5 = 3.55
    ax_top.axvspan(-3.5, 0.0, color=GREY_WALL, zorder=1)
    ax_top.axvline(0.0, color=SLATE, lw=2.0, zorder=4)
    ax_top.axvline(x5, color=RED, lw=1.2, ls=":", zorder=3)

    ax_top.plot(x_pos, x_pos, color=SLATE, lw=1.8, zorder=3)
    ax_top.text(4.85, 4.40, r"$V(x) = gx$", color=SLATE, fontsize=10.0, ha="left", va="top")

    ax_top.plot([-3.5, 0.0], [x5, x5], color=AMBER, lw=1.0, ls=":", alpha=0.65, zorder=2)
    ax_top.plot([0.0, 11.8], [x5, x5], color=AMBER, lw=1.5, ls="--", zorder=3)
    ax_top.text(11.6, x5 - 0.35, rf"$E_5 = \vert{{}}a_5\vert{{}}gL \approx {x5:.2f}\,gL$", color=AMBER, fontsize=9.5, ha="right", va="top")

    ax_top.plot(x_neg, x5 + s5 * psi_neg_disc, color=BLUE_MID, lw=1.55, ls="--", zorder=4)
    ax_top.plot([-3.5, 0.0], [x5, x5], color=NAVY, lw=2.3, zorder=5)
    ax_top.plot(x_pos, x5 + s5 * psi_pos, color=NAVY, lw=2.3, zorder=6)

    ax_top.scatter(int_nodes, [x5] * 4, s=34, facecolor="white", edgecolor=BLUE, lw=1.6, zorder=7)
    ax_top.scatter([x5], [x5], s=44, color=RED, zorder=7)
    ax_top.scatter([x5], [x5 + s5 * psi_tp], s=38, facecolor="white", edgecolor=RED, lw=1.7, zorder=7)

    ax_top.text(-1.75, 4.4, "Hard wall\n($V = \\infty,\\; x < 0$)", color=SLATE, fontsize=9.5, ha="center", va="center")
    ax_top.text(-1.75, 11.0, "Discarded\n$x < 0$ Airy part", color=BLUE, fontsize=9.2, ha="center", va="top")
    ax_top.text(2.55, 10.15, r"$\psi_5(x)$ (5 humps, 4 interior nodes)", color=NAVY, fontsize=9.6, ha="center", va="bottom")
    ax_top.text(
        7.70,
        10.35,
        f"Turning point\n$x_5 \\approx {x5:.2f}\\,L$",
        color=RED,
        fontsize=9.3,
        ha="right",
        va="bottom",
        bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none"),
    )
    arrow(ax_top, (7.66, 10.25), (x5 - 0.07, x5 + s5 * psi_tp + 0.18), color=RED, lw=1.1, ms=9, z=7)

    ax_top.text(3.8, 12.40, "Allowed ($E_5 > gx$)", color=TEAL, fontsize=9.2, ha="center", va="top")
    ax_top.text(9.35, 12.40, "Forbidden ($E_5 < gx$)", color=AMBER, fontsize=9.2, ha="center", va="top")

    ax_top.set_ylim(-0.6, 12.85)
    ax_top.set_ylabel(r"Energy $E / (gL)$")
    ax_top.text(-3.25, 12.40, "(a)", fontsize=10.5, fontweight="bold", color=TEXT, ha="left", va="top")

    # Panel (b): Probability density L |psi_5(x)|^2 + normalised classical density
    style_plot_axes(ax_bot)
    ax_bot.axvspan(-3.5, 0.0, color=GREY_WALL, zorder=1)
    ax_bot.axvline(0.0, color=SLATE, lw=2.0, zorder=4)
    ax_bot.axvline(x5, color=RED, lw=1.2, ls=":", zorder=3)
    ax_bot.axhline(0.0, color=GREY_LINE, lw=0.9, zorder=2)

    m_allow = x_pos <= x5
    m_forbid = x_pos >= x5
    ax_bot.fill_between(x_pos[m_allow], 0.0, rho_pos[m_allow], color=TEAL_LIGHT, zorder=2)
    ax_bot.fill_between(x_pos[m_forbid], 0.0, rho_pos[m_forbid], color=AMBER_LIGHT, zorder=2)
    ax_bot.plot([-3.5, 0.0], [0.0, 0.0], color=TEAL, lw=2.1, zorder=5)
    ax_bot.plot(x_pos, rho_pos, color=TEAL, lw=2.2, zorder=5, label=r"Quantum density $L\vert{}\psi_5(x)\vert{}^2$")

    # Normalised classical density L * P_cl(x) = 1 / (2 sqrt(x5 * (x5 - x))), clipped near x_5
    x_cl_clip = x5 - 1.0 / (4.0 * x5 * (0.335 ** 2))
    x_cl = np.linspace(0.0, x_cl_clip, 500)
    p_cl = 1.0 / (2.0 * np.sqrt(x5 * (x5 - x_cl)))
    ax_bot.plot(x_cl, p_cl, color=NAVY, lw=1.7, ls="--", zorder=6, label=r"Classical density $L P_{\mathrm{cl}}(x)$")

    ax_bot.scatter(int_nodes, [0.0] * 4, s=26, facecolor="white", edgecolor=BLUE, lw=1.4, zorder=7)
    ax_bot.text(x5 + 0.25, 0.11, rf"Tunneling tail: ${100*p_tunnel:.1f}\%$", color=AMBER, fontsize=9.4, ha="left", va="center")

    ax_bot.set_xlim(-3.5, 11.8)
    ax_bot.set_ylim(-0.018, 0.375)
    ax_bot.set_xlabel(r"Position $x / L$")
    ax_bot.set_ylabel(r"Density $L\vert{}\psi_5(x)\vert{}^2$")
    ax_bot.legend(loc="upper left", bbox_to_anchor=(0.24, 0.98), frameon=True, facecolor="white", edgecolor=GREY_LINE, fontsize=9.0)
    ax_bot.text(-3.25, 0.35, "(b)", fontsize=10.5, fontweight="bold", color=TEXT, ha="left", va="top")

    save_fig(fig, out_dir, "quantum1_airy_fifth_state.png")


# ---------------------------------------------------------------------------
# Figure 7 (Prop 1): Energy overlap integrals and momentum-matching Acid Test
# ---------------------------------------------------------------------------
def make_fig7_overlap_acid_test(out_dir: Path, basis: AiryBasis) -> None:
    print("\n=== Figure 7 (Prop 1): Overlap integrals and Acid Test ===")
    h0 = 10.0
    sigma = 1.0
    k0_kick = 3.5
    x_max = 45.0
    nx = 9001
    xg = np.linspace(0.0, x_max, nx)
    ws = simpson_weights(xg)

    n_all = 90
    psi_mat = np.array([basis.psi_n(n, xg) for n in range(1, n_all + 1)])
    energies = np.abs(basis.zeros[:n_all])

    # Rest packet (k0 = 0) and kicked packet (k0*L = 3.5, phase referenced at launch centre h0)
    env = np.exp(-((xg - h0) ** 2) / (4.0 * sigma ** 2))
    env /= math.sqrt(float(np.sum(ws * (env ** 2))))
    psi_rest = env.astype(complex)
    psi_kick = env * np.exp(1j * k0_kick * (xg - h0))

    cn_rest = np.sum(ws * psi_mat * psi_rest[None, :], axis=1)
    cn_kick = np.sum(ws * psi_mat * psi_kick[None, :], axis=1)
    p_rest = np.abs(cn_rest) ** 2
    p_kick = np.abs(cn_kick) ** 2

    if abs(1.0 - float(np.sum(p_rest))) > 1e-9 or abs(1.0 - float(np.sum(p_kick))) > 1e-9:
        raise AssertionError("Basis completeness failed in Figure 7")

    n_rest_max = int(np.argmax(p_rest)) + 1
    m_kick = int(np.argmax(p_kick)) + 1

    e_mean_rest_num = float(np.sum(p_rest * energies))
    e_mean_rest_ana = h0 + 0.0 ** 2 + 1.0 / (4.0 * sigma ** 2)
    e_mean_kick_num = float(np.sum(p_kick * energies))
    e_mean_kick_ana = h0 + k0_kick ** 2 + 1.0 / (4.0 * sigma ** 2)

    print(f"  Rest packet (k_0 = 0): argmax n = {n_rest_max}, |c_7|^2 = {p_rest[6]:.6f}, |c_8|^2 = {p_rest[7]:.6f}, |c_{m_kick}|^2 = {p_rest[m_kick-1]:.3e}")
    print(f"  Kicked packet (k_0 L = {k0_kick:.1f}): computed argmax m = {m_kick} (E_{m_kick} = {energies[m_kick-1]:.4f} gL), |c_7|^2 = {p_kick[6]:.3e}, |c_{m_kick}|^2 = {p_kick[m_kick-1]:.6f}")
    print(f"  Mean energy <E>/(gL) at rest: numeric = {e_mean_rest_num:.8f}, analytic = {e_mean_rest_ana:.8f}")
    print(f"  Mean energy <E>/(gL) kicked:  numeric = {e_mean_kick_num:.8f}, analytic = {e_mean_kick_ana:.8f}")

    if abs(e_mean_rest_num - e_mean_rest_ana) > 1e-6 or abs(e_mean_kick_num - e_mean_kick_ana) > 1e-6:
        raise AssertionError("Mean energy mismatch against analytic formula")

    fig = plt.figure(figsize=(10.6, 5.4))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.24, 1.0], wspace=0.22)

    # Panel (a): 2 x 2 grid (rows = rest, kicked; cols = psi_7, psi_m)
    gs_a = gs[0, 0].subgridspec(2, 2, hspace=0.24, wspace=0.14)
    win_mask = (xg >= 6.2) & (xg <= 13.8)
    xw = xg[win_mask]

    packets = [
        (r"At rest ($k_0 = 0$)", np.real(psi_rest[win_mask]), p_rest),
        (rf"Kicked ($k_0 L = {k0_kick:.1f}$)", np.real(psi_kick[win_mask]), p_kick),
    ]
    col_states = [7, m_kick]
    legend_handles = None

    for r_idx, (row_lbl, re_pkt, probs_vec) in enumerate(packets):
        for c_idx, n_st in enumerate(col_states):
            ax_cell = fig.add_subplot(gs_a[r_idx, c_idx])
            style_plot_axes(ax_cell)
            psi_st = psi_mat[n_st - 1, win_mask]
            prod = psi_st * re_pkt

            ax_cell.axhline(0.0, color=GREY_LINE, lw=0.8, zorder=1)
            p_pos = ax_cell.fill_between(xw, 0.0, np.maximum(prod, 0.0), color=TEAL_LIGHT, zorder=2, label=r"$\psi_n\,\mathrm{Re}\,\Psi > 0$")
            p_neg = ax_cell.fill_between(xw, 0.0, np.minimum(prod, 0.0), color=RED_LIGHT, zorder=2, label=r"$\psi_n\,\mathrm{Re}\,\Psi < 0$")
            ax_cell.plot(xw, prod, color=TEAL, lw=0.75, alpha=0.65, zorder=3)
            (l_psi,) = ax_cell.plot(xw, psi_st, color=NAVY, lw=1.6, zorder=4, label=r"$\sqrt{L}\,\psi_n(x)$")
            (l_pkt,) = ax_cell.plot(xw, re_pkt, color=AMBER, lw=1.45, ls="--", zorder=5, label=r"$\sqrt{L}\,\mathrm{Re}\,\Psi(x, 0)$")
            if legend_handles is None:
                legend_handles = [l_psi, l_pkt, p_pos, p_neg]

            p_val = float(probs_vec[n_st - 1])
            if p_val >= 1e-3:
                p_txt = rf"$\vert{{}}c_{{{n_st}}}\vert{{}}^2 = {p_val:.3f}$"
            else:
                exp10 = int(math.floor(math.log10(p_val)))
                mant = p_val / (10.0 ** exp10)
                p_txt = rf"$\vert{{}}c_{{{n_st}}}\vert{{}}^2 = {mant:.1f}\times 10^{{{exp10}}}$"
            label_box(ax_cell, 13.55, 0.89, p_txt, color=TEXT, fc="white", ec=GREY_LINE, fs=9.0, ha="right", va="top")

            if r_idx == 0:
                col_title = rf"$\psi_{{{n_st}}}$ ($E_{{{n_st}}} \approx {energies[n_st-1]:.1f}\,gL$)"
                if c_idx == 0:
                    col_title = "(a) " + col_title
                ax_cell.set_title(col_title, fontsize=10.0, pad=5)
            if c_idx == 0:
                ax_cell.set_ylabel(row_lbl, fontsize=9.5)
            else:
                ax_cell.tick_params(labelleft=False)
            if r_idx == 1:
                ax_cell.set_xlabel(r"$x / L$")
            else:
                ax_cell.tick_params(labelbottom=False)

            ax_cell.set_xlim(6.2, 13.8)
            ax_cell.set_ylim(-0.62, 0.96)
            ax_cell.set_xticks([7, 10, 13])
            ax_cell.set_yticks([-0.5, 0.0, 0.5])

    if legend_handles is not None:
        fig.legend(
            handles=legend_handles,
            loc="upper center",
            bbox_to_anchor=(0.31, 0.00),
            ncol=2,
            frameon=True,
            facecolor="white",
            edgecolor=GREY_LINE,
            fontsize=9.0,
            columnspacing=1.2,
            handlelength=1.6,
        )

    # Panel (b): Discrete energy spectrum |c_n|^2 vs n = 1..36 with exact <E> markers
    ax_b = fig.add_subplot(gs[0, 1])
    style_plot_axes(ax_b)
    ax_b.set_title(r"(b) Energy distribution $\vert{}c_n\vert{}^2$", fontsize=10.5, pad=6)

    n_show = 36
    ns = np.arange(1, n_show + 1, dtype=float)

    ax_b.bar(ns - 0.18, p_rest[:n_show], width=0.42, color=BLUE, alpha=0.88, zorder=4, label=r"At rest ($k_0 = 0$)")
    ax_b.bar(ns + 0.18, p_kick[:n_show], width=0.42, color=TEAL, alpha=0.88, zorder=4, label=rf"Kicked ($k_0 L = {k0_kick:.1f}$)")

    # Map mean energies <E>/(gL) onto continuous state-index coordinate via monotone interpolation
    n_grid_full = np.arange(1, n_all + 1, dtype=float)
    n_at_e_rest = float(np.interp(e_mean_rest_num, energies, n_grid_full))
    n_at_e_kick = float(np.interp(e_mean_kick_num, energies, n_grid_full))

    ax_b.axvline(n_at_e_rest, color=BLUE, lw=1.4, ls="--", zorder=5)
    ax_b.vlines(n_at_e_kick, 0.0, 0.205, color=TEAL, lw=1.4, ls="--", zorder=5)

    ax_b.text(
        n_at_e_rest + 0.55,
        0.405,
        rf"$\langle E\rangle = {e_mean_rest_num:.2f}\,gL$",
        color=BLUE,
        fontsize=9.2,
        ha="left",
        va="top",
    )
    ax_b.text(
        n_at_e_kick,
        0.212,
        rf"$\langle E\rangle = {e_mean_kick_num:.2f}\,gL$",
        color=TEAL,
        fontsize=9.2,
        ha="center",
        va="bottom",
    )
    x_bar_m = float(m_kick) + 0.18
    y_bar_m = float(p_kick[m_kick - 1])
    ax_b.text(
        x_bar_m - 1.15,
        y_bar_m + 0.052,
        rf"$n = {m_kick}$",
        color=TEAL,
        fontsize=9.3,
        ha="center",
        va="bottom",
    )
    arrow(ax_b, (x_bar_m - 0.95, y_bar_m + 0.048), (x_bar_m - 0.05, y_bar_m + 0.006), color=TEAL, lw=1.1, ms=9, z=6)

    # Top energy axis ticks mapped smoothly between n and E_n/(gL)
    def n_to_e(n_arr: np.ndarray) -> np.ndarray:
        return np.interp(n_arr, n_grid_full, energies)

    def e_to_n(e_arr: np.ndarray) -> np.ndarray:
        return np.interp(e_arr, energies, n_grid_full)

    sec_top = ax_b.secondary_xaxis("top", functions=(n_to_e, e_to_n))
    sec_top.set_xticks([5.0, 10.0, 15.0, 20.0, 25.0, 30.0])
    sec_top.set_xlabel(r"Energy $E_n / (gL) = \vert{}a_n\vert{}$", fontsize=9.5, labelpad=5)
    sec_top.tick_params(labelsize=9.0, colors=TEXT)
    sec_top.spines["top"].set_color(SLATE)
    sec_top.spines["top"].set_linewidth(0.9)

    ax_b.set_xlim(0.2, n_show + 0.8)
    ax_b.set_ylim(0.0, 0.415)
    ax_b.set_xlabel(r"Eigenstate index $n$")
    ax_b.set_ylabel(r"Probability $\vert{}c_n\vert{}^2$")
    ax_b.legend(
        loc="upper right",
        bbox_to_anchor=(0.995, 0.985),
        frameon=True,
        facecolor="white",
        edgecolor=GREY_LINE,
        fontsize=9.0,
        handlelength=1.45,
        borderpad=0.32,
    )

    save_fig(fig, out_dir, "quantum1_airy_overlap_acid_test.png")


# ---------------------------------------------------------------------------
# Figure 8 (Prop 3): Quantization by boundary divergence in linear potential
# ---------------------------------------------------------------------------
def make_fig8_stationary_quantization(out_dir: Path, basis: AiryBasis) -> None:
    print("\n=== Figure 8 (Prop 3): Quantization in linear potential with hard wall ===")
    mp.mp.dps = 25
    e2 = abs(basis.zeros[1])
    frac = 0.03
    eps_low = e2 * (1.0 - frac)
    eps_high = e2 * (1.0 + frac)

    x_grid = np.linspace(0.0, 7.6, 761)

    def wall_solution_unit_slope(eps: float, xs: np.ndarray) -> np.ndarray:
        """Exact solution of (-d^2/d(x/L)^2 + x/L - eps) psi = 0 with psi(0)=0, psi'(0)=+1."""
        bi_0 = mp.airybi(-eps)
        ai_0 = mp.airyai(-eps)
        vals = [
            float(-mp.pi * (mp.airyai(float(x) - eps) * bi_0 - mp.airybi(float(x) - eps) * ai_0))
            for x in xs
        ]
        return np.array(vals, dtype=float)

    y_low = wall_solution_unit_slope(eps_low, x_grid)
    y_eig = wall_solution_unit_slope(e2, x_grid)
    y_high = wall_solution_unit_slope(eps_high, x_grid)

    # Check that y_eig equals -sqrt(L) * psi_2(x) (unit-norm eigenstate!)
    psi2_ref = -basis.psi_n(2, x_grid)
    eig_err = float(np.max(np.abs(y_eig - psi2_ref)))
    if eig_err > 1e-11:
        raise AssertionError(f"Wronskian eigenstate check failed: err={eig_err:.3e}")

    print(f"  Eigenvalue eps_2 = |a_2| = {e2:.6f} (interior node at x/L = {abs(basis.zeros[0] - basis.zeros[1]):.4f})")
    print(f"  Offset = +-{100*frac:.1f}% of |a_2|: eps_low = {eps_low:.6f}, eps_high = {eps_high:.6f}")
    for x_chk in (4.09, 6.0, 6.6, 7.2):
        idx = int(round(x_chk / (x_grid[1] - x_grid[0])))
        print(
            f"  At x/L = {x_grid[idx]:.2f}: psi(eps_low) = {y_low[idx]:+.4f}, "
            f"psi(|a_2|) = {y_eig[idx]:+.4f}, psi(eps_high) = {y_high[idx]:+.4f}"
        )

    fig, ax = plt.subplots(figsize=(8.2, 4.5))
    style_plot_axes(ax)

    # Light hard-wall band and classically forbidden region past x_2 = |a_2| L
    ax.axvspan(-0.45, 0.0, color=GREY_WALL, zorder=1)
    ax.axvspan(e2, 7.6, color=BLUE_PALE, alpha=0.45, zorder=1)
    ax.axvline(0.0, color=SLATE, lw=2.0, zorder=4)
    ax.axhline(0.0, color=GREY_LINE, lw=1.0, zorder=2)

    # Light turning-point indicators for eps_low, |a_2|, and eps_high
    ax.axvline(eps_low, color=AMBER, lw=0.9, ls=":", alpha=0.65, zorder=2)
    ax.axvline(e2, color=NAVY, lw=1.2, ls=":", zorder=3)
    ax.axvline(eps_high, color=RED, lw=0.9, ls=":", alpha=0.65, zorder=2)

    # Subtle background potential ramp V(x) - E_2 reference indicator in top strip
    ax.text(-0.225, 0.0, "Hard\nwall", color=SLATE, fontsize=9.2, ha="center", va="center", rotation=90)
    ax.text(2.00, 1.54, r"Allowed ($gx < E$)", color=TEAL, fontsize=9.5, ha="center", va="top")
    ax.text(5.38, 1.54, r"Forbidden ($gx > E$)", color=SLATE, fontsize=9.5, ha="center", va="top")
    ax.text(
        3.82,
        0.78,
        rf"Turning point $x_2 \approx {e2:.2f}\,L$",
        color=NAVY,
        fontsize=9.3,
        ha="right",
        va="bottom",
        bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none"),
    )
    arrow(ax, (3.72, 0.70), (e2 - 0.04, float(np.interp(e2, x_grid, y_eig)) + 0.08), color=NAVY, lw=1.1, ms=9, z=7)

    ax.plot(
        x_grid,
        y_low,
        color=AMBER,
        lw=2.0,
        ls="--",
        zorder=5,
        label=rf"$E = 0.97\,E_2 \approx {eps_low:.2f}\,gL$ (diverges to $-\infty$)",
    )
    ax.plot(
        x_grid,
        y_eig,
        color=NAVY,
        lw=2.4,
        zorder=6,
        label=rf"$E = E_2 = \vert{{}}a_2\vert{{}}gL \approx {e2:.2f}\,gL$ (normalizable eigenstate)",
    )
    ax.plot(
        x_grid,
        y_high,
        color=RED,
        lw=2.0,
        ls="--",
        zorder=5,
        label=rf"$E = 1.03\,E_2 \approx {eps_high:.2f}\,gL$ (diverges to $+\infty$)",
    )

    node_x = basis.zeros[0] - basis.zeros[1]
    ax.scatter([0.0], [0.0], s=38, facecolor="white", edgecolor=NAVY, lw=1.7, zorder=7)
    ax.scatter([node_x], [0.0], s=34, facecolor="white", edgecolor=BLUE, lw=1.6, zorder=7)
    ax.scatter([e2], [float(np.interp(e2, x_grid, y_eig))], s=38, color=NAVY, zorder=7)

    ax.text(6.62, 1.24, r"$\psi \to +\infty$", color=RED, fontsize=10.0, ha="left", va="center")
    ax.text(6.40, -1.28, r"$\psi \to -\infty$", color=AMBER, fontsize=10.0, ha="left", va="center")
    ax.text(6.55, -0.14, r"$\psi_2(x) \to 0$", color=NAVY, fontsize=10.0, ha="left", va="top")

    ax.set_xlim(-0.45, 7.6)
    ax.set_ylim(-1.62, 1.65)
    ax.set_xlabel(r"Position $x / L$")
    ax.set_ylabel(r"Trial solution $\psi(x)$ (matched slope $\psi'(0)$)")
    ax.legend(loc="lower left", bbox_to_anchor=(0.06, 0.03), frameon=True, facecolor="white", edgecolor=GREY_LINE, fontsize=9.0)

    save_fig(fig, out_dir, "quantum1_stationary_quantization.png")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: {Path(sys.argv[0]).name} <output_dir>", file=sys.stderr)
        return 2
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)

    print("Initialising exact Airy basis (95 states)...")
    basis = AiryBasis(n_states=95, u_max=46.0, h_u=0.02)

    make_fig1_bloch_stereographic(out_dir)
    make_fig2_povm_discrimination(out_dir)
    make_fig3_phase_group_velocity(out_dir)
    make_fig4_airy_ground_state(out_dir, basis)
    make_fig5_bouncing_ball(out_dir, basis)
    make_fig6_airy_fifth_state(out_dir, basis)
    make_fig7_overlap_acid_test(out_dir, basis)
    make_fig8_stationary_quantization(out_dir, basis)

    print("\nAll 8 Quantum 1 figures generated successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
